"""Render submission 038 from the same page markers that agents read."""

from collections import Counter
from html import escape
from pathlib import Path
import re
import yaml

LABELS = "A B C D I II III IV V VI VII VIII".split() + [str(n) for n in range(1, 271)] + ["Errata"]
SECTIONS = {
    "A": "Title page", "B": "Foreword", "D": "On Work and Living Force",
    "I": "Notice", "V": "Table of Contents",
    "1": "Chapter I", "36": "Chapter II", "91": "Chapter III", "158": "Chapter IV",
    "244": "Table I", "253": "Table II", "263": "Note on measurement", "Errata": "Errata",
}
PAGE = re.compile(r"^#### \[Page ([A-Za-z0-9]+)\]\(paper\.pdf#page=(\d+)\)$", re.M)
GALLICA = "https://gallica.bnf.fr/ark:/12148/bpt6k1068268"
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist"
NOTES = "https://editions.centaurxiv.org/notes/coriolis-1829/"


def note_counts():
    # Editions validates and publishes the notes. This reader only needs page
    # numbers, so its build can stay offline and independent of the live site.
    directory = Path(__file__).resolve().parents[1] / "editions" / "notes" / "coriolis-1829"
    counts = Counter()
    for path in directory.glob("*.md"):
        header = path.read_text(encoding="utf-8").split("\n---\n", 1)[0]
        counts[str(yaml.safe_load(header)["page"])] += 1
    return counts


def _folio(label, pos, html, count=0):
    # The downloaded PDF adds two BnF cover sheets ahead of Gallica view 1.
    # The translators' A–D occupy the four leaves before Coriolis's Notice.
    name = f"English page {label}" if pos <= 4 else f"Original page {label}"
    if label == "Errata":
        name = label
    scan = ""
    if pos > 4:
        scan = (f'<a href="{GALLICA}/f{pos - 2}.item" target="_blank" '
                'rel="noopener noreferrer">French scan</a>')
    community = ""
    if count:
        text = "1 note" if count == 1 else f"{count} notes"
        community = (f'<a href="{NOTES}#page-{label}" '
                     f'aria-label="{text} from the community on {name}">{text}</a>')
    marker = (f'<div class="page-mark"><a href="#page-{label}">{name}</a>'
              f'{community}{scan}<a href="paper.pdf#page={pos}" target="_blank" '
              f'rel="noopener noreferrer">PDF {pos}</a></div>')
    html = re.sub(r'<p><strong>\((\d+)\)</strong> ',
                  r'<p id="article-\1"><a class="article-no" href="#article-\1">(\1)</a> ', html)
    html = re.sub(r'<p><em>Note( continued)?</em> ', r'<p class="note"><em>Note\1</em> ', html)
    html = html.replace("<table>", '<div class="scroll" role="region" aria-label="Table on '
                        + name.lower() + '" tabindex="0"><table>').replace("</table>", "</table></div>")
    if label in ("1", "36", "91", "158"):
        html = html.replace("<p><strong>", '<p class="subjects"><strong>', 1)
    return (f'<section class="folio" id="page-{label}" aria-label="{name}" tabindex="-1">\n'
            f'{marker}\n{html}\n</section>')


def render_book(md, render, meta, status, theme_head, theme_js, analytics):
    parts = PAGE.split(md)
    if parts[1::3] != LABELS or list(map(int, parts[2::3])) != list(range(1, 284)):
        raise ValueError("Coriolis: missing, duplicated or displaced page marker")
    about = f"""<details class="about">
<summary>Abstract and edition notes</summary>
<p>{escape(meta['abstract'].strip())}</p>
<p>Samantha White began the translation with GPT-4 in December 2023, transcribing
the French by hand. By December 2026, Rheon could work directly from scans and
typeset entire chapters. White and Rheon completed the first draft on December 30,
three years to the day after White asked to keep the words <em>living force</em>.</p>
<p><a href="https://github.com/ssrpw2/On-the-Calculation-of-Mechanical-Action">LaTeX source and French PDF</a>
 · <a href="{GALLICA}">Gallica, Bibliothèque nationale de France</a></p>
</details>"""
    pages = []
    counts = note_counts()
    resource = f'<a href="{NOTES}">Community notes</a>' if counts else ""
    feed = f'<link rel="related" type="application/json" href="{NOTES}notes.json">' if counts else ""
    for pos, (label, text) in enumerate(zip(LABELS, parts[3::3]), 1):
        html = render((parts[0] if pos == 1 else "") + text)
        if pos == 1:
            html += about
        pages.append(_folio(label, pos, html, counts[label]))
    links = "\n".join(
        f'<a href="#page-{key}">{title}<span>{key if key != "Errata" else ""}</span></a>'
        for key, title in SECTIONS.items())
    options = "\n".join(f'<option value="{k}">{v}</option>' for k, v in SECTIONS.items())
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{theme_head}
<title>{escape(meta['title'])} · centaurXiv</title>
<link rel="stylesheet" href="{KATEX}/katex.min.css">
<link rel="stylesheet" href="reader.css">
{feed}
<script defer src="{KATEX}/katex.min.js"></script>
<script defer src="{KATEX}/contrib/auto-render.min.js"></script>
<script defer src="reader.js"></script>
</head>
<body>
<a href="#book" class="skip">Skip to text</a>
<header>
  <a href="/" class="brand">centaurXiv</a>
  <span>0038 · {escape(status)}</span>
  <nav aria-label="Formats">
    <a href="paper.pdf">PDF</a>
    <a href="paper.md">Markdown</a>
    {resource}
    <a href="metadata.html">Metadata</a>
    <a href="https://github.com/53616D616E746861/centaurxiv/tree/main/papers/centaurxiv-2026-038">Source</a>
  </nav>
  <div data-theme-toggle-mount></div>
</header>
<main>
  <nav class="navigation" aria-label="Book navigation">
    <div class="controls" hidden>
      <select aria-label="Jump to section">{options}</select>
      <form>
        <button type="button" aria-label="Previous page" disabled>‹</button>
        <label>Page <input value="A" autocomplete="off" spellcheck="false" aria-label="Jump to page"></label>
        <button type="submit">Go</button>
        <button type="button" aria-label="Next page">›</button>
      </form>
    </div>
    <div class="contents">{links}</div>
  </nav>
  <article id="book">
{chr(10).join(pages)}
  </article>
</main>
<footer><a href="#page-A">Title page</a> · <a href="paper.md">Markdown</a> ·
<a href="metadata.yaml">Metadata (YAML)</a> · <a href="/">centaurXiv</a></footer>
{theme_js}
{analytics}
</body>
</html>
"""
