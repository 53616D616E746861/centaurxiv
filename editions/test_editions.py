import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

from PIL import Image
import yaml

import build
import scans

SAMPLE = """#### [Page iv](source.pdf#page=1)

## Preface

A note.[^iv-1]

[^iv-1]: First half.

#### [Page 1](source.pdf#page=2)

## Motion

The energy is $\\frac{1}{2}mv^2$.

*Note 1 continued from page iv.* Second half.
"""


class EditionTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.work = root / "example-1880"
        self.work.mkdir()
        self.out = root / "out"
        self.out.mkdir()
        self.meta = dict(title="Example", author="A. Author", year=1880, printing="1880",
                         kind="transcription", language="en", status="working",
                         rights="Test fixture", contributors=["A. Agent (transcription)"],
                         source="source.pdf")
        self.write(SAMPLE)
        blank = Image.new("RGB", (160, 220), "white")
        blank.save(self.work / "source.pdf", save_all=True, append_images=[blank])
        cache = patch.object(scans, "CACHE", root / "cache")
        cache.start()
        self.addCleanup(cache.stop)

    def write(self, md):
        (self.work / "metadata.yaml").write_text(yaml.safe_dump(self.meta))
        (self.work / "paper.md").write_text(md, encoding="utf-8")

    def test_local_publication(self):
        self.write(SAMPLE + '\n<script>bad()</script>\n\n[X](javascript:bad)\n')
        (self.work / "private.txt").write_text("proofing log")
        meta = build.edition(self.work, self.out)
        build.catalog([meta], self.out)
        published = self.out / self.work.name
        html = (published / "index.html").read_text()
        for name in ("source.pdf", "scans/iv.webp", "scans/1.webp", "cover.jpg", "paper.md", "metadata.yaml"):
            self.assertTrue((published / name).is_file(), name)
        self.assertFalse((published / "private.txt").exists())
        self.assertIn('href="#continued-1"', html)
        self.assertIn('id="note-iv-1"', html)
        self.assertIn('href="source.pdf#page=2"', html)
        self.assertIn("<mfrac>", html)
        self.assertNotIn("bad()", html)
        self.assertNotIn("javascript:", html)
        self.assertIn("example-1880/paper.md", (self.out / "llms.txt").read_text())

    def test_catalog_sitemap(self):
        first = build.metadata(self.work)
        second = dict(first, slug="another-book")
        build.catalog([first, second], self.out)
        sitemap = ElementTree.parse(self.out / "sitemap.xml")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        self.assertCountEqual([loc.text for loc in sitemap.findall("s:url/s:loc", ns)],
                              [build.LIVE, build.LIVE + "example-1880/", build.LIVE + "another-book/"])
        self.assertIn(f"Sitemap: {build.LIVE}sitemap.xml", (self.out / "robots.txt").read_text())

    def test_contributor_credits(self):
        self.meta["contributors"] = [
            "Editor & Co. (proofreading)",
            {"name": "Rowan", "role": "transcription", "type": "ai_agent"},
            {"name": "Alex", "role": "editing"},
            {"name": "Alex", "role": "review", "url": "https://example.org/alex"},
            {"name": "Rowan & <Fern>", "role": "figures <1–3>", "type": "ai_agent",
             "url": "https://example.org/?a=1&b=2#profile", "identifier": "did:example:fern",
             "provider": "Example Labs", "model_family": "Example", "model_version": "4.0",
             "harness": "Example app", "steward": "Example steward"},
        ]
        self.write(SAMPLE)
        build.edition(self.work, self.out)
        published = self.out / self.work.name
        html = (published / "index.html").read_text()
        self.assertIn("Editor &amp; Co. (proofreading)", html)
        self.assertIn("Rowan (transcription)", html)
        self.assertIn("Alex (editing)", html)
        self.assertIn('href="https://example.org/alex"', html)
        self.assertIn('href="https://example.org/?a=1&amp;b=2#profile"', html)
        self.assertIn("Rowan &amp; &lt;Fern&gt;</a> (figures &lt;1–3&gt;)", html)
        self.assertIn('href="metadata.yaml"', html)
        self.assertNotIn("did:example:fern", html)
        self.assertNotIn("Example steward", html)
        self.assertEqual((published / "metadata.yaml").read_bytes(), (self.work / "metadata.yaml").read_bytes())

    def test_mixed_translation_team(self):
        self.meta = yaml.safe_load((build.ROOT / "metadata-template.yaml").read_text(encoding="utf-8"))
        human, agent, proofreader = self.meta["contributors"]
        self.assertEqual((human["type"], agent["type"]), ("human", "ai_agent"))
        self.assertEqual(set(proofreader), {"name", "role"})
        human.update(url="https://example.org/alex", notes="Also credited as A. Reader.", affiliation="Library")
        agent.update(url="https://example.org/agents/rowan", notes="Formerly Rowan Finch.")
        self.write(SAMPLE)
        meta = build.edition(self.work, self.out)
        build.catalog([meta], self.out)
        book = self.out / self.work.name
        html = (book / "index.html").read_text()
        credits = html.split("<summary>About this translation</summary>")[1].split("</details>")[0]
        positions = []
        for person in (human, agent):
            link = f'href="{person["url"]}" rel="ugc">{person["name"]}</a> ({person["role"]})'
            positions.append(credits.index(link))
            self.assertNotIn(person["contribution"], html)
            self.assertNotIn(person["notes"], html)
        positions.append(credits.index(f'{proofreader["name"]} ({proofreader["role"]})'))
        self.assertEqual(positions, sorted(positions))
        published = yaml.safe_load((book / "metadata.yaml").read_text())
        self.assertEqual(published["contributors"], self.meta["contributors"])
        catalog = (self.out / "index.html").read_text()
        self.assertIn(f'<p class="author">{self.meta["author"]}</p>', catalog)
        self.assertIn(self.meta["author"], (self.out / "llms.txt").read_text())

    def test_invalid_credits(self):
        for bad in (None, " ", {"name": "Rowan"}, {"role": "editing"},
                    {"name": "Rowan", "role": "editing", "notes": ["not text"]},
                    {"name": "Rowan", "role": " ", "type": "human"}):
            with self.subTest(credit=bad), self.assertRaises(ValueError):
                build.check_credit(bad)
        for url in ("javascript:alert(1)", "//example.org", "https://", "https://name:pass@example.org",
                    'https://example.org/"onload="bad', "https://example.org:bad", "https://[broken",
                    "https://example.org/\nprofile", ["https://example.org"]):
            with self.subTest(url=url), self.assertRaises(ValueError):
                build.check_credit({"name": "Rowan", "role": "editing", "url": url})

    def test_pinned_remote_and_offline_check(self):
        data = (self.work / "source.pdf").read_bytes()
        (self.work / "source.pdf").unlink()
        self.meta.update(source="https://example.org/book.pdf", sha256=hashlib.sha256(data).hexdigest())
        self.write(SAMPLE.replace("source.pdf", self.meta["source"]))
        with patch("scans.build_opener", side_effect=AssertionError("unexpected network")):
            build.edition(self.work)
            scans.CACHE.mkdir()
            (scans.CACHE / (self.meta["sha256"] + ".pdf")).write_bytes(data)
            build.edition(self.work, self.out)
        self.assertFalse((self.out / self.work.name / "source.pdf").exists())

    def test_wrong_digest_never_cached(self):
        from io import BytesIO
        with patch("scans.build_opener") as opener:
            opener.return_value.open.return_value = BytesIO(b"wrong bytes")
            with self.assertRaisesRegex(ValueError, "changed"):
                scans.original(self.work, dict(source="https://example.org/x.pdf", sha256="a"*64))
            self.assertEqual(list(scans.CACHE.iterdir()), [])

    def test_bad_submissions(self):
        for before, after in (("Page 1", "Page iv"), ("#page=2", "#page=1"),
                              ("#page=1", "#page=0"), ("source.pdf", "different.pdf"),
                              ("[^iv-1]:", "[^iv-2]:"), ("from page iv", "from page v"),
                              ("## Motion", "[broken](#page-no)"), ("mv^2$", "mv^2")):
            with self.subTest(after=after):
                self.write(SAMPLE.replace(before, after))
                with self.assertRaises(ValueError):
                    build.edition(self.work)

    def test_out_of_range_pdf(self):
        self.write(SAMPLE.replace("#page=2", "#page=3"))
        with self.assertRaisesRegex(ValueError, "outside"):
            build.edition(self.work, self.out)

    def test_supplement_after_pdf(self):
        marker = "#### [Supplement S1](https://example.org/scan.jpg)"
        self.write(SAMPLE + f"\n{marker}\n\n## Notice\n\nLast word.\n")
        with self.assertRaises(FileNotFoundError):
            build.edition(self.work)
        scan = self.work / "supplements/S1.jpg"
        scan.parent.mkdir()
        Image.new("RGB", (150, 200), "white").save(scan)
        build.edition(self.work, self.out)
        book = self.out / self.work.name
        self.assertEqual((book / "supplements/S1.jpg").read_bytes(), scan.read_bytes())
        html = (book / "index.html").read_text()
        self.assertIn('href="source.pdf#page=2"', html)
        self.assertIn('data-scan="supplements/S1.jpg"', html)
        self.assertIn('value="#page-S1">Notice · S1', html)
        self.assertIn('href="https://example.org/scan.jpg"', html)
        self.assertNotIn("PDF None", html)

    def test_supplements_require_a_separate_https_scan_and_follow_the_pdf(self):
        supplement = "\n#### [Supplement S1](https://example.org/image.jpg)\n\nText.\n"
        for bad in (supplement + SAMPLE, SAMPLE + supplement + supplement,
                    SAMPLE + supplement + "\n#### [Page 2](source.pdf#page=3)\n\nText.",
                    SAMPLE + supplement.replace("https://", "javascript:"),
                    SAMPLE + supplement.replace("image.jpg", "source.pdf#page=2")):
            with self.subTest(md=bad), self.assertRaises(ValueError):
                build.split_pages(bad, build.metadata(self.work))


if __name__ == "__main__":
    unittest.main()
