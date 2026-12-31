"""Read the English preliminaries, Roman folios and printed errata from the edition."""
import re


def _text(tex, inline):
    """Convert links separately so punctuation in URLs never enters the prose filter."""
    links = []

    def link(m):
        cmd, arg, label = m.groups()
        if cmd == "edpage":
            url, label = "#page-" + arg, arg
        elif cmd == "hyperlink":
            target = {"notice.0": "I", "contents.0": "V", "errata.0": "Errata"}
            url = "#page-" + (arg[5:] if arg.startswith("page.") else target[arg])
        else:
            url = arg.replace(r"\%", "%").replace(r"\#", "#")
            url = url.replace("(", "%28").replace(")", "%29")
        links.append(f"[{inline(label)}]({url})")
        return f"CXREF{len(links)}END"

    tex = tex.replace(r"\OE ", "Œ").replace("\\`e", "è").replace(r"\LaTeX{}", "LaTeX")
    tex = tex.replace(r"\ldots{}", "…").replace(r"\enspace", " ").replace("\\ ", " ")
    tex = re.sub(r"\\textsuperscript\{([123])\}", lambda m: "¹²³"[int(m[1])-1], tex)
    tex = re.sub(r"\\(href|hyperlink|edpage)\{([^{}]+)\}(?:\{([^{}]+)\})?", link, tex)
    tex = re.sub(r"\\noindent\b\s*", "", tex)
    result = inline(tex)
    for n, value in enumerate(links, 1):
        result = result.replace(f"CXREF{n}END", value)
    return result


def _title(tex, inline):
    center, colophon = tex.split(r"\end{center}")
    center = center.split(r"\begin{center}")[1].replace(r"\\", " ")
    center = re.sub(r"\\(?:vspace|rule|color|fontsize)(?:\{[^{}]+\})+", "", center)
    center = re.sub(r"\\(?:large|scshape|itshape|selectfont|vfill|smallskip|medskip|edlabel)\b", "", center)
    center = re.sub(r"\\textit\{([^{}]+)\}", r"*\1*", center)
    center = center.replace("{", "").replace("}", "")
    fields = [_text(s, inline) for s in center.split(r"\par") if s.strip()]
    author, position, title, conjunction, sub, rest, place, imprint, credit, names, date = fields
    notes = colophon.split(r"\raggedright", 1)[1].rsplit(r"\par}", 1)[0]
    return "\n\n".join([
        "# " + title, f"*{conjunction}* {sub} {rest}", f"**{author}**  \n*{position}*",
        f"{place}  \n{imprint}", f"**{credit}**  \n{names}  \n{date}",
        *(_text(s.replace(r"\smallskip", ""), inline) for s in notes.split(r"\par")),
    ])


def _excerpt(tex, inline):
    date, body = re.fullmatch(r"\\edextract\{(.*?)\}\{%?(.*)\}", tex, re.S).groups()
    lines = ["**" + _text(date.replace(r"\quad", " "), inline) + "**"]
    body = re.sub(r"\\begingroup\\advance\\leftskip by \d+pt", "", body)
    body = body.replace(r"\endgroup", "").replace(r"\llap{\textbullet\enspace}", "- ")
    for part in re.split(r"\\par\b", body):
        line = _text(part, inline)
        if not (line.startswith("- ") and lines[-1].startswith("- ")):
            lines.append("")
        lines.append(line)
    return "\n".join("> " + line if line else ">" for line in lines)


def _prose(tex, inline):
    # Keep display equations and original notes separate from their paragraphs.
    tex = re.sub(r"\\\[(.*?)\\\]", r"\n\n$$\1$$\n\n", tex, flags=re.S)
    tex = re.sub(r"\\(?:medskip|vspace\{[^{}]+\})", "", tex)
    for block in re.split(r"\n\s*\n", tex.strip()):
        block = block.strip()
        if block.startswith("$$"):
            yield "$$\n" + block[2:-2].strip() + "\n$$"
        elif block.startswith(r"\edextract"):
            yield _excerpt(block, inline)
        else:
            prefix = "*Note* " if re.match(r"\\noindent\s*\(\*+\)", block) else ""
            yield prefix + _text(block, inline)


def _essay(tex, inline):
    head, byline = re.search(r"\\edhead\{(.+?)\}\{(.+?)\}", tex).groups()
    if r"\pdfbookmark" in tex:  # The second foreword page repeats the running head.
        title, name = re.search(r"\\pdfbookmark\[0\]\{(.+?) by (.+?)\}", tex).groups()
        if (title.upper(), name.upper()) != (head, byline):
            raise ValueError("Foreword bookmark and byline disagree")
        yield f"## {title}\n\n*{name}*"
    body = tex[tex.index(r"\noindent"):]
    main, _, notes = body.partition(r"\edrule")
    yield from _prose(main.replace(r"\vfill", ""), inline)
    if notes:
        notes = notes.split(r"\raggedright", 1)[1].rsplit(r"\par}", 1)[0]
        for note in notes.split(r"\par"):
            yield "*Note* " + _text(note, inline)


def _contents(tex, inline):
    lines = []
    if r"\centerline" in tex:
        title = re.search(r"\\bfseries (.+?)\}", tex).group(1)
        lead = tex.split(r"\medskip", 1)[1].split(r"\coriolisheading", 1)[0]
        lines.extend(["## " + title.title().replace(" Of ", " of "), "", _text(lead, inline), ""])
        tex = tex[tex.index(r"\coriolisheading"):]
    start_table = True
    for row in tex.splitlines():
        row = row.strip()
        if row in {"", r"\clabels", r"\endgroup"}:
            continue
        if row.startswith(r"\coriolisheading"):
            lines.extend(["", "### " + row.split("{")[1][:-1].title(), ""])
            start_table = True
        elif row.startswith(r"\centry"):
            article, subject, page = re.fullmatch(r"\\centry\{(.+?)\}\{(.*)\}\{(\d+)\}", row).groups()
            if start_table:
                label = "Table" if "$" in article else "Article"
                lines.extend([f"| {label} | Subject | Page |", "| --- | --- | --- |"])
                start_table = False
            article = article.replace("*", r"\*")
            lines.append(f"| {article} | {_text(subject, inline)} | [{page}](#page-{page}) |")
        elif row.startswith(r"\noindent\hyperlink"):
            page, subject = re.search(r"page\.(\d+)\}\{\\parbox\[t\]\{.*?\}\{(.*?)\}\}", row).groups()
            lines.append(f"{_text(subject, inline)} [{page}](#page-{page})")
        else:
            raise ValueError(f"Unexpected contents row: {row}")
    return "\n".join(lines).strip()


def _errata(tex, inline):
    lines = ["## Errata", "", "| Page | Correction |", "| --- | --- |"]
    rows = tex.split(r"\begin{tabular}")[1].split(r"\end{tabular}")[0].splitlines()[1:]
    for row in rows:
        page, action = re.fullmatch(
            r"\\hyperlink\{page\.(\d+)\}\{[^}]+\},\s*&\s*(.*?)(?:\\\\(?:\[\d+pt\])?)?",
            row.strip(),
        ).groups()
        lines.append(f"| [{page}](#page-{page}) | {_text(action, inline)} |")
    return "\n".join(lines)


def front_pages(source, inline):
    """Return Markdown keyed by the same preliminary labels used in the PDF."""
    leaves = re.split(r"\\checkleaf\{(\d+)\}", source)[1:]
    pages = {}
    labels = "A B C D I II III IV V VI VII VIII".split()
    for number, raw in zip(leaves[::2], leaves[1::2]):
        n = int(number)
        tex = re.sub(r"(?m)^\s*%[^\n]*$", "", raw.split(r"\newpage")[0]).strip()
        if n == 1:
            md = _title(tex, inline)
        elif n <= 4:
            md = "\n\n".join(_essay(tex, inline))
        elif n <= 8:
            md = ""
            if n == 5:
                md = "## Notice\n\n"
                tex = tex.split(r"\setlength{\parindent}{20pt}", 1)[1]
            md += "\n\n".join(_prose(tex.split(r"\newcommand", 1)[0], inline))
        elif n <= 12:
            md = _contents(tex, inline)
        elif n == 283:
            md = _errata(tex, inline)
        else:
            raise ValueError(f"Unexpected preliminary leaf {n}")
        pages["Errata" if n == 283 else labels[n-1]] = md
    if list(pages) != labels + ["Errata"]:
        raise ValueError("Missing or reordered preliminary leaves or errata")
    return pages
