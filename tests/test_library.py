"""Core guarantees exercised against disposable libraries, with no network or model."""

import os
import sqlite3
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "cueatlas" / "scripts"))
from cueatlas import captions, demo, media, render, scan, search  # noqa: E402
from cueatlas.common import check_id, coverage, read, seconds, stamp  # noqa: E402
from cueatlas.library import Library  # noqa: E402

VTT = """WEBVTT

NOTE original example
not a caption

intro
00:00.000 --> 00:02.500 align:start
<v Jo>Check <b>contrast</b> &amp; spacing.

00:03.000 --> 00:07.100
增加对比度
Keep both lines.
"""


class TimeAndCaptions(unittest.TestCase):
    def test_webvtt_metadata_markup_and_multiple_lines(self):
        rows = captions.parse("\ufeff" + VTT.replace("\n", "\r\n"))
        self.assertEqual(
            rows[0], {"start": 0, "end": 2.5, "speaker": "Jo", "text": "Check contrast & spacing."}
        )
        self.assertEqual(rows[1]["text"], "增加对比度\nKeep both lines.")

    def test_srt_and_multi_hour_timestamps(self):
        rows = captions.parse("1\n25:10:02,123 --> 25:10:07,001\nline\n")
        self.assertEqual(stamp(rows[0]["start"]), "25:10:02.123")
        self.assertEqual(seconds("90:00"), 5400)
        self.assertEqual(seconds("01:03:00.100"), 3780.1)

    def test_bad_ranges_are_actionable(self):
        for bad in (
            "",
            "WEBVTT\n",
            "1\ninvalid\nhello",
            "00:04.000 --> 00:03.000\nline",
            "00:61.000 --> 01:05.000\nbad",
            "00:01.000 --> 00:02.000\n",
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                captions.parse(bad)
        for bad in (-1, True, float("nan"), float("inf"), "1:70", "", "bad"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                seconds(bad)

    def test_coverage_keeps_holes(self):
        self.assertEqual(
            coverage([(3, 6), (1, 4), (6, 7), (8, 9)], 10),
            {"seconds": 7, "ranges": [[1, 7], [8, 9]], "gaps": [[0, 1], [7, 8], [9, 10]]},
        )

    def test_platform_safe_identifiers(self):
        for name in (
            "CON",
            "con",
            "com1",
            "nul",
            "aux",
            "../bad",
            "a/b",
            "a\\b",
            "a:b",
            "",
            "a" * 97,
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_id(name)


class LibraryCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.lib = Library(self.path / "kb")
        self.inputs = self.path / "example input"
        self.inputs.mkdir()
        self.captions = self.inputs / "讲义.vtt"
        self.captions.write_text(VTT, encoding="utf-8")
        self.lib.ingest(
            self.captions,
            sid="type",
            by="Jo",
            series="Layout",
            version="2.0",
            recorded="2024-11-08",
            tags=["design"],
        )
        self.note = {
            "id": "edges",
            "kind": "lesson",
            "basis": "caption",
            "title": "对比度与留白",
            "text": "A literal match for C++ and 100%_ok. 直角边。",
            "scope": "Opening slide",
            "tags": ["spacing", "对比度"],
            "primary": "spacing",
            "aliases": ["空白"],
            "evidence": [{"source": "type", "start": 0, "end": 2.5}],
        }
        self.lib.add(self.note)

    def test_immutable_idempotent_notes(self):
        self.lib.add(dict(reversed(list(self.note.items()))))
        with self.assertRaisesRegex(ValueError, "already in use"):
            self.lib.add({**self.note, "title": "Replaced"})
        self.assertEqual(self.lib.get("edges")["note"], self.note)

    def test_separate_raw_cues_and_notes(self):
        self.assertEqual(search.search(self.lib, "contrast"), [])
        hit = search.search(self.lib, "CONTRAST", raw=True)[0]
        self.assertEqual((hit["start"], hit["speaker"], hit["track"]), (0, "Jo", "captions"))
        self.assertEqual(
            self.lib.get("edges")["sources"][0]["raw_cues"],
            [self.lib.source("type")["cues"][0] | {"track": "captions"}],
        )

    def test_literal_unicode_and_filtered_search(self):
        for word in (
            "角",
            "边",
            "直角",
            "对比度",
            "C++",
            "100%_ok",
            "Ｃ＋＋",
            "literal 直角",
            "Jo 2.0",
        ):
            with self.subTest(word=word):
                self.assertEqual(search.search(self.lib, word)[0]["id"], "edges")
        self.assertEqual(search.search(self.lib, "100%_missing"), [])
        self.assertEqual(search.search(self.lib, '" OR 1=1'), [])
        self.assertTrue(
            search.search(
                self.lib, tags=["空白", "SPACING"], by="jo", version="2.0", series="layout"
            )
        )
        self.assertFalse(search.search(self.lib, tags=["design"]))
        self.assertEqual(search.topics(self.lib, "speaker")["Jo"], ["design", "spacing", "对比度"])
        self.assertFalse(search.search(self.lib, version="3.0"))

    def test_missing_or_damaged_index_recovers_offline(self):
        search.rebuild(self.lib)
        self.captions.unlink()
        (self.lib.root / "index.sqlite").write_bytes(b"broken")
        self.assertEqual(search.search(self.lib, "直角")[0]["id"], "edges")
        self.assertFalse(self.lib.get("edges")["sources"][0]["available"])
        with self.assertRaises(OSError):
            self.lib.audit()

    def test_fallback_when_trigram_is_unavailable(self):
        real = sqlite3.connect

        class NoTrigram(sqlite3.Connection):
            def execute(self, sql, *args):
                if "VIRTUAL TABLE" in sql:
                    raise sqlite3.OperationalError("no fts5")
                return super().execute(sql, *args)

        with patch.object(
            search.sqlite3, "connect", side_effect=lambda *a, **k: real(*a, factory=NoTrigram, **k)
        ):
            self.assertFalse(search.rebuild(self.lib)["trigram"])
            self.assertEqual(search.search(self.lib, "literal")[0]["id"], "edges")

    def test_revisions_have_backlinks(self):
        search.rebuild(self.lib)
        other = {
            **self.note,
            "id": "fixed",
            "relation": "corrects",
            "related": ["edges"],
            "text": "Correction",
        }
        self.lib.add(other)
        self.assertEqual(self.lib.get("edges")["backlinks"][0]["relation"], "corrects")
        self.assertEqual(search.search(self.lib, "Correction")[0]["id"], "fixed")
        with self.assertRaises(ValueError):
            self.lib.add({**other, "id": "wrong", "related": ["missing"]})

    def test_caption_cannot_be_visual_or_a_test(self):
        for changes in (
            {"basis": "visual"},
            {"basis": "audio"},
            {"result": "passed"},
            {"basis": "cross-check"},
            {"basis": "document"},
            {"basis": "audiovisual"},
            {"kind": "failure"},
            {"tags": "oops"},
            {"primary": "absent"},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.lib.add({**self.note, "id": "no", **changes})

    def test_duplicate_file_is_not_a_cross_check(self):
        self.lib.ingest(self.captions, sid="same")
        refs = [*self.note["evidence"], {"source": "same", "start": 0, "end": 1}]
        with self.assertRaisesRegex(ValueError, "distinct"):
            self.lib.add({**self.note, "id": "pair", "basis": "cross-check", "evidence": refs})

    def test_invalid_citations_never_publish(self):
        ref = self.note["evidence"][0]
        for change in (
            {"start": True},
            {"start": 2.5},
            {"end": 99},
            {"end": float("nan")},
            {"start": -1},
            {"cache": {"url": "file:///secret"}},
            {"frames": [0]},
            {"source": "missing"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.lib.add({**self.note, "id": "no", "evidence": [ref | change]})
        self.assertEqual(list(self.lib.notes()), ["edges"])

    def test_metadata_and_full_hash_checks(self):
        old = self.captions.stat()
        self.captions.write_bytes(self.captions.read_bytes().replace(b"contrast", b"CONTraST"))
        os.utime(self.captions, ns=(old.st_atime_ns, old.st_mtime_ns))
        with self.assertRaisesRegex(ValueError, "Hash mismatch"):
            self.lib.source("type", full=True)
        with self.assertRaises(ValueError):
            self.lib.ingest(self.captions, sid="type")
        self.assertEqual(self.lib.source("type")["by"], "Jo")

    def test_caption_boundaries_and_sidecar_changes(self):
        movie = self.inputs / "讲义.mp4"
        movie.write_bytes(b"stand-in for a known-duration input")
        with self.assertRaises(ValueError):
            self.lib.ingest(movie, sid="bad", sidecar=self.captions, duration=3)
        self.lib.ingest(movie, sid="video", sidecar=self.captions, duration=9)
        ref = {"source": "video", "start": 2, "end": 4, "frames": [4]}
        with self.assertRaises(ValueError):
            self.lib.add({**self.note, "id": "v", "basis": "visual", "evidence": [ref]})
        self.captions.write_text(VTT + "new\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.lib.source("video", full=True)

    def test_zip_member_is_never_extracted(self):
        path = self.inputs / "lab.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("../../unsafe.txt", "This member is listed only.")
            z.writestr("lab/data.txt", "trial")
        self.lib.ingest(path, sid="archive")
        self.lib.add(
            {
                **self.note,
                "id": "z",
                "basis": "document",
                "evidence": [{"source": "archive", "member": "lab/data.txt"}],
            }
        )
        self.assertFalse((self.path.parent / "unsafe.txt").exists())
        self.assertFalse((self.lib.root / "lab").exists())
        self.assertEqual(self.lib.audit()["sources"], 2)

    def test_scan_preview_pairs_once_and_skips_unknowns(self):
        (self.inputs / "讲义.mp4").write_bytes(b"placeholder")
        (self.inputs / "unrelated.txt").write_text("text")
        fresh = Library(self.path / "empty")
        preview = scan.scan(fresh, self.inputs)
        self.assertFalse(fresh.root.exists())
        self.assertEqual(preview["items"], [{"file": "讲义.mp4", "captions": "讲义.vtt"}])
        self.assertEqual(preview["skipped"], ["unrelated.txt"])
        with patch.object(
            media, "probe", return_value={"video": True, "audio": False, "duration": 10}
        ):
            added = scan.scan(fresh, self.inputs, ingest=True)
        self.assertEqual(added["errors"], {})
        self.assertEqual(len(next(iter(fresh.sources().values()))["cues"]), 2)

    def test_export_inert_content_and_no_paths(self):
        tricky = "</script><script>alert('test')</script>"
        self.lib.add({**self.note, "id": "safe", "title": tricky})
        render.export(self.lib, portable=True, lang="zh")
        page = (self.lib.root / "index.html").read_text(encoding="utf-8")
        self.assertNotIn(tricky, page)
        self.assertNotIn(str(self.path), page)
        self.assertNotIn("file:///", page)
        self.assertNotIn("<!--CUEATLAS_DATA-->", page)
        self.assertIn("适用范围", (self.lib.root / "notes.md").read_text(encoding="utf8"))
        self.assertEqual(read(self.lib.root / "notes.json")["notes"][1]["title"], tricky)

    def test_export_protects_local_edits(self):
        render.export(self.lib)
        render.export(self.lib)
        path = self.lib.root / "notes.md"
        path.write_text("keep this", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "already exists"):
            render.export(self.lib)
        self.assertEqual(path.read_text(encoding="utf-8"), "keep this")

    def test_demo_is_reproducible_and_embeds_only_public_media(self):
        lib = demo.populate(self.path / "demo")
        render.export(lib, demo=True)
        before = (lib.root / "index.html").read_bytes()
        render.export(demo.populate(lib.root), demo=True)
        self.assertEqual(before, (lib.root / "index.html").read_bytes())
        self.assertIn(b"data:video/mp4;base64,", before)
        self.assertNotIn(b"file:///", before)
        self.assertEqual(lib.audit(), {"sources": 3, "notes": 6, "checkpoints": 0})
        self.assertTrue(demo.measure()["cubic"]["monotone"])
        self.assertGreater(demo.measure()["back"]["peak"], 1)
        self.assertEqual(search.search(lib, kind="failure")[0]["id"], "back-test")
        self.assertEqual(search.search(lib, kind="experiment")[0]["result"], "passed")

    @unittest.skipUnless(media.program("ffmpeg"), "optional FFmpeg")
    def test_real_capture(self):
        lib = demo.populate(self.path / "movie")
        still = media.capture(lib, "motion", 6.125)
        self.assertEqual(still.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        clip = media.capture(lib, "motion", 4, 8)
        self.assertAlmostEqual(media.probe(clip)["duration"], 4, delta=0.08)
        self.assertTrue(lib.get("overshoot")["sources"][0]["cached"])
        self.assertIn("file:///", render.viewer(lib))
        self.assertNotIn("file:///", render.viewer(lib, "portable"))
