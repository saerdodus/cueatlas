"""Check the paths and reproducible examples people see in the public guides."""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "cueatlas"
sys.path.insert(0, str(SKILL / "scripts"))

from cueatlas import demo, render  # noqa: E402


class PublicGuides(unittest.TestCase):
    def test_guides_are_connected_and_notice_is_visible(self):
        guides = {ROOT / "README.md", *(ROOT / "docs/i18n").glob("README.*.md")}
        self.assertEqual(len(guides), 10)
        for path in guides:
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                head = text.split("\n## ", 1)[0]
                for bit in ["GPT 6.3", "[!IMPORTANT]", "cover.webp", "CueAtlas-demo.html"]:
                    self.assertIn(bit, head)
                for bit in ["$cueatlas", "python cue.py demo", "tools brief", "cueatlas-skill.zip"]:
                    self.assertIn(bit, text)
                links = re.findall(r'href="([^"]+\.md)"', head.split("</p>", 1)[0])
                self.assertEqual({(path.parent / x).resolve() for x in links}, guides - {path})

    def test_docs_links(self):
        files = [*ROOT.glob("*.md"), *(ROOT / "examples").glob("*.md")]
        files += [*(ROOT / "docs").rglob("*.md"), *SKILL.rglob("*.md")]
        for path in files:
            page = path.read_text(encoding="utf-8")
            for link in re.findall(r'(?:href="|src="|\]\()([^"\s)]+)', page):
                if "://" in link or link.startswith("#"):
                    continue
                target = (path.parent / link.split("#", 1)[0]).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.exists(), (path, link))

    def test_demo_matches_the_published_notes(self):
        with tempfile.TemporaryDirectory() as folder:
            lib = demo.populate(Path(folder))
            render.export(lib, demo=True)
            for name in ("notes.md", "notes.json"):
                actual = (lib.root / name).read_text(encoding="utf-8")
                expected = (ROOT / "examples" / name).read_text(encoding="utf-8")
                self.assertEqual(actual, expected)
            self.assertEqual(len(json.loads(expected)["notes"]), 6)
        self.assertEqual((ROOT / "LICENSE").read_bytes(), (SKILL / "LICENSE").read_bytes())
