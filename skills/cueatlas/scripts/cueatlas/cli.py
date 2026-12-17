"""Command line for the self-contained CueAtlas skill."""

import argparse
import json
import os
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path

from . import __version__, demo, media, render, review, scan, search, tooling
from .common import check_id, encode, read, require, seconds, write_file
from .library import BASES, KINDS, Library


def parser():
    app = argparse.ArgumentParser(
        prog="cueatlas", description="Build a local video knowledge base."
    )
    app.add_argument(
        "--root", type=Path, help="Library directory (default .cueatlas, or CUEATLAS_HOME)"
    )
    app.add_argument("--version", action="version", version=__version__)
    sub = app.add_subparsers(dest="command", required=True)
    sample = sub.add_parser("demo", help="Build a separate offline demo in ./cueatlas-demo")
    sample.add_argument("--lang", choices=("en", "zh"), default="en")
    sub.add_parser("sources", help="List registered sources and their versions")
    sub.add_parser("rebuild", help="Rebuild the disposable SQLite index")
    sub.add_parser("audit", help="Verify source hashes, citations and review histories")
    sub.add_parser("status", help="List all review tasks and current revisions")
    p = sub.add_parser(
        "doctor", help="Detect optional local tools without installing or executing them"
    )
    p.add_argument("needs", nargs="*", metavar="CAPABILITY", help=", ".join(tooling.CAPABILITIES))
    p.add_argument("--model", type=Path, help="Local Whisper directory for the ASR check")
    p = sub.add_parser(
        "tools", help="Record a missing capability, a decision or a verified solution"
    )
    commands = p.add_subparsers(dest="operation", required=True)
    listing = commands.add_parser("list", help="Read the latest request states")
    listing.add_argument("--pending", action="store_true")
    listing.add_argument("--source")
    brief = commands.add_parser(
        "brief", help="Draft a pending request for the user, without sending"
    )
    brief.add_argument("rid")
    brief.add_argument("--lang", choices=("en", "zh"), default="en")
    proposal = commands.add_parser("request", help="Record a proposal without installing anything")
    proposal.add_argument("rid")
    for key in ("tool", "goal", "gap", "impact", "fallback", "check"):
        proposal.add_argument("--" + key, required=True)
    proposal.add_argument("--source")
    proposal.add_argument("--locator")
    proposal.add_argument("--scope", default="project")
    proposal.add_argument("--actor", default="reviewer")
    change = commands.add_parser("update", help="Record a decision or observed check result")
    change.add_argument("rid")
    change.add_argument("--rev", required=True, type=int)
    change.add_argument("--state", choices=tooling.STATES, required=True)
    change.add_argument("--note", required=True)
    change.add_argument("--actor", default="reviewer")
    p = sub.add_parser("ocr", help="Read a single video frame or PDF page using optional RapidOCR")
    p.add_argument("id")
    target = p.add_mutually_exclusive_group(required=True)
    target.add_argument("--at", type=seconds)
    target.add_argument("--page", type=int)
    p = sub.add_parser("scan", help="Inventory a directory, optionally registering its sources")
    p.add_argument("folder", type=Path)
    p.add_argument("--ingest", action="store_true", help="Register the listed files in the library")
    p.add_argument("--by")
    p.add_argument("--series")
    p = sub.add_parser("ingest", help="Register local media, captions or a supporting document")
    p.add_argument("path", type=Path)
    p.add_argument("--id", dest="sid")
    p.add_argument("--captions", dest="sidecar", type=Path, help="UTF-8 SRT or WebVTT subtitles")
    p.add_argument("--duration", type=seconds, help="Known duration if FFmpeg is unavailable")
    p.add_argument("--tag", dest="tags", action="append", default=[])
    for field in ("title", "by", "series", "version", "recorded"):
        p.add_argument("--" + field)
    for command, text in [
        ("get", "Read a note, citations, nearby cues and backlinks"),
        ("verify", "Check source files by SHA-256"),
        ("progress", "Compare cue, ASR, citation and review coverage"),
        ("show", "Read the latest checkpoint and last handoff draft"),
        ("history", "Read every review revision"),
        ("page", "Read an accessible PDF page with pypdf"),
        ("capture", "Save a frame, clip or audio excerpt with FFmpeg"),
        ("transcribe", "Run resumable local ASR with faster-whisper"),
        ("work", "Claim or update one review task"),
        ("note", "Record a lesson backed by one time range"),
    ]:
        p = sub.add_parser(command, help=text)
        p.add_argument("id", help="Note ID" if command == "get" else "Source ID")
        if command == "page":
            p.add_argument("number", type=int)
        elif command == "capture":
            p.add_argument("start", type=seconds)
            p.add_argument("end", nargs="?", type=seconds)
            p.add_argument("--audio", action="store_true")
        elif command == "transcribe":
            p.add_argument(
                "--model", required=True, type=Path, help="Local CTranslate2 model directory"
            )
            p.add_argument("--language", help="Language code, or omit for detection")
            p.add_argument("--start", type=seconds, default=0)
            p.add_argument("--end", type=seconds)
            p.add_argument("--chunk", type=int, default=240)
            p.add_argument("--threads", type=int, default=4)
        elif command == "work":
            p.add_argument("action", choices=review.ACTIONS)
            p.add_argument("--rev", type=int, required=True)
            p.add_argument("--actor", required=True)
            p.add_argument("--note", default="")
            p.add_argument("--next", dest="resume", default="")
            p.add_argument("--seen", nargs=2, action="append", default=[], type=seconds)
            p.add_argument("--page", dest="pages", type=int, action="append", default=[])
            p.add_argument("--draft", type=Path)
        elif command == "note":
            p.add_argument("start", type=seconds)
            p.add_argument("end", type=seconds)
            p.add_argument("--id", dest="nid", required=True, help="New note ID")
            p.add_argument("--basis", choices=BASES, required=True)
            for field in ("text", "title", "scope"):
                p.add_argument("--" + field, required=True)
            p.add_argument("--tag", dest="tags", action="append", default=[])
    p = sub.add_parser("add", help="Validate and append a structured JSON note")
    p.add_argument("path", type=Path)
    p = sub.add_parser("search", help="Find notes or explicitly search raw cues")
    p.add_argument("query", nargs="?", default="")
    p.add_argument("--kind", choices=KINDS)
    p.add_argument("--tag", dest="tags", action="append", default=[])
    for field in ("by", "source", "version", "series"):
        p.add_argument("--" + field)
    p.add_argument(
        "--raw", action="store_true", help="Search captions and ASR instead of curated notes"
    )
    p.add_argument("--limit", type=int, default=50)
    p = sub.add_parser("tags", help="Group topics by note, source or speaker")
    p.add_argument("--scope", choices=["note", "source", "speaker"], default="note")
    p = sub.add_parser("export", help="Write the offline viewer, Markdown and JSON")
    p.add_argument("--portable", action="store_true", help="Omit local file links from the viewer")
    p.add_argument(
        "--lang", choices=("en", "zh"), default="en", help="Initial reader and Markdown labels"
    )
    return app


def run(args):
    opts = vars(args).copy()
    cmd = opts.pop("command")
    root = opts.pop("root")
    if cmd == "demo":
        where = (root or Path("cueatlas-demo")).resolve()
        marker = where / ".cueatlas-example"
        require(
            not where.exists() or marker.is_file() or not any(where.iterdir()),
            "Choose an empty directory for the demo with --root.",
        )
        write_file(marker, "CueAtlas public motion study\n")
        lib = demo.populate(where)
        return {**render.export(lib, demo=True, lang=args.lang), "index": search.rebuild(lib)}
    lib = Library(root or os.getenv("CUEATLAS_HOME") or ".cueatlas")
    if cmd == "doctor":
        return tooling.doctor(**opts)
    if cmd == "tools":
        operation = opts.pop("operation")
        fn = {
            "list": tooling.requests,
            "request": tooling.request,
            "update": tooling.update,
            "brief": tooling.brief,
        }[operation]
        return fn(lib, **opts)
    if cmd == "scan":
        return scan.scan(lib, **opts)
    if cmd == "ingest":
        return lib.ingest(**opts)
    if cmd == "add":
        return lib.add(read(args.path))
    if cmd == "note":
        note = {
            "id": args.nid,
            "kind": "lesson",
            "basis": args.basis,
            "title": args.title,
            "text": args.text,
            "scope": args.scope,
            "tags": args.tags,
            "evidence": [{"source": args.id, "start": args.start, "end": args.end}],
        }
        if args.tags:
            note["primary"] = args.tags[0]
        return lib.add(note)
    if cmd == "search":
        return search.search(lib, **opts)
    if cmd == "get":
        return lib.get(args.id)
    if cmd == "tags":
        return search.topics(lib, args.scope)
    if cmd == "sources":
        return [
            {k: v for k, v in s.items() if k not in {"cues", "sidecar", "members"}}
            for s in lib.sources().values()
        ]
    if cmd == "verify":
        src = lib.source(args.id, full=True)
        return {"id": src["id"], "sha256": src["sha256"], "verified": True}
    if cmd == "export":
        return render.export(lib, **opts)
    if cmd == "rebuild":
        return search.rebuild(lib)
    if cmd == "audit":
        return {**lib.audit(), "index": search.rebuild(lib)}
    if cmd == "progress":
        return lib.progress(args.id)
    if cmd == "status":
        return {**review.status(lib), "pending_tools": tooling.requests(lib, pending=True)}
    if cmd == "history":
        return review.history(lib, args.id)
    if cmd == "show":
        return {
            **review.current(lib, args.id),
            "pending_tools": tooling.requests(lib, pending=True, source=args.id),
        }
    sid = check_id(opts.pop("id"))
    if cmd == "work":
        if args.draft is not None:
            opts["draft"] = args.draft.read_text(encoding="utf-8-sig")
        return review.commit(lib, sid, **opts)
    if cmd == "capture":
        return {"file": str(media.capture(lib, sid, **opts))}
    if cmd == "ocr":
        return media.ocr(lib, sid, **opts)
    if cmd == "transcribe":
        return media.transcribe(lib, sid, **opts)
    if cmd == "page":
        src = lib.source(sid, verify=True)
        require(
            src["kind"] == "pdf" and src["pages"] and 1 <= args.number <= src["pages"],
            "Invalid PDF page, or document is encrypted.",
        )
        return {
            "source": sid,
            "page": args.number,
            "text": media.pdf_reader(src["path"]).pages[args.number - 1].extract_text(),
        }
    raise ValueError("Unknown command.")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        result = run(parser().parse_args(argv))
        print(encode(result), end="")
        if isinstance(result, dict) and result.get("errors"):
            return 1
        return 0
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        sqlite3.Error,
        subprocess.SubprocessError,
        zipfile.BadZipFile,
        json.JSONDecodeError,
    ) as exc:
        print(f"cueatlas: {exc}", file=sys.stderr)
        return 2
