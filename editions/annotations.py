"""Community notes live outside each book and refer to its printed pages."""
from collections import Counter
from html import escape, unescape
import json
import re
from urllib.parse import urljoin, urlsplit

import yaml

import reader

KINDS = {"context": "Context", "erratum": "Apparent error in the original"}
FIELDS = {"title", "kind", "page", "passage", "contributors"}
SUGGEST = "https://github.com/53616D616E746861/centaurxiv/issues/new?template=edition-note.yml"


def read_note(path, by_key, check_credit):
    if path.is_symlink() or not path.is_file() or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*\.md", path.name):
        raise ValueError("Use a regular Markdown file with a lowercase, hyphenated name")
    match = re.fullmatch(r"---\n(.+?)\n---\n(.+)", path.read_text(encoding="utf-8"), re.S)
    if not match or not match[2].strip():
        raise ValueError("Provide YAML between --- lines and a Markdown explanation")
    note = yaml.safe_load(match[1])
    if not isinstance(note, dict) or note.keys() != FIELDS:
        raise ValueError("Expected title, kind, page, passage and contributors")
    if type(note["page"]) is int:
        note["page"] = str(note["page"])
    for field in FIELDS - {"contributors"}:
        if not isinstance(note[field], str) or not note[field].strip():
            raise ValueError(f"Missing {field}")
    if note["kind"] not in KINDS:
        raise ValueError("Choose context or erratum")
    page = by_key.get(note["page"])
    if not page:
        raise ValueError(f'Unknown printed page {note["page"]}')
    # A corrected transcription should flag any notes that now quote stale text.
    if " ".join(note["passage"].split()) not in " ".join(page["body"].split()):
        raise ValueError(f'The passage does not match {page["label"]} in paper.md')
    if not isinstance(note["contributors"], list) or not note["contributors"]:
        raise ValueError("Credit at least one contributor")
    for credit in note["contributors"]:
        check_credit(credit)
    return dict(note, id=path.stem, body=match[2].strip())


def load(folder, pages, check_credit):
    if folder.is_symlink():
        raise ValueError("Use a regular notes directory")
    if not folder.exists():
        return []
    by_key = {p["key"]: p for p in pages}
    notes = []
    for path in sorted(folder.iterdir()):
        try:
            notes.append(read_note(path, by_key, check_credit))
        except Exception as error:
            raise ValueError(f"{path}: {error}") from error
    order = {p["key"]: i for i, p in enumerate(pages)}
    return sorted(notes, key=lambda n: order[n["page"]])


def prose(markdown):
    # Render through the same MathML and HTML sanitizer as the reader. Reject
    # relative links that would silently resolve inside the separate notes site.
    html = reader.prose(markdown)
    if not re.sub(r"<[^>]*>", "", html).strip():
        raise ValueError("Empty note or passage after rendering")
    for href in re.findall(r'<a\b[^>]* href="([^"]*)"', html):
        url = urlsplit(unescape(href))
        if url.scheme != "https" or not url.hostname or url.username is not None:
            raise ValueError("Use absolute HTTPS links in community notes")
    return html


def publish(meta, pages, out, live, guide, external_reader=None):
    """Build one HTML page and one JSON file from the same ordered records."""
    notes = meta.get("community", [])
    if not notes:
        return None
    slug = meta["slug"]
    book = external_reader or live + slug + "/"
    local_book = external_reader or "../../" + slug + "/"
    url = f"{live}notes/{slug}/"
    by_key = {p["key"]: p for p in pages}
    records, sections, contents = [], [], []
    counts = Counter(n["page"] for n in notes)
    previous = None
    for note in notes:
        key = note["page"]
        page = by_key[key]
        label = escape(page["label"])
        if key != previous:
            if previous is not None:
                sections.append("</section>")
            count = counts[key]
            contents.append(f'<a href="#page-{key}">{label}' + (f' ({count})' if count > 1 else '') + '</a>')
            sections.append(f'<section id="page-{key}" aria-label="{label}">')
            previous = key
        ident = note["id"]
        if "supplement" in page:
            pdf = None
            source, caption = page["supplement"], "Original scan"
        else:
            pdf = urljoin(book, meta["source"]) + f'#page={page["pdf"]}'
            source = page.get("original") or pdf
            caption = 'French scan' if page.get('original') else f'PDF {page["pdf"]}'
        records.append(dict(note, url=f"{url}#note-{ident}", page_url=f"{book}#page-{key}",
                            source_url=source, pdf_url=pdf, pdf_page=page["pdf"]))
        credits = " · ".join(reader.credit_html(x) for x in note["contributors"])
        try:
            passage, body = prose(note["passage"]), prose(note["body"])
        except Exception as err:
            raise ValueError(f"{slug}/{ident}: {err}") from err
        sections.append(f'''<article id="note-{ident}">
  <div class="folio"><a href="{local_book}#page-{key}">{label}</a>
    <span>{KINDS[note["kind"]]}</span></div>
  <h2><a href="#note-{ident}">{escape(note["title"])}</a></h2>
  <blockquote>{passage}</blockquote>
  {body}
  <p class="credits">{credits}</p>
  <nav aria-label="References for {escape(note["title"])}">
    <a href="{local_book}#page-{key}">Read {label.lower()}</a>
    <a href="{escape(source)}">{caption}</a>
    <a href="#note-{ident}">Permalink</a>
  </nav>
</article>''')
    sections.append("</section>")
    title, author = escape(meta["title"]), escape(meta["author"])
    html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Community notes · {title} · centaurXiv Editions</title>
  <link rel="canonical" href="{url}">
  <link rel="alternate" type="application/json" href="notes.json">
  <script src="../../assets/theme-init.js"></script>
  <link rel="stylesheet" href="../../assets/theme.css">
  <link rel="stylesheet" href="../../assets/editions.css">
  <link rel="stylesheet" href="../../assets/notes.css">
  <script defer src="../../assets/theme.js"></script>
</head>
<body>
<main>
  <header>
    <div class="row"><a class="brand" href="../../">centaurXiv <i>Editions</i></a>
      <span data-theme-toggle-mount></span></div>
    <h1>Community notes</h1>
    <p><a href="{local_book}">{title}</a> · {author}</p>
    <nav aria-label="Notes resources"><a href="{SUGGEST}">Suggest a note</a>
      <a href="{guide}#community-notes">How to contribute</a><a href="notes.json">JSON</a></nav>
  </header>
  <nav class="pages" aria-label="Annotated pages">{''.join(contents)}</nav>
  {''.join(sections)}
  <footer><a href="{local_book}">← Back to the book</a> · <a href="../../">All editions</a></footer>
</main>
</body></html>'''
    summary = dict(slug=slug, title=meta["title"], author=meta["author"], book_url=book,
                   markdown_url=book+"paper.md", url=url, notes_url=url+"notes.json", count=len(notes))
    dest = out / "notes" / slug
    dest.mkdir(parents=True)
    (dest / "index.html").write_text(html, encoding="utf-8")
    write_json(dest / "notes.json", dict(summary, notes=records))
    return summary


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
