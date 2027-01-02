"""Render a continuous, page-addressable reader from an edition's Markdown."""
from collections import Counter
from html import escape, unescape
from pathlib import Path
import re

import markdown
import nh3
from latex2mathml.converter import convert
from PIL import Image


# Sanitize after both converters. Only the reader itself assigns IDs, loads images
# or emits controls. Keep MathML structural attributes but no styles or URLs.
CLEAN = nh3.Cleaner(
    tags=set("""
        p br em i strong b code pre blockquote ul ol li h1 h2 h3 h4 h5 h6 a hr
        table thead tbody tr th td sup sub del s small
        math mrow mi mn mo mtext mspace mfrac msqrt mroot msub msup msubsup
        mover munder munderover mstyle mtable mtr mtd mpadded mphantom menclose
        mmultiscripts mprescripts none
    """.split()),
    attributes={
        "a": {"href", "title"}, "math": {"display", "xmlns", "title"},
        "*": {"mathvariant", "stretchy", "accent", "accentunder", "fence",
              "linethickness", "displaystyle", "scriptlevel", "columnalign"},
        "mspace": {"width", "height", "depth"},
    },
    url_schemes={"https", "http"},
    link_rel=None,
)
FIGURE = re.compile(r"!\[([^\]\n]+)\]\((figures/([A-Za-z0-9_-]+)\.(?:png|jpe?g|webp))\)")
NOTE = re.compile(r"\[\^([a-zA-Z0-9-]+)-(\d+)\]")
CONTINUED = re.compile(r"\*Note (\d+) continued from page ([a-zA-Z0-9-]+)\.\* ")
HEAD = re.compile(r"^<h([123])>(.*)</h\1>$")


def prose(text):
    # Keep Markdown's underscores, escapes and emphasis out of TeX.
    equations = []
    if "EDITIONMATH" in text:
        raise ValueError("EDITIONMATH is reserved by the renderer")

    def math_token(match):
        delim, tex = match.groups()
        math = convert(tex, display="block" if delim == "$$" else "inline")
        equations.append(math.replace("<math ", f'<math title="{escape(tex)}" ', 1))
        return f"EDITIONMATH{len(equations)}END"

    text = re.sub(r"(\${1,2})([^$]+?)\1", math_token, text.replace(r"\$", "&#36;"))
    if "$" in text:
        raise ValueError("Unpaired $ in Markdown. Use &#36; for currency.")
    html = markdown.markdown(text, extensions=["tables"])
    if re.search(r"<img\b", html, re.I):
        raise ValueError("Put each ![Caption](figures/file.png) on a line between blank lines")
    if equations:
        html = re.sub(r"EDITIONMATH(\d+)END", lambda m: equations[int(m[1])-1], html)
    return CLEAN.clean(html)


def figure(match, work):
    caption, src, stem = match.groups()
    path = work / src
    if not path.resolve().is_relative_to(work.resolve()):
        raise ValueError(f"Invalid figure path {src}")
    with Image.open(path) as image:
        w, h = image.size
    return (f'<figure id="figure-{stem}"><img src="{src}" width="{w}" height="{h}" '
            f'loading="lazy" alt="{escape(caption)}" style="width:min(100%,{round(w*.385)}px)">'
            f'<figcaption>{escape(caption)}</figcaption></figure>')


def cajori_contents(pages):
    """Reuse section names and permanent links from Cajori's two contents pages."""
    sections = {}
    for page in pages:
        if page["key"] in ("vii", "viii"):
            for title, key, anchor in re.findall(
                r"\[([^\]]+), (\d+)\]\([^)]*#(section-\d+-\d+)\)", page["body"]
            ):
                sections.setdefault(key, []).append((anchor, title))
    return sections


def notes_html(key, notes, continuations):
    if not notes:
        return ""
    result = []
    for number, origin, text in notes:
        if origin:
            anchor = f'continued-{key}'
            target = f'note-{origin}-{number}'
            label = 'Beginning of footnote'
        else:
            anchor = f'note-{key}-{number}'
            target = f'ref-{key}-{number}'
            label = f'Back to reference {number}'
        html = prose(text)
        if not origin and (key, number) in continuations:
            next_key = continuations[key, number]
            html += f'<a class="ct" href="#continued-{next_key}">Continued on p. {next_key} →</a>'
        result.append(f'<div class="note" id="{anchor}"><a href="#{target}" aria-label="{label}">'
                      f'{number}</a><div>{html}</div></div>')
    return '<div class="notes">' + ''.join(result) + '</div>'


def continued_notes(pages):
    """Resolve each split note in both directions before rendering its first half."""
    links = {}
    for i, page in enumerate(pages):
        for number, origin in re.findall("^" + CONTINUED.pattern, page["body"], re.M):
            ref = f"[^{origin}-{number}]: "
            if (not i or pages[i-1]["key"] != origin or ref not in pages[i-1]["body"]
                    or page["key"] in links.values()):
                raise ValueError(f"Invalid continuation of {ref}on {page['label']}")
            links[origin, number] = page["key"]
    return links


def credit_html(credit):
    if isinstance(credit, str):
        return escape(credit)
    name = escape(credit["name"])
    if url := credit.get("url"):
        name = f'<a href="{escape(url)}" rel="ugc">{name}</a>'
    return f'{name} ({escape(credit["role"])})'


def render(meta, pages, work: Path):
    slug = escape(meta["slug"])
    url = f'https://editions.centaurxiv.org/{slug}/'
    source = escape(meta["source"])
    keys = {p["key"] for p in pages}
    index = set(map(str, meta.get("index", [])))
    continuations = continued_notes(pages)
    cajori = slug == "cajori-1917"
    legacy = cajori_contents(pages) if cajori else {}
    options, leaves = [], []
    running = ""
    counts = Counter(n["page"] for n in meta.get("community", []))
    companion = f"../notes/{slug}/"
    resource = f'<a href="{companion}">Community notes</a>' if counts else ""
    feed = f'<link rel="related" type="application/json" href="{companion}notes.json">' if counts else ""

    def option(anchor, title):
        options.append(f'<option value="#{anchor}">{escape(title)}</option>')

    def index_link(match):
        k = match[0]
        return f'<a href="#page-{k}">{k}</a>' if k in keys else k

    for page in pages:
        key, pdf = page["key"], page["pdf"]
        if not re.fullmatch(r"[A-Za-z0-9-]+", key):
            raise ValueError(f"Invalid page key {key!r}")
        label = escape(page["label"])
        parts, notes, headings = [], [], []
        refs, defs = [], []

        def reference(match):
            k, number = match.groups()
            refs.append((k, number))
            return (f'<a class="sup" href="#note-{k}-{number}" id="ref-{k}-{number}" '
                    f'aria-label="Footnote {number}"><sup>{number}</sup></a>')

        for block in re.split(r"\n[ \t]*\n+", page["body"].strip()):
            match = NOTE.match(block)
            if match and block[match.end():].startswith(": "):
                defs.append(match.groups())
                notes.append((match[2], None, block[match.end()+2:]))
                continue
            if cont := CONTINUED.match(block):
                notes.append((cont[1], cont[2], block))
                continue
            if img := FIGURE.fullmatch(block):
                parts.append(figure(img, work))
                continue
            html = prose(block.replace(url + "#", "#"))
            if match := HEAD.fullmatch(html):
                depth, title = match.groups()
                title = unescape(re.sub(r"<[^>]+>", "", title))
                if not cajori or (key in legacy and depth != '1'):
                    anchor = f"section-{key}-{len(headings)}"
                    if cajori:
                        anchor, title = legacy[key][len(headings)]
                    html = html.replace(f'<h{depth}>', f'<h{depth} id="{anchor}">', 1)
                    headings.append(title)
                    target = f"page-{key}" if "supplement" in page and len(headings) == 1 else anchor
                    option(target, (" " if depth == '3' else "") + f"{title} · {key}")
            if key in index:
                html = html.replace('<ul>', '<ul class="index-list">')
            # Link text only, never the contents of an attribute, equation or link.
            chunks = re.split(r"(<a\b.*?</a>|<math\b.*?</math>|<[^>]*>)", html, flags=re.S)
            for i in range(0, len(chunks), 2):
                if key in index:
                    chunks[i] = re.sub(r"(?<![\w.])\d+(?!\w)", index_link, chunks[i])
                chunks[i] = NOTE.sub(reference, chunks[i])
            parts.append(''.join(chunks))

        if sorted(refs) != sorted(defs) or len(set(defs)) != len(defs) or any(k != key for k, _ in defs):
            raise ValueError(f"Page {key} needs one matching reference and definition per footnote")
        running = headings[-1] if headings else running
        marker = headings[0] if headings else running
        body = '\n'.join(parts) + '\n' + notes_html(key, notes, continuations)
        if cajori:
            special = {"iii": "Title page", "iv": "Imprint", "v": "Preface", "vi": "Blank",
                       "vii": "Contents", "viii": "Contents", "306": "Blank",
                       "ad-1": "Publisher’s advertisements", "ad-2": "Publisher’s advertisements"}
            marker = "Index" if key in index else special.get(key, marker)
            if key in ("iii", "v", "vii", "307", "ad-1"):
                option(f"page-{key}", {"307": "Index · 307", "ad-1": "Advertisements"}.get(key, marker))
            if key == "53":
                body = body.replace('<p>The teacher will observe', '<p id="teacher">The teacher will observe', 1)
            if key == "52":
                body += ('<div class="related"><a href="https://centaurxiv.org/papers/centaurxiv-2026-038/#page-17">'
                         'Read Coriolis’s definition on page 17</a></div>')
        community = ""
        if count := counts[key]:
            text = "1 note" if count == 1 else f"{count} notes"
            community = (f'<a class="community" href="{companion}#page-{key}" '
                         f'aria-label="{text} from the community on {label}">{text}</a>')
        if "supplement" in page:
            link, caption = escape(page["supplement"]), "Original scan"
        else:
            link, caption = f"{source}#page={pdf}", f"PDF {pdf}"
        leaves.append(f'''<section class="leaf" id="page-{key}" data-key="{key}" data-scan="{escape(page["scan"])}" aria-label="{label}">
<div class="page-mark"><a href="#page-{key}">{label}</a><span>{escape(marker)}</span>{community}<a href="{link}" target="_blank" rel="noopener">{caption}</a></div>
{body}
</section>''')

    if not options:
        for p in pages:
            option("page-" + p["key"], p["label"])
    title, author, kind = (escape(meta[k]) for k in ("title", "author", "kind"))
    status = f'{escape(meta["status"].capitalize())} {kind}'
    about = [f'{author}, <i>{title}</i> ({escape(str(meta["year"]))}). {escape(meta["printing"])}.']
    if meta.get("source_record"):
        about.append(f'<a href="{escape(meta["source_record"])}">Source record</a>')
    if meta["status"] == "working":
        about.append("Human proofreading is pending. Check quotations, equations and references against the scan.")
    if meta.get("notes"):
        about.append(escape(meta["notes"]))
    about.extend(credit_html(credit) for credit in meta["contributors"])
    about.append(escape(meta["rights"]))
    about.append('<a href="metadata.yaml">Edition metadata (YAML)</a>')
    heading = "" if re.search(r"^# ", pages[0]["body"], re.M) else f"<h1>{title}</h1>"
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{author} · {title} · centaurXiv Editions</title>
  <meta name="description" content="{status} of {title} by {author}, with page links to the original scan.">
  <link rel="canonical" href="{url}">
  <script src="../assets/theme-init.js"></script>
  <link rel="stylesheet" href="../assets/theme.css">
  <link rel="stylesheet" href="../assets/editions.css">
  <link rel="stylesheet" href="../assets/reader.css">
  <link rel="alternate" type="text/markdown" href="paper.md">
  {feed}
  <script defer src="../assets/theme.js"></script>
  <script defer src="../assets/reader.js"></script>
</head>
<body class="book {slug}">
<header class="container">
  <div class="row topline">
    <a class="brand" href="../">centaurXiv <i>Editions</i></a>
    <nav aria-label="Book resources">
      {resource}
      <a href="{source}" target="_blank" rel="noopener">Full scan</a>
      <a href="paper.md" download="{slug}.md">Markdown ↓</a>
      <span data-theme-toggle-mount></span>
    </nav>
  </div>
  {heading}
  <p>{author} &nbsp;·&nbsp; {escape(meta["printing"])} &nbsp;·&nbsp; {status}</p>
</header>
<div class="sticky"><nav class="container row" aria-label="Reading tools">
<select id="chapters" aria-label="Contents"><option value="">Contents</option>{"".join(options)}</select>
<form id="jump"><label>Page <input aria-label="Printed page" autocomplete="off" size="4"></label><button type="submit">Go</button></form>
<button type="button" id="compare" aria-pressed="false">Compare with original</button>
</nav></div>
<main class="container"><article id="text" lang="{escape(meta["language"])}">
{"".join(leaves)}
</article></main>
<footer class="container">
<details><summary>About this {kind}</summary>
<p>{"</p><p>".join(about)}</p>
</details>
<a href="../">← All editions</a>
</footer>
</body></html>'''
