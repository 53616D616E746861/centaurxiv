"""Page-preserving Markdown tables for the 1829 Coriolis translation."""

import re


def _args(text, pos, count):
    """Read simple nested TeX arguments, including braced column layouts."""
    args = []
    for _ in range(count):
        while text[pos].isspace():
            pos += 1
        if text[pos] != "{":
            raise ValueError(f"Expected a table argument near {text[pos:pos+50]!r}")
        start = pos
        depth = 1
        while depth:
            pos += 1
            depth += (text[pos] == "{") - (text[pos] == "}")
        args.append(text[start + 1:pos])
        pos += 1
    return args, pos


def _expand(text, macro, count, convert):
    """Expand the few layout commands that wrap text in this edition."""
    parts = []
    pos = 0
    while (start := text.find(macro, pos)) >= 0:
        args, pos2 = _args(text, start + len(macro), count)
        parts.extend([text[pos:start], convert(*args)])
        pos = pos2
    return "".join(parts) + text[pos:]


def _rows(text):
    text = re.sub(r"\\(?:hline|cline\{[^}]+\})", "", text)
    return [[cell.strip() for cell in row.split("&")]
            for row in re.split(r"\\\\(?:\[\d+pt\])?", text) if row.strip()]


def _header(text):
    """Flatten the merged cells on pp. 253–262. Lift shared units into a caption."""
    caption = []
    cells = []

    def collect(span, _layout, value):
        if span == "1":
            cells.append(value)
        else:
            nested = value.split(r"\begin{tabular}", 1)[1].split(r"\end{tabular}", 1)[0]
            _, start = _args(nested, 0, 1)
            nested = _expand(nested[start:], r"\multicolumn", 3, lambda n, fmt, val: val)
            units, labels = _rows(nested)
            caption.extend(units)
            cells.extend(labels)
        return ""

    _expand(text, r"\multicolumn", 3, collect)
    return caption, cells


def _body(number, text, headers):
    """Return the optional units caption, column labels and rows of one table."""
    if 244 <= number <= 251:
        text = _expand(text, r"\tradeC", 1, lambda title: r"\textit{" + title + r"}&&&\\")
        text = re.sub(r"\\dyn\{(\d+)\}", lambda m: "$" + m[1] + r"^{\mathrm d}$", text)
        text = text.replace(r"\dittoC", r"\textit{Same}")
        text = _expand(text, r"\multicolumn", 3, _spanning_cell)
        return [], headers["work"], _rows(text)

    if number >= 253:
        if number == 259:
            labels, text = re.split(r"\\\\\s*\\hline\s*\n", text, maxsplit=1)
        else:
            match = re.match(r"\s*\\(Coriolis\w+Heading)(?:\{\d+pt\})*", text)
            labels = headers[match[1]]
            text = text[match.end():]
        caption, cells = _header(labels)
        text = _expand(text, r"\multirow[t]", 3, lambda n, width, val: val)
        text = re.sub(r"\{\\scriptsize(.*?)\\par\}", r"\1", text, flags=re.S)
        return caption, cells, _rows(text)

    text = _expand(text, r"\shortstack", 1, lambda val: val.replace(r"\\", " "))
    text = _expand(text, r"\multicolumn", 3, _spanning_cell)
    labels, *rows = _rows(text)
    if number == 59:
        # Two pairs of columns distinguish both the process and the expansion law.
        laws = rows.pop(0)
        for col in (2, 4):
            group = labels[col]
            for i in (col, col + 1):
                labels[i] = f"{group} ({laws[i]})"
    return [], labels, rows


def _spanning_cell(span, _layout, title):
    return title + "&" * (int(span) - 1)


def _clean(text):
    text = re.sub(r"\\(?:pdfbookmark\[\d+\]|markboth)\{[^{}]*\}\{[^{}]*\}", "", text)
    text = re.sub(r"\\(?:setlength|renewcommand|rule)\{[^{}]*\}\{[^{}]*\}", "", text)
    text = re.sub(r"\\(?:begin|end)\{center\}", "\n\n", text)
    text = re.sub(r"\\(?:small|footnotesize|bigskip|medskip|smallskip|begingroup|endgroup|"
                  r"CoriolisTableSetup|centering|hfill|RaggedRight|scriptsize)\b", "", text)
    text = re.sub(r"\\textsc\{([^{}]+)\}", r"\1", text)
    return text.replace(r"\dotfill", " … ").strip()


def table_pages(pages, inline, prose) -> dict[int, str]:
    """Convert the source edition's actual tables without joining neighboring leaves."""
    raw = {n: re.sub(r"(?m)(?<!\\)%.*$", "", page) for n, page in pages.items()
           if r"\begin{tabular}" in page or r"\begin{worktable}" in page}
    headers = {}
    for page in raw.values():
        for m in re.finditer(r"\\newcommand\{\\(Coriolis\w+)\}(?:\[\d+\])?", page):
            headers[m[1]] = _args(page, m.end(), 1)[0][0]
    work = raw[244].split(r"\hline", 2)[1]
    headers["work"], = _rows(work)

    def cell(s):
        for key in ("CoriolisWorkPoint", "CoriolisObservers"):
            s = s.replace("\\" + key, headers[key])
        return inline(re.sub(r"\\par\b", " ", _clean(s))).replace("|", r"\|")

    result = {}
    for n, page in raw.items():
        env = "worktable" if 244 <= n <= 251 else "tabular"
        if env == "worktable":
            prefix, table = page.split(r"\begin{worktable}", 1)
        else:
            # Discard definitions before locating the body (some headers contain tables).
            prefix, _, body = page.rpartition(r"\begingroup")
            pre, table = body.split(r"\begin{tabular}", 1)
            prefix += pre
            _, pos = _args(table, 0, 1)
            table = table[pos:]
        prefix = prefix.split(r"\newcommand", 1)[0]
        table, suffix = table.rsplit(r"\end{" + env + "}", 1)
        caption, labels, rows = _body(n, table, headers)

        def line(cells):
            if len(cells) != len(labels):
                raise ValueError(f"Uneven table on p. {n}: {cells!r}")
            return "| " + " | ".join(cell(c) for c in cells) + " |"

        lines = [line(labels), "| " + " | ".join(["---"] * len(labels)) + " |"]
        lines.extend(line(row) for row in rows)
        before, after = _clean(prefix), _clean(suffix.removeprefix(r"\par"))
        blocks = [prose(n, before) if before else "", *map(cell, caption), "\n".join(lines),
                  prose(n, after) if after else ""]
        result[n] = "\n\n".join(block for block in blocks if block)
    return result
