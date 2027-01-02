import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import yaml

import annotations
import build
from build import ROOT as BUILD_ROOT

SAMPLE = """---
page: "1"
kind: context
title: A closer look
passage: >-
  The term $x^2$
contributors:
  - name: A. Reader
    role: identified the passage
    url: https://example.org/reader
  - name: Rae
    type: ai_agent
    role: verified the calculation
    notes: Formerly credited as R.
---
The [source](https://example.org/#page=2) gives $x^2$.
"""


class AnnotationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "out"
        self.out.mkdir()
        self.work = self.root / "works" / "example"
        self.work.mkdir(parents=True)
        self.folder = self.root / "notes" / "example"
        self.folder.mkdir(parents=True)
        self.file = self.folder / "a-note.md"
        self.file.write_text(SAMPLE)
        self.meta = dict(title="Test", author="Author", year=1900, printing="First printing",
                         kind="transcription", language="en", status="working", rights="Test",
                         contributors=["Test"], source="https://example.org/book.pdf", sha256="0"*64,
                         reader_url='https://wrong.invalid/"')
        (self.work / "metadata.yaml").write_text(yaml.safe_dump(self.meta))
        self.book = ("#### [Page iv](https://example.org/book.pdf#page=1)\n\nPreface\n\n"
                     "#### [Page 1](https://example.org/book.pdf#page=2)\n\nThe term  $x^2$.[^1-1]\n\n"
                     "[^1-1]: Original footnote.")
        (self.work / "paper.md").write_text(self.book)

    def render(self):
        with patch.object(build, "ROOT", self.root), patch.object(build, "facsimiles"):
            (self.work / "cover.jpg").write_bytes((BUILD_ROOT / "assets" / "coriolis.jpg").read_bytes())
            meta = build.edition(self.work, self.out)
        build.catalog([meta], self.out)
        return (self.out / "example" / "index.html").read_text()

    def test_notes_and_book_stay_separate(self):
        (self.folder / "other.md").write_text(SAMPLE.replace("context", "erratum"))
        (self.folder / "preface.md").write_text(SAMPLE.replace('"1"', '"iv"').replace("The term $x^2$", "Preface"))
        html = self.render()
        self.assertIn('href="../notes/example/#page-1"', html)
        self.assertIn(">2 notes</a>", html)
        self.assertIn(">1 note</a>", html)
        self.assertIn('id="note-1-1"', html)
        self.assertNotIn("A closer look", html)
        self.assertEqual((self.out / "example/paper.md").read_text(), self.book)
        dest = self.out / "notes/example"
        companion = (dest / "index.html").read_text()
        build.Links(companion)
        self.assertIn("Apparent error in the original", companion)
        self.assertIn("Context", companion)
        self.assertIn("<msup>", companion)
        self.assertIn("A. Reader", companion)
        self.assertIn("Rae", companion)
        self.assertNotIn("wrong.invalid", companion)
        records = json.loads((dest / "notes.json").read_text())["notes"]
        self.assertEqual([n["id"] for n in records], ["preface", "a-note", "other"])
        self.assertEqual(records[1]["source_url"], "https://example.org/book.pdf#page=2")
        self.assertEqual(records[1]["page_url"], build.LIVE + "example/#page-1")
        self.assertEqual(records[1]["url"], build.LIVE + "notes/example/#note-a-note")
        self.assertIn("$x^2$", records[1]["body"])
        self.assertEqual(records[1]["contributors"][1]["type"], "ai_agent")
        self.assertEqual(records[1]["contributors"][1]["notes"], "Formerly credited as R.")
        self.assertNotIn("Formerly credited as R.", companion)
        catalog = json.loads((self.out / "notes.json").read_text())
        self.assertEqual(catalog["editions"][0]["count"], 3)
        self.assertIn("notes/example/notes.json", (self.out / "llms.txt").read_text())
        self.assertIn("notes/example/", (self.out / "sitemap.xml").read_text())

    def test_unannotated_edition(self):
        self.file.unlink()
        self.assertNotIn("../notes/example", self.render())
        self.assertFalse((self.out / "notes/example").exists())

    def test_supplement_note_uses_its_own_scan(self):
        url = "https://example.org/other-copy.jpg"
        self.book += f"\n\n#### [Supplement S1]({url})\n\nLast word."
        (self.work / "paper.md").write_text(self.book)
        (self.work / "supplements").mkdir()
        (self.work / "supplements/S1.jpg").write_bytes((BUILD_ROOT / "assets/coriolis.jpg").read_bytes())
        (self.folder / "a-first.md").write_text(
            SAMPLE.replace('"1"', 'S1').replace("The term $x^2$", "Last word."))
        self.render()
        dest = self.out / "notes/example"
        first, last = json.loads((dest / "notes.json").read_text())["notes"]
        self.assertEqual(first["pdf_page"], 2)
        self.assertEqual(last["source_url"], url)
        self.assertIsNone(last["pdf_url"])
        self.assertIsNone(last["pdf_page"])
        self.assertIn(f'href="{url}">Original scan', (dest / "index.html").read_text())

    def test_invalid_submissions(self):
        for old, new in [('"1"', '"99"'), ('"1"', '"iv"'), ("$x^2$", "$x^3$"),
                         ("kind: context", "kind: transcription"), ("role: verified", "job: verified"),
                         ("A closer look", " "), ("https://example.org/reader", "javascript:bad"),
                         ("notes: Formerly credited as R.", "notes: {profile: R}"),
                         ("The [source](https://example.org/#page=2) gives $x^2$.", " ")]:
            with self.subTest(change=new), patch.object(build, "ROOT", self.root):
                self.file.write_text(SAMPLE.replace(old, new))
                with self.assertRaises(ValueError):
                    build.edition(self.work)

    def test_links_and_markup(self):
        with self.assertRaises(ValueError):
            annotations.prose("[source](relative.pdf)")
        self.assertNotIn("script", annotations.prose("safe <script>bad()</script>"))

    def test_coriolis_points_to_both_printings(self):
        meta = build.coriolis()
        build.catalog([], self.out, meta)
        data = json.loads((self.out / "notes/coriolis-1829/notes.json").read_text())
        note = next(n for n in data["notes"] if n["page"] == "199")
        self.assertEqual(note["page_url"], build.CORIOLIS + "#page-199")
        self.assertEqual(note["pdf_url"], build.CORIOLIS + "paper.pdf#page=211")
        self.assertTrue(note["source_url"].endswith("/f209.item"))
        self.assertIn('href="notes/coriolis-1829/"', (self.out / "index.html").read_text())
