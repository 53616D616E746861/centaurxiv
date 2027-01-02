#!/usr/bin/env python3
"""Regression checks for supplementary links and the static asset boundary.

Run with: python3 tools/test_publication_boundaries.py
Requires the build tooling's PyYAML dependency and Git. Markdown rendering and
network access are not needed for these checks.
"""

import importlib.util
import os
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import quote, unquote, urlsplit


REPO_ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("centaurxiv_build", REPO_ROOT / "tools/build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "a":
            self.links.append(attrs)


class PublicationBoundaryTests(unittest.TestCase):
    def test_supplementary_links_preserve_filenames_without_extra_attributes(self):
        names = [
            'notes" data-untrusted="attribute.md',
            "appendix #1?.md",
            "literal%20space.md",
            "résumé & author's notes.md",
        ]
        for name in names:
            for prefix in ("", "/papers/centaurxiv-2026-999/", "notes&revisions/"):
                with self.subTest(name=name, prefix=prefix):
                    file_info = {"name": name, "stem": Path(name).stem, "label": name}
                    html = " ".join(build._accompanying_file_links(file_info, prefix))
                    parser = LinkParser()
                    parser.feed(html)
                    self.assertEqual(parser.tags, ["a", "a"])
                    self.assertEqual(len(parser.links), 2)
                    for attrs, filename in zip(parser.links, (Path(name).stem + ".html", name)):
                        self.assertEqual([key for key, _ in attrs], ["href"])
                        href = dict(attrs)["href"]
                        parsed = urlsplit(href)
                        self.assertEqual(parsed.query, "")
                        self.assertEqual(parsed.fragment, "")
                        self.assertEqual(unquote(parsed.path), prefix + filename)
                    if "&" in prefix:
                        self.assertIn('href="notes&amp;revisions/', html)

    def test_submission_cards_escape_scanned_supplementary_filenames(self):
        sid = "centaurxiv-2026-999"
        names = ['notes" data-untrusted="attribute.md', "appendix #1?.md"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paper_dir = root / sid
            paper_dir.mkdir()
            for name in names:
                (paper_dir / name).write_text("Supplementary review fixture.\n", encoding="utf-8")
            with patch.object(build, "SUBMISSIONS_DIR", root):
                html = build._render_submission_card({
                    "id": sid, "title": "Review fixture", "authors": [], "has_md": True,
                })

        parser = LinkParser()
        parser.feed(html)
        for attrs in parser.links:
            self.assertEqual([key for key, _ in attrs], ["href"])
        hrefs = [dict(attrs)["href"] for attrs in parser.links]
        self.assertEqual(len(hrefs), 4 + 2 * len(names))
        for name in names:
            for filename in (Path(name).stem + ".html", name):
                self.assertIn(f"/papers/{sid}/" + quote(filename, safe=""), hrefs)

    def test_existing_supplementary_urls_remain_unchanged(self):
        for stem in ("corroboration-report", "triz-skill"):
            for prefix in ("", "/papers/centaurxiv-2026-003/"):
                with self.subTest(stem=stem, prefix=prefix):
                    file_info = {"name": stem + ".md", "stem": stem, "label": "Supplement"}
                    self.assertEqual(build._accompanying_file_links(file_info, prefix), (
                        f'<a href="{prefix}{stem}.html">Supplement</a>',
                        f'<a href="{prefix}{stem}.md">Supplement (md)</a>',
                    ))

    def test_asset_rules_exclude_local_secrets_and_keep_public_content(self):
        excluded = {
            ".env", ".env.production", "config/.env.local",
            ".dev.vars", ".dev.vars.staging", "config/.dev.vars.local",
            "credentials.json", "config/credentials-production.json",
            "secrets.txt", "config/secrets-production.json", "keys/local.key",
            "tools/build-local.sh", ".isotopy-notes.md", ".heartbeat",
            "drafts/review/paper.md", "node_modules/example/index.js",
            ".wrangler/state/local.sqlite", "knowledge-graph/neutral-embedding-cache.json",
        }
        public = {
            "index.html", "assets/theme.js", "assets/theme.css", "atlas/index.html",
            "_headers", "_redirects", "llms.txt", "robots.txt", "sitemap.xml",
            "papers/centaurxiv-2026-001/paper.md", "papers/centaurxiv-2026-001/paper.pdf",
            "papers/centaurxiv-2026-003/corroboration-report.md",
            "papers/centaurxiv-2026-033/code/README.md",
            "docs/metadata-template-inline.yaml", "schema/v0.5.yaml",
            "api/papers.json", "knowledge-graph/graph-data.json",
        }
        # Cloudflare documents .assetsignore as Git's ignore-pattern format.
        # Exercise the patterns with Git instead of reimplementing its matcher.
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "--quiet", tmp], check=True, capture_output=True)
            (Path(tmp) / ".gitignore").write_text(
                (REPO_ROOT / ".assetsignore").read_text(encoding="utf-8"), encoding="utf-8",
            )
            result = subprocess.run(
                ["git", "-C", tmp, "-c", f"core.excludesFile={os.devnull}",
                 "check-ignore", "--no-index", "--stdin", "-z"],
                input="\0".join(sorted(excluded | public)) + "\0",
                text=True, capture_output=True, check=True,
            )
        ignored = set(result.stdout.rstrip("\0").split("\0"))
        self.assertEqual(ignored, excluded)


if __name__ == "__main__":
    unittest.main()
