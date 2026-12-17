"""Inspect local prerequisites and preserve capability requests across handoffs."""

import importlib.util
import shutil
from datetime import UTC, datetime

from .common import check_id, nonempty, read, require, save
from .media import program

# Package discovery never imports optional modules, launches a program or installs software.
CAPABILITIES = {
    "probe": ("FFprobe or FFmpeg", (), "Use a known duration from a trusted player."),
    "capture": ("FFmpeg", (), "Inspect the original in an authorized video-capable host."),
    "asr": (
        "FFmpeg, faster-whisper and local weights",
        ("faster_whisper",),
        "Use supplied subtitles or listen to selected passages.",
    ),
    "pdf": ("pypdf", ("pypdf",), "Inspect the supplied page with a trusted document viewer."),
    "render": (
        "pypdfium2 and Pillow",
        ("pypdfium2", "PIL"),
        "Open the original PDF and check the target page visually.",
    ),
    "ocr": (
        "RapidOCR, ONNX Runtime CPU and Pillow",
        ("rapidocr", "onnxruntime", "PIL"),
        "Inspect a full-resolution frame and flag uncertain values.",
    ),
    "archive": (
        "7-Zip",
        (),
        "Use an already extracted copy or list ZIPs with the standard library.",
    ),
    "native-video": (
        "Native video in the host model",
        (),
        "Limit findings to the modalities actually inspected.",
    ),
}
STATES = ("approved", "deferred", "declined", "ready", "blocked", "withdrawn")


def executable(name):
    path = program(name)
    return bool(path and shutil.which(path))


def doctor(needs=(), model=None):
    results = {}
    for name in needs or CAPABILITIES:
        require(name in CAPABILITIES, f"Unknown capability {name}.")
        tools, modules, fallback = CAPABILITIES[name]
        missing = [m for m in modules if importlib.util.find_spec(m) is None]
        if name in ("capture", "asr") and not executable("ffmpeg"):
            missing.append("ffmpeg")
        if name == "probe" and not (executable("ffprobe") or executable("ffmpeg")):
            missing.append("ffprobe or ffmpeg")
        if name == "archive" and not (executable("7z") or shutil.which("7zz")):
            missing.append("7z or 7zz")
        if name == "asr" and not (model and (model / "model.bin").is_file()):
            missing.append("local model directory (--model)")
        state = "host-check" if name == "native-video" else "missing" if missing else "detected"
        results[name] = {"state": state, "tools": tools, "missing": missing, "fallback": fallback}
    return {
        "capabilities": results,
        "limits": "Discovery only. Test the needed operation on an authorized sample before relying on it.",
    }


def latest(lib, rid):
    directory = lib.root / "requests" / check_id(rid)
    files = sorted(directory.glob("*.json"))
    if not files:
        return None
    record = read(files[-1])
    require(
        record["id"] == rid
        and record["rev"] == len(files)
        and files[-1].name == f"{len(files):08d}.json",
        f"Broken request history for {rid}.",
    )
    return record


def requests(lib, *, pending=False, source=None):
    output = []
    for folder in sorted((lib.root / "requests").glob("*")):
        if not folder.is_dir():
            continue
        row = latest(lib, folder.name)
        if not row or (pending and row["state"] in ("ready", "declined", "withdrawn")):
            continue
        if source and row.get("source") not in (None, source):
            continue
        output.append(row)
    return output


def _append(lib, record):
    from .library import write_ignore

    lib.root.mkdir(parents=True, exist_ok=True)
    if not any(lib.root.iterdir()):
        write_ignore(lib.root / ".gitignore")
    path = lib.root / "requests" / record["id"] / f"{record['rev']:08d}.json"
    record["at"] = datetime.now(UTC).isoformat()
    save(path, record)
    return record


def brief(lib, rid, *, lang="en"):
    """Prepare a request for the host to present. Never send it or reopen a decision."""
    row = latest(lib, rid)
    require(row, "Unknown request. Run tools list.")
    result = {"id": rid, "rev": row["rev"], "state": row["state"], "sent": False}
    if row["state"] != "requested":
        return {**result, "message": None, "note": row.get("note")}
    where = " · ".join(str(row[k]) for k in ("source", "locator") if row.get(k))
    context = f"[{where}] " if where else ""
    detail = {k: str(row[k]).rstrip(" .。") for k in ("goal", "gap", "impact", "check", "fallback")}
    if lang == "zh":
        message = (
            f"{context}我需要{detail['goal']}，但{detail['gap']}。"
            f"可以在「{row['scope']}」范围内使用 {row['tool']} 吗？"
            f"{detail['impact']}。我会{detail['check']}。"
            f"如果不方便，我会{detail['fallback']}。"
        )
    else:
        message = (
            f"{context}{detail['gap']}. "
            f"May I use {row['tool']} within this scope ({row['scope']})? "
            f"\nGoal — {detail['goal']}.\nImpact — {detail['impact']}. "
            f"\nVerification — {detail['check']}.\nAlternative — {detail['fallback']}."
        )
    return {**result, "message": message}


def request(
    lib,
    rid,
    *,
    tool,
    goal,
    gap,
    impact,
    fallback,
    check,
    source=None,
    scope="project",
    actor="reviewer",
    locator=None,
):
    """An open request is a proposal. It grants no permission to install or transmit."""
    check_id(rid)
    check_id(actor)
    if source:
        lib.source(source)
    details = {
        "id": rid,
        "tool": tool,
        "goal": goal,
        "gap": gap,
        "impact": impact,
        "fallback": fallback,
        "check": check,
        "source": source,
        "scope": scope,
        "locator": locator,
    }
    for name, value in details.items():
        if name not in ("source", "locator"):
            nonempty(value, name)
    old = latest(lib, rid)
    if old:
        require(
            all(old.get(k) == v for k, v in details.items()),
            "Request ID in use. Inspect the existing request or use a distinct ID.",
        )
        return old
    return _append(lib, {**details, "rev": 1, "actor": actor, "state": "requested"})


def update(lib, rid, *, rev, state, note, actor="reviewer"):
    record = latest(lib, rid)
    require(record and record["rev"] == rev, "Missing request or stale revision. Run tools list.")
    require(state in STATES, "Unknown request state.")
    require(record["state"] != state, "Already in this state.")
    record.update(
        state=state,
        rev=rev + 1,
        actor=check_id(actor),
        note=nonempty(note, "observed result or user's decision"),
    )
    return _append(lib, record)
