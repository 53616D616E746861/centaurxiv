"""Generate zoomable facsimiles only at build time, from reviewed sources."""
import hashlib
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from urllib.request import build_opener, HTTPRedirectHandler, Request

import pypdfium2 as pdfium

CACHE = Path(__file__).resolve().parent / ".cache"
MAX_ASSET = 25 * 1024**2


class DirectPDF(HTTPRedirectHandler):
    # Resolve redirects during editorial review, not on every production build.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError(f"Use the final PDF URL in metadata (redirect from {req.full_url})")


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def original(work, meta):
    if meta["source"] == "source.pdf":
        return work / "source.pdf"
    digest = meta["sha256"]
    CACHE.mkdir(exist_ok=True)
    path = CACHE / f"{digest}.pdf"
    if path.exists() and checksum(path) == digest:
        return path
    req = Request(meta["source"], headers={"User-Agent": "centaurXivEditions/1.0 (+https://centaurxiv.org/)"})
    with NamedTemporaryFile(dir=CACHE, delete=False) as temp:
        incoming = Path(temp.name)
        try:
            with build_opener(DirectPDF).open(req, timeout=90) as response:
                shutil.copyfileobj(response, temp)
            temp.close()
            if checksum(incoming) != digest:
                raise ValueError(f"Source PDF changed for {work.name}. Verify the printing and page map.")
            incoming.replace(path)
        finally:
            incoming.unlink(missing_ok=True)
    return path


def facsimiles(meta, pages, work, out):
    path = original(work, meta)
    if meta["source"] == "source.pdf":
        shutil.copyfile(path, out / "source.pdf")
    # Include image settings in the cache key. Reuse images on text-only changes.
    cache = CACHE / (checksum(path) + "-2100-q83-v1")
    cache.mkdir(parents=True, exist_ok=True)
    (out / "scans").mkdir()
    with pdfium.PdfDocument(path) as doc:
        for item in pages:
            n = item["pdf"]
            if not 1 <= n <= len(doc):
                raise ValueError(f"{item['label']} points outside {len(doc)} PDF pages")
            image = cache / f"{n}.webp"
            if not image.exists():
                page = doc[n-1]
                try:
                    bmp = page.render(scale=2100 / max(page.get_size()))
                    temp = image.with_suffix(".tmp")
                    bmp.to_pil().save(temp, format="WEBP", quality=83, method=2)
                    temp.replace(image)
                finally:
                    page.close()
            shutil.copyfile(image, out / item["scan"])
