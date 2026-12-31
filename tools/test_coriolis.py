"""Run with python tools/test_coriolis.py after regenerating submission 038."""

from html.parser import HTMLParser
import re
import unittest

import build
from coriolis_reader import GALLICA, LABELS, SECTIONS


class BookLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = {}
        self.page = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "section":
            self.page = attrs["id"]
        if tag == "a":
            self.links.setdefault(self.page, []).append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "section":
            self.page = None


class ReaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sid = "centaurxiv-2026-038"
        cls.meta = next(m for m in build._scan_submissions_full() if m["id"] == sid)
        cls.path = build.SUBMISSIONS_DIR / sid
        cls.md = (cls.path / "paper.md").read_text(encoding="utf-8")
        cls.html = build.render_paper_html(cls.meta, cls.md)
        cls.book = BookLinks()
        cls.book.feed(cls.html)

    def test_generated_reader(self):
        self.assertTrue(self.html == (self.path / "index.html").read_text(encoding="utf-8"),
                        "Rebuild 038 after editing its source")
        self.assertEqual(self.html.count('<p class="subjects">'), 4)
        self.assertEqual(self.html.count("<blockquote>"), 2)
        self.assertEqual(self.html.count("<table>"), 30)
        self.assertNotIn("MATHPLACEHOLDER", self.html)

    def test_pages_and_links(self):
        ids = self.book.ids
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([i for i in ids if i.startswith("page-")],
                         ["page-" + label for label in LABELS])
        self.assertEqual([i for i in ids if i.startswith("article-")],
                         [f"article-{n}" for n in range(1, 137)])
        for links in self.book.links.values():
            for link in links:
                if link.startswith("#"):
                    self.assertIn(link[1:], ids)
        for key in SECTIONS:
            self.assertIn("#page-" + key, self.book.links[None])
        for pos, label in enumerate(LABELS, 1):
            links = self.book.links["page-" + label]
            self.assertIn(f"paper.pdf#page={pos}", links)
            self.assertEqual([l for l in links if l.startswith(GALLICA + "/f")],
                             [f"{GALLICA}/f{pos - 2}.item"] if pos > 4 else [])

    def test_transcription(self):
        page = self.md.split("#### [Page 37](paper.pdf#page=49)")[1].split("####")[0]
        self.assertIn("pz+p'z'+p''z''", page)
        self.assertIn("living force", page)
        self.assertEqual(len(re.findall(r"^\*Note(?: continued)?\*", self.md, re.M)), 49)

    def test_wrong_pdf_destination_rejected(self):
        with self.assertRaises(ValueError):
            build.render_paper_html(self.meta, self.md.replace("#page=49)", "#page=48)"))


if __name__ == "__main__":
    unittest.main()
