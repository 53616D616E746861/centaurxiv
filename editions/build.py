"""Build an independent, static Editions site. --check never downloads a PDF."""
import argparse
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

import yaml
from PIL import Image

import reader
import annotations
from scans import MAX_ASSET, facsimiles

ROOT = Path(__file__).resolve().parent
LIVE = "https://editions.centaurxiv.org/"
GUIDE = "https://github.com/53616D616E746861/centaurxiv/tree/main/editions"
CORIOLIS = "https://centaurxiv.org/papers/centaurxiv-2026-038/"
CORIOLIS_SLUG = "coriolis-1829"
PAGE = re.compile(r"^#### \[(Page|Advertisement|Supplement) ([A-Za-z0-9-]+)\]"
                  r"\(([^ #\n]+)(?:#page=([1-9]\d*))?\)[ \t]*$", re.M)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def public_https(url):
    try:
        parts = urlsplit(url)
        return (parts.scheme == "https" and parts.hostname and parts.username is None
                and parts.port != 0 and not re.search(r'[\s\x00-\x1f\x7f\\<>"]', url))
    except ValueError:
        return False


def check_credit(credit):
    """Accept the original one-line credit or a name and role with optional details."""
    if isinstance(credit, str):
        require(credit.strip(), "Empty contributor credit")
        return
    require(isinstance(credit, dict), "Give a contributor credit or a name and role")
    for key in ("name", "role"):
        require(isinstance(credit.get(key), str) and credit[key].strip(), f"Missing contributor {key}")
    require(credit.get("type") in (None, "", "human", "ai_agent"), "Use human or ai_agent for contributor type")
    # Older credits can still contain an identifier.
    for key in ("url", "affiliation", "contribution", "notes", "provider", "model_family",
                "harness", "steward", "identifier"):
        require(credit.get(key) is None or isinstance(credit[key], str), f"Expected text for contributor {key}")
    version = credit.get("model_version")
    require(version is None or type(version) in (str, int, float), "Expected a contributor model version")
    if url := credit.get("url"):
        require(public_https(url), "Use an HTTPS contributor URL without credentials")


def metadata(work):
    require(re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", work.name)
            and work.name not in ("assets", "notes", CORIOLIS_SLUG),
            f"Invalid or reserved directory name {work.name}")
    require(not work.is_symlink() and not any(p.is_symlink() for p in work.rglob("*")),
            "Use regular files, not symlinks")
    m = yaml.safe_load((work / "metadata.yaml").read_text(encoding="utf-8"))
    require(isinstance(m, dict), "Expected a metadata mapping")
    for key in ("title", "author", "printing", "kind", "language", "status", "rights", "source"):
        require(isinstance(m.get(key), str) and m[key].strip(), f"Missing or empty {key}")
    for key in ("description", "notes", "source_record"):
        require(key not in m or isinstance(m[key], str), f"Expected text for {key}")
    require(type(m.get("year")) is int, "Use an integer for the original publication year")
    require(m["kind"] in ("translation", "transcription"), "Unknown kind")
    require(m["status"] in ("working", "proofread"), "Unknown review status")
    require(isinstance(m.get("contributors"), list) and m["contributors"], "List contributors and roles")
    for credit in m["contributors"]:
        check_credit(credit)
    require(isinstance(m.get("index", []), list), "index must list printed page labels")
    m["index"] = [str(x) for x in m.get("index", [])]
    m["slug"] = work.name
    for url in (m["source"], m.get("source_record")):
        if url is None or (url == "source.pdf" and url == m["source"]):
            continue
        u = urlsplit(url)
        require(u.scheme == "https" and u.hostname and not u.username and not u.fragment
                and not re.search(r'[\s\\<>"]', url), f"Expected a public HTTPS URL without a fragment: {url}")
    local = work / "source.pdf"
    if m["source"] == "source.pdf":
        require(local.is_file() and local.stat().st_size <= MAX_ASSET, "Missing or oversized source.pdf")
        with local.open("rb") as f:
            require(f.read(5) == b"%PDF-", "Expected a PDF file")
    else:
        require(not local.exists(), "Choose a PDF URL or a checked-in source.pdf")
        require(re.fullmatch("[a-f0-9]{64}", str(m.get("sha256", ""))), "Give the PDF's lowercase sha256")
    return m


def split_pages(md, meta):
    marks = list(PAGE.finditer(md))
    require(marks and len(marks) == len(re.findall(r"^#### ", md, flags=re.M)),
            "Use a valid linked #### heading for each page")
    pages, seen = [], set()
    for i, match in enumerate(marks):
        kind, number, source, n = match.groups()
        label = f"{kind} {number}"
        key = "ad-" + number if kind == "Advertisement" else number
        require(key.lower() not in seen, f"Duplicate page {key}")
        if kind == "Supplement":
            require(pages and n is None and public_https(source),
                    "Append supplements after the main text with a direct HTTPS scan link")
            origin = dict(pdf=None, supplement=source, scan=f"supplements/{key}.jpg")
        else:
            require(n and source == meta["source"], f"{label} needs a page in the source PDF")
            require(not pages or (pages[-1]["pdf"] is not None and int(n) > pages[-1]["pdf"]),
                    f"Out-of-order PDF position for {label}")
            origin = dict(pdf=int(n), scan=f"scans/{key}.webp")
        end = marks[i+1].start() if i+1 < len(marks) else len(md)
        body = md[match.end():end].strip()
        require(body, f"{label} is empty. Mark intentional blanks explicitly.")
        seen.add(key.lower())
        pages.append(dict(key=key, label=label, body=body, **origin))
    require(set(meta["index"]) <= {p["key"] for p in pages}, "Unknown index page")
    return pages


class Links(HTMLParser):
    """Check final destinations, including contents options and references across pages."""
    def __init__(self, html):
        super().__init__()
        self.ids, self.refs = set(), set()
        self.feed(html)
        self.close()
        require(not self.refs - self.ids, f"Unresolved links {sorted(self.refs - self.ids)}")

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if ident := attrs.get("id"):
            require(ident not in self.ids, f"Duplicate ID {ident}")
            self.ids.add(ident)
        ref = attrs.get("value" if tag == "option" else "href", "")
        if ref.startswith("#"):
            self.refs.add(ref[1:])


def attach_notes(meta, pages):
    folder = ROOT / "notes" / meta["slug"]
    meta["community"] = annotations.load(folder, pages, check_credit)
    keys = {n["page"] for n in meta["community"]}
    meta["annotated_pages"] = [p for p in pages if p["key"] in keys]


def coriolis():
    # The English text and reader have a single canonical home on centaurXiv.
    meta = dict(slug=CORIOLIS_SLUG, source="paper.pdf", index=[],
                title="On the Calculation of the Effect of Machines", author="Gaspard-Gustave de Coriolis")
    md = ROOT.parent / "papers" / "centaurxiv-2026-038" / "paper.md"
    pages = split_pages(md.read_text(encoding="utf-8"), meta)
    for p in pages:
        if p["pdf"] is not None and p["pdf"] > 4:  # Four English leaves, then two cover sheets in the BnF PDF.
            p["original"] = f'https://gallica.bnf.fr/ark:/12148/bpt6k1068268/f{p["pdf"]-2}.item'
    attach_notes(meta, pages)
    return meta


def edition(work, out=None):
    m = metadata(work)
    md = (work / "paper.md").read_text(encoding="utf-8")
    pages = split_pages(md, m)
    attach_notes(m, pages)
    html = reader.render(m, pages, work)
    Links(html)
    figures = set(re.findall(r'<img src="(figures/[^"]+)"', html))
    supplements = {p["scan"] for p in pages if "supplement" in p}
    for src in figures | supplements:
        with Image.open(work / src) as img:
            require(img.format in ("WEBP", "JPEG", "PNG"), f"Invalid image {src}")
            if src in supplements:
                require(img.format == "JPEG" and (work / src).stat().st_size <= MAX_ASSET,
                        f"Invalid or oversized supplementary JPEG {src}")
            img.verify()
    if out:
        book = out / work.name
        book.mkdir()
        (book / "index.html").write_text(html, encoding="utf-8")
        for name in ("paper.md", "metadata.yaml", *sorted(figures | supplements)):
            dest = book / name
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(work / name, dest)
        facsimiles(m, [p for p in pages if p["pdf"] is not None], work, book)
        cover = work / "cover.jpg"
        if cover.is_file():
            with Image.open(cover) as img:
                require(img.format == "JPEG", "cover.jpg must be a JPEG")
                img.verify()
            shutil.copyfile(cover, book / "cover.jpg")
        else:
            with Image.open(book / pages[0]["scan"]) as img:
                img.thumbnail((360, 480))
                img.convert("RGB").save(book / "cover.jpg", quality=88)
    print(f"{work.name}: {len(pages)} pages, {len(figures)} figures, {html.count('<math ')} equations")
    return m


def catalog(books, out, translation=None):
    entries = []
    summaries = []
    # Coriolis has its canonical reader and sitemap entry on the main site.
    locations = [LIVE]
    texts = [
        "# centaurXiv Editions", "",
        "We welcome transcriptions and translations of scanned books, both fiction and nonfiction.", "",
        "Page headings link to PDF images. Supplement headings link to scans from other copies.",
        "Printed numbers and PDF positions can differ.",
        f"[How to submit an edition or suggest a correction]({GUIDE})",
        f"[Community notes index (JSON)]({LIVE}notes.json) · [Contribute a note]({GUIDE}#community-notes)",
        "Notes are separate reader contributions. The passage and body fields contain Markdown.",
        "", "## Texts", "",
        f"- [Gaspard-Gustave de Coriolis, On the Calculation of the Effect of Machines (1829)]({CORIOLIS}paper.md) "
        "English translation by Samantha White and Rheon (ChatGPT).",
    ]

    def notes_link(meta):
        if not meta or not meta.get("community"):
            return ""
        summary = annotations.publish(meta, meta["annotated_pages"], out, LIVE, GUIDE,
                                      CORIOLIS if meta is translation else None)
        summaries.append(summary)
        locations.append(summary["url"])
        texts.append(f'  - [Community notes]({summary["url"]}) · [JSON]({summary["notes_url"]})')
        return f'<a href="notes/{meta["slug"]}/">Community notes ({summary["count"]})</a>'

    translation_link = notes_link(translation)
    for m in sorted(books, key=lambda b: (b["year"], b["slug"])):
        slug, title, author = m["slug"], escape(m["title"]), escape(m["author"])
        status = f'{m["status"].capitalize()} {m["kind"]}'
        url = slug + "/"
        locations.append(LIVE + url)
        pdf = url + "source.pdf" if m["source"] == "source.pdf" else escape(m["source"])
        detail = escape(m.get("description") or m["printing"])
        if m["status"] == "working":
            detail += " Human proofreading is pending."
        texts.append(f'- [{m["author"]}, {m["title"]} ({m["year"]})]({LIVE}{url}paper.md) '
                     f'{status} · {m["printing"]}. [Reader]({LIVE}{url}) · [Metadata]({LIVE}{url}metadata.yaml)')
        entries.append(f'''      <article class="entry">
        <a href="{url}" tabindex="-1" aria-hidden="true"><img src="{url}cover.jpg" alt=""></a>
        <div>
          <p class="kind">{m["year"]} &nbsp;·&nbsp; {status}</p>
          <h2><a href="{url}">{title}</a></h2>
          <p class="author">{author}</p>
          <p class="detail">{detail}</p>
          <nav aria-label="{title}">
            <a href="{url}">Read book →</a>
            <a href="{url}paper.md">Markdown</a>
            <a href="{pdf}">Full scan</a>
            {notes_link(m)}
          </nav>
        </div>
      </article>''')
    annotations.write_json(out / "notes.json", {"guide": GUIDE + "#community-notes", "editions": summaries})
    template = (ROOT / "catalog.html").read_text(encoding="utf-8")
    template = template.replace("<!--CORIOLIS_NOTES-->", translation_link)
    (out / "index.html").write_text(template.replace("<!--BOOKS-->", "\n".join(entries)), encoding="utf-8")
    (out / "llms.txt").write_text("\n".join(texts) + "\n", encoding="utf-8")
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{escape(loc)}</loc></url>\n" for loc in locations)
        + "</urlset>\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"Sitemap: {LIVE}sitemap.xml\n", encoding="utf-8")
    shutil.copyfile(ROOT / "_headers", out / "_headers")
    assets = out / "assets"
    assets.mkdir()
    for name in ("editions.css", "theme-init.js", "reader.css", "reader.js", "notes.css", "coriolis.jpg"):
        shutil.copyfile(ROOT / "assets" / name, assets / name)
    for name in ("theme.css", "theme.js"):
        shutil.copyfile(ROOT.parent / "assets" / name, assets / name)


def build(check=False):
    with TemporaryDirectory(dir=ROOT) as tmp:
        out = Path(tmp)
        books = []
        for work in sorted((ROOT / "works").iterdir()):
            if work.is_dir():
                try:
                    books.append(edition(work, None if check else out))
                except Exception as err:
                    raise ValueError(f"{work.name}: {err}") from err
        folder = ROOT / "notes"
        if folder.exists():
            require(not folder.is_symlink(), "Use a regular notes directory")
            slugs = {m["slug"] for m in books} | {CORIOLIS_SLUG}
            for sub in folder.iterdir():
                require(sub.is_dir() and sub.name in slugs, f"Unknown notes directory: {sub.name}")
        catalog(books, out, coriolis())
        if not check:
            for file in out.rglob("*"):
                require(file.stat().st_size <= MAX_ASSET, f"Asset over 25 MiB: {file.name}")
            dest = ROOT / "dist"
            if dest.exists():
                shutil.rmtree(dest)
            out.rename(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate and render offline without updating dist")
    build(parser.parse_args().check)
