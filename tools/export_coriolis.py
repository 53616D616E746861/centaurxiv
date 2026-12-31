"""Regenerate the full centaurXiv Markdown from the page-matched English TeX.

From the repo root, use the stb-template.tex revision in 038's metadata:
    python tools/export_coriolis.py /path/to/stb-template.tex
    python tools/build.py --no-embeddings

Keep the PDF and source revision in sync when revising. This is a reader
for this particular edition, not a general LaTeX parser. Never run TeX.
"""

import argparse
from collections import Counter
from pathlib import Path
import re

from coriolis_front import front_pages
from coriolis_tables import table_pages

PAPER = Path(__file__).resolve().parents[1] / "papers/centaurxiv-2026-038/paper.md"
PRELIMS = "A B C D I II III IV V VI VII VIII".split()
FOOTNOTE = re.compile(r"\{\\let\\thefootnote\\relax\\footnote(?:text)?\{")


def inline(text):
    """Keep every inline formula on one line, preserving primes and TeX commands."""
    math = []

    def protect(m):
        math.append("$" + " ".join((m[1] or m[2]).split()) + "$")
        return f"\x01{len(math)-1}\x02"

    text = re.sub(r"\$(.*?)\$|\\\((.*?)\\\)", protect, text, flags=re.S)
    text = " ".join(text.split())
    text = text.replace("~", " ").replace(r"\ ", " ")
    text = text.replace("``", "“").replace("''", "”").replace("`", "‘").replace("'", "’")
    text = text.replace("---", "—").replace("--", "–")
    text = re.sub(r"\\(?:textit|textbf|textsc)\{([^{}]*)\}",
                  lambda m: ("**" if m[0].startswith(r"\textbf") else "*")
                  + m[1] + ("**" if m[0].startswith(r"\textbf") else "*"), text)
    text = re.sub(r"\((\*+)\)", lambda m: "(" + r"\*" * len(m[1]) + ")", text)
    if re.search(r"\\[A-Za-z]|[{}$]", text):
        raise ValueError(f"Unconverted TeX in {text[:240]}")
    return re.sub(r"\x01(\d+)\x02", lambda m: math[int(m[1])], text).strip()


def blocks(text):
    result = []
    for i, part in enumerate(re.split(r"(?s)\\\[(.*?)\\\]", text)):
        if i % 2:
            result.append("$$\n" + part.strip() + "\n$$")
        else:
            for paragraph in re.split(r"\n\s*\n", part.strip()):
                if paragraph.strip():
                    value = inline(paragraph)
                    result.append(re.sub(r"^(\(\d+\)) ", r"**\1** ", value))
    return "\n\n".join(result)


def prose(page, text):
    """Preserve the order of a leaf, including continued notes on their own leaf."""
    text = re.sub(r"(?m)^%.*\n?", "", text)
    text = re.sub(r"\\(?:pdfbookmark\[\d+\]|markboth)\{[^{}]*\}\{[^{}]*\}", "", text)
    text = re.sub(r"\\(?:vspace\{[^{}]*\}|rule\{[^{}]*\}\{[^{}]*\})", "", text)
    text = re.sub(r"\\noindent\b\s*", "", text)
    text = re.sub(r"\\par\b", "\n\n", text)

    def centered(m):
        s = re.sub(r"\{\\[Ll]arge\\bfseries ([^{}]*)\}", r"\1", m[1])
        s = inline(s.replace(r"\\[2mm]", " "))
        if not s or s == "*The End.*":
            return s
        if s.startswith("NOTE "):
            return "## Note\n\n" + s[5:]
        return "## " + s.title().replace(" Of ", " of ").replace(" The ", " the ")

    text = re.sub(r"\\begin\{center\}(.*?)\\end\{center\}", centered, text, flags=re.S)
    text = re.sub(r"\\chaptersynopsis\{%?\s*(.*?)\}\s*(?=\n\s*\n)",
                  lambda m: "**" + m[1] + "**", text, flags=re.S)
    notes = []
    while (match := FOOTNOTE.search(text)):
        end, depth = match.end(), 2
        while depth:
            depth += (text[end] == "{") - (text[end] == "}")
            end += 1
        note = text[match.end():end-2].strip()
        label = "*Note*" if note.startswith("(*") else "*Note continued*"
        notes.append(label + " " + blocks(note))
        text = text[:match.start()] + "\n\n" + text[end:]
    return "\n\n".join(filter(None, [blocks(text), *notes]))


def check_formulas(source, leaves):
    """Verify source formulas on their own pages, including in relocated notes.

    Table headings repeat units and some macros expand into new formulas, so
    these are containment checks with multiplicity, not raw delimiter counts.
    """
    tex = re.split(r"\\check(?:leaf|folio)\{\d+\}", source)[1:]
    if len(tex) != len(leaves):
        raise ValueError("The TeX and Markdown page counts differ")

    def formulas(pattern, text):
        return Counter(" ".join("".join(group).split())
                       for group in re.findall(pattern, text, flags=re.S))

    for page, (label, body) in zip(tex, leaves.items()):
        page = re.sub(r"(?<!\\)%.*", "", page)
        original = formulas(r"(?<!\\)\\\[(.*?)\\\]|\\\((.*?)\\\)|\$(.*?)\$", page)
        converted = formulas(r"\$\$(.*?)\$\$|\$(.*?)\$", body)
        missing = original - converted
        if missing:
            raise ValueError(f"Formula mismatch on page {label}: {next(iter(missing))}")


def convert(source):
    split = re.split(r"\\checkfolio\{(\d+)\}", source)[1:]
    if list(map(int, split[::2])) != list(range(1, 271)):
        raise ValueError("Expected original folios 1 through 270 in order")
    pages = {int(n): page.split(r"\newpage", 1)[0]
             for n, page in zip(split[::2], split[1::2])}
    leaves = front_pages(source, inline)
    tables = table_pages(pages, inline, prose)
    for n, tex in pages.items():
        try:
            leaves[str(n)] = tables[n] if n in tables else prose(n, tex)
        except Exception as exc:
            raise ValueError(f"Conversion failed at printed page {n}") from exc

    labels = PRELIMS + list(map(str, pages)) + ["Errata"]
    if any(not leaves[label].strip() for label in labels):
        raise ValueError("Empty page")
    check_formulas(source, {label: leaves[label] for label in labels})
    parts = []
    for pos, label in enumerate(labels, 1):
        body = leaves[label]
        if label == "A":
            title, body = body.split("\n\n", 1)
            parts.append(title)
        # Ordinary Markdown headings are also durable, grep-friendly page boundaries.
        parts.append(f"#### [Page {label}](paper.pdf#page={pos})")
        if label in ("244", "253"):
            parts.append("## Table " + ("I" if label == "244" else "II"))
        parts.append(body)
    md = "\n\n".join(parts) + "\n"
    articles = re.findall(r"^\*\*\((\d+)\)\*\*", md, re.M)
    if list(map(int, articles)) != list(range(1, 137)):
        raise ValueError(f"Check article sequence ({len(articles)} starts)")
    return md


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    md = convert(args.source.read_text(encoding="utf-8"))
    if args.check:
        if md != PAPER.read_text(encoding="utf-8"):
            raise SystemExit("paper.md does not match the supplied edition")
    else:
        PAPER.write_text(md, encoding="utf-8")


if __name__ == "__main__":
    main()
