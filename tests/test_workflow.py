"""Integration, queue and capability checks using the same entry point as a copied skill."""

import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "cueatlas" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from cueatlas import review, tooling  # noqa: E402
from cueatlas.library import Library  # noqa: E402


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.lib = Library(self.path / "local library")
        self.track = self.path / "track.srt"
        self.track.write_text(
            "1\n00:00:01,000 --> 00:00:11,000\nLight the stage.\n", encoding="utf-8"
        )
        self.lib.ingest(self.track, sid="stage")
        self.request = {
            "tool": "UI reader",
            "source": "stage",
            "goal": "Read a label",
            "gap": "Label unclear",
            "fallback": "Mark unknown",
            "impact": "Local, no uploads",
            "check": "Compare the value on two frames",
        }

    def cli(self, *args, scripts=SCRIPTS, success=True):
        proc = subprocess.run(
            [sys.executable, "-B", str(scripts), "--root", str(self.lib.root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            cwd=self.path,
            timeout=30,
        )
        if success:
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn("Traceback", proc.stderr)
        return proc.stderr

    def test_bare_skill_runs_anywhere(self):
        copied = self.path / "installed skill"
        shutil.copytree(
            SCRIPTS.parent, copied, ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
        )
        run = copied / "scripts"
        self.cli(
            "note",
            "stage",
            "00:01",
            "00:11",
            "--id",
            "mood",
            "--title",
            "Lighting",
            "--text",
            "Light the stage",
            "--scope",
            "Stage setup",
            "--basis",
            "caption",
            "--tag",
            "light",
            scripts=run,
        )
        self.assertEqual(
            self.cli("search", "light", "--tag", "light", scripts=run)[0]["id"], "mood"
        )
        self.assertEqual(self.cli("export", "--lang", "zh", scripts=run)["notes"], 1)
        self.assertTrue((self.lib.root / "index.html").exists())
        self.assertFalse((copied / ".cueatlas").exists())
        self.assertIn("Unknown", self.cli("verify", "ghost", success=False))

    def test_owned_checkpoint_and_takeover(self):
        def step(action, rev, actor="a", **kw):
            return review.commit(self.lib, "stage", action, rev, actor, **kw)

        step("claim", 0)
        step("save", 1, seen=[[0, 2], [1, 4]], note="Intro", resume="Check 4", draft="First draft")
        step("takeover", 2, "b", note="Previous review interrupted.")
        newer = review.current(self.lib, "stage")
        self.assertEqual(newer["last_draft"]["text"], "First draft")
        with self.assertRaisesRegex(ValueError, "Stale"):
            step("save", 2, note="Old", resume="Old")
        with self.assertRaisesRegex(ValueError, "current reviewer"):
            step("save", 3, note="Old", resume="Old")
        step("submit", 3, "b", seen=[[8, 11]], note="Partial", draft="For review")
        with self.assertRaisesRegex(ValueError, "Coordinator"):
            step("accept", 4, "b", note="Done")
        step("return", 4, "coordinator", note="Missing scene", resume="Check 4–8")
        step("claim", 5, "c")
        step("submit", 6, "c", seen=[[4, 8]], note="Complete", draft="Final")
        step("accept", 7, "coordinator", note="Checked")
        progress = self.lib.progress("stage")
        self.assertEqual(progress["reviewed"]["seconds"], 11)
        self.assertEqual(progress["asr_processed"]["seconds"], 0)
        self.assertEqual(progress["caption_cues"]["seconds"], 10)
        self.assertEqual(progress["cited"]["seconds"], 0)
        self.assertEqual(review.status(self.lib)["counts"], {"accepted": 1})

    def test_concurrent_claim_has_one_winner(self):
        def compete(i):
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(SCRIPTS),
                    "--root",
                    str(self.lib.root),
                    "work",
                    "stage",
                    "claim",
                    "--rev",
                    "0",
                    "--actor",
                    f"worker-{i}",
                ],
                capture_output=True,
                timeout=35,
            )
            return proc.returncode

        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            codes = list(pool.map(compete, range(6)))
        self.assertEqual(codes.count(0), 1, codes)
        self.assertEqual(len(review.history(self.lib, "stage")), 1)

    def test_offline_save_and_strict_handoff(self):
        review.commit(self.lib, "stage", "claim", 0, "one")
        self.track.unlink()
        review.commit(
            self.lib, "stage", "pause", 1, "one", note="Offline", resume="Reconnect", draft="Keep"
        )
        self.assertEqual(review.current(self.lib, "stage")["last_draft"]["text"], "Keep")
        with self.assertRaises(OSError):
            review.commit(self.lib, "stage", "claim", 2, "two")

    def test_invalid_ranges_and_handled_failures(self):
        self.cli("work", "stage", "claim", "--rev", "0", "--actor", "ari")
        self.cli(
            "work",
            "stage",
            "save",
            "--rev",
            "1",
            "--actor",
            "ari",
            "--note",
            "a",
            "--next",
            "b",
            "--seen",
            "0",
            "12",
            success=False,
        )
        self.cli(
            "work", "stage", "submit", "--rev", "1", "--actor", "ari", "--note", "a", success=False
        )
        self.assertEqual(self.cli("show", "stage")["rev"], 1)
        self.assertEqual(self.cli("progress", "stage")["reviewed"]["seconds"], 0)

    def test_doctor_is_read_only(self):
        with (
            patch.object(tooling.importlib.util, "find_spec", return_value=None),
            patch.object(tooling, "program", return_value=None),
            patch.object(tooling.shutil, "which", return_value=None),
            patch.object(subprocess, "run", side_effect=AssertionError("No processes")),
        ):
            data = tooling.doctor()["capabilities"]
        self.assertEqual(data["native-video"]["state"], "host-check")
        self.assertEqual(data["ocr"]["state"], "missing")
        self.assertEqual(data["probe"]["state"], "missing")
        with patch.object(tooling.importlib.util, "find_spec", return_value=object()):
            self.assertEqual(tooling.doctor(["ocr"])["capabilities"]["ocr"]["state"], "detected")

    def test_tool_requests_survive_handoff(self):
        req = tooling.request(self.lib, "label", **self.request)
        self.assertEqual(req["state"], "requested")
        self.assertEqual(tooling.request(self.lib, "label", actor="second", **self.request), req)
        with self.assertRaises(ValueError):
            tooling.request(self.lib, "label", **{**self.request, "goal": "Other"})
        self.assertEqual(self.cli("show", "stage")["pending_tools"][0]["id"], "label")
        self.cli(
            "tools", "update", "label", "--rev", "1", "--state", "deferred", "--note", "No install"
        )
        self.cli(
            "tools",
            "update",
            "label",
            "--rev",
            "1",
            "--state",
            "approved",
            "--note",
            "Stale",
            success=False,
        )
        self.assertEqual(self.cli("tools", "list", "--pending")[0]["state"], "deferred")
        self.cli(
            "tools",
            "update",
            "label",
            "--rev",
            "2",
            "--state",
            "declined",
            "--note",
            "User declined",
        )
        self.assertEqual(self.cli("status")["pending_tools"], [])
        self.assertEqual(self.cli("tools", "list")[0]["rev"], 3)
        self.assertEqual(self.lib.notes(), {})

    def test_requested_tool_never_executes(self):
        path = self.path / "never-created"
        with (
            patch.object(os, "system", side_effect=AssertionError("No commands")),
            patch.object(subprocess, "run", side_effect=AssertionError("No processes")),
        ):
            tooling.request(self.lib, "custom", **{**self.request, "tool": "touch " + str(path)})
        self.assertFalse(path.exists())

    def test_brief_is_local_and_respects_decisions(self):
        tooling.request(self.lib, "label", locator="00:01", **self.request)
        english = self.cli("tools", "brief", "label")
        self.assertFalse(english["sent"])
        for value in [*self.request.values(), "00:01", "project"]:
            self.assertIn(value, english["message"])
        self.assertIn("可以", self.cli("tools", "brief", "label", "--lang", "zh")["message"])
        self.assertEqual(tooling.latest(self.lib, "label")["rev"], 1)
        tooling.update(self.lib, "label", rev=1, state="declined", note="Keep the gap")
        self.assertIsNone(self.cli("tools", "brief", "label")["message"])
        self.cli("tools", "brief", "unknown", success=False)

    def test_project_request_before_first_source(self):
        empty = Library(self.path / "clean")
        tooling.request(empty, "package", **{**self.request, "source": None})
        self.assertTrue((empty.root / ".gitignore").exists())
        self.assertEqual(tooling.requests(empty, source="stage")[0]["id"], "package")

    def test_pagination_rejects_zero(self):
        self.assertIn("positive", self.cli("search", "--limit", "0", success=False))
