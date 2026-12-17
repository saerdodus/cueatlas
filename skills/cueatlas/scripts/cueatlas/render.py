"""Local playback and portable, inspectable exports without third-party scripts."""

import base64
import html
import json
import re
from pathlib import Path

from .common import encode, hash_file, require, stamp, write_file
from .library import validate_note, verify_file


def location(ref):
    if "start" in ref:
        return f"{stamp(ref['start'])}–{stamp(ref['end'])}"
    if "page" in ref:
        return f"p. {ref['page']}"
    return ref.get("locator") or ref.get("member")


def escape_md(text):
    return re.sub(
        r"([\\\x60*_\[\]{}()#+.!|>~-])",
        r"\\\1",
        html.escape(str(text), quote=False).replace("\n", " "),
    )


def markdown(data, lang="en"):
    zh = lang == "zh"
    terms = {
        "Scope": "适用范围",
        "Environment": "环境",
        "Expected": "预期",
        "Limits": "限制",
        "Tags": "标签",
        "Related": "关联",
        "Corrects": "更正",
        "Supports": "支持",
        "Contradicts": "冲突",
        "Retests": "复测",
        "Compares": "对照",
        "Qualifies": "限定条件",
        "lesson": "知识点",
        "experiment": "实验",
        "failure": "失败案例",
        "caption": "仅字幕",
        "visual": "画面",
        "audio": "声音",
        "audiovisual": "声画",
        "document": "文档",
        "inference": "推断",
        "cross-check": "多源对照",
        "passed": "通过",
        "failed": "失败",
        "inconclusive": "未定",
    }

    def tr(key):
        return terms.get(key, key) if zh else key

    counts = (
        f"{len(data['notes'])} 条笔记 · {len(data['sources'])} 个来源"
        if zh
        else f"{len(data['notes'])} notes · {len(data['sources'])} sources"
    )
    parts = ["# CueAtlas", "", counts, ""]
    for note in data["notes"]:
        parts.extend(
            [
                f"## {escape_md(note['title'])}",
                "",
                f"`{note['id']}` · {tr(note['kind'])} · {tr(note.get('basis') or note.get('result'))}",
                "",
                escape_md(note["text"]),
                "",
                f"**{tr('Scope')}**  {escape_md(note['scope'])}",
                "",
            ]
        )
        for key in ("environment", "expected", "limits"):
            if key in note:
                parts.extend([f"**{tr(key.title())}**  {escape_md(note[key])}", ""])
        for i, step in enumerate(note.get("steps", []), 1):
            parts.append(f"{i}. {escape_md(step)}")
        for ref in note["evidence"]:
            src = data["sources"][ref["source"]]
            meta = " · ".join(
                escape_md(s)
                for s in (src["title"], src["by"], src["version"], src["recorded"], location(ref))
                if s
            )
            parts.append(f"- {meta} (`{src['id']}`)")
        if note.get("tags"):
            parts.extend(
                ["", f"**{tr('Tags')}**  " + " · ".join(escape_md(t) for t in note["tags"])]
            )
        if note.get("related"):
            ids = ", ".join(f"`{rid}`" for rid in note["related"])
            parts.extend(["", f"**{tr(note.get('relation', 'Related').title())}**  {ids}"])
        parts.append("")
    return "\n".join(parts)


def snapshot(lib):
    sources, notes = lib.sources(), lib.notes()
    require(sources, "Ingest at least one source before exporting.")
    for note in notes.values():
        validate_note(note, sources, notes)
    ordered = sorted(
        notes.values(),
        key=lambda n: (
            n["kind"] != "lesson",
            n["basis"] == "caption" if "basis" in n else False,
            n["evidence"][0]["source"],
            n["evidence"][0].get("start", 0),
            n["id"],
        ),
    )
    fields = (
        "id",
        "title",
        "by",
        "version",
        "series",
        "recorded",
        "sha256",
        "kind",
        "duration",
        "duration_basis",
        "pages",
        "tags",
    )
    return {
        "schema": 1,
        "sources": {k: {key: s.get(key) for key in fields} for k, s in sources.items()},
        "notes": ordered,
    }


def viewer_data(lib, mode):
    data = snapshot(lib)
    data["mode"] = mode
    for sid, src in data["sources"].items():
        raw = lib.source(sid)
        src["cues"] = list(lib.cues(raw))
        if src["kind"] not in ("video", "audio"):
            continue
        path = Path(raw["path"])
        if mode == "demo":
            sample = Path(__file__).parent / "sample" / "motion.mp4"
            require(
                sid == "motion" and raw["sha256"] == hash_file(sample),
                "Only the bundled public sample can be embedded in the demo.",
            )
            src["url"] = "data:video/mp4;base64," + base64.b64encode(sample.read_bytes()).decode()
        elif mode == "local":
            try:
                verify_file(raw, False)
                src["url"] = path.as_uri()
            except (OSError, ValueError):
                src["unavailable"] = True
    if mode == "local":
        for note in data["notes"]:
            for ref in note["evidence"]:
                for clip in lib.clips(ref):
                    if (
                        clip["path"].endswith((".mp4", ".wav"))
                        and clip["start"] <= ref["start"]
                        and clip["end"] >= ref["end"]
                    ):
                        ref["cache"] = {"url": Path(clip["path"]).as_uri(), "offset": clip["start"]}
                        break
    return data


def viewer(lib, mode="local", lang="en"):
    data = viewer_data(lib, mode)
    data["language"] = lang
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    # A subtitle or a title may literally contain a closing script tag.
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    page = Path(__file__).with_name("viewer.html").read_text(encoding="utf-8")
    css = Path(__file__).with_name("viewer.css").read_text(encoding="utf-8")
    script = Path(__file__).with_name("viewer.js").read_text(encoding="utf-8")
    return (
        page.replace("/*CUEATLAS_STYLE*/", css)
        .replace("/*CUEATLAS_SCRIPT*/", script)
        .replace("<!--CUEATLAS_DATA-->", payload)
    )


def export(lib, portable=False, *, demo=False, lang="en"):
    data = snapshot(lib)
    mode = "demo" if demo else "portable" if portable else "local"
    page = viewer(lib, mode, lang)
    outputs = {"index.html": page, "notes.md": markdown(data, lang), "notes.json": encode(data)}
    marker = lib.root / ".cueatlas-exports.json"
    previous = json.loads(marker.read_text("utf-8")) if marker.exists() else {}
    for name in outputs:
        target = lib.root / name
        if target.exists():
            require(
                previous.get(name) == hash_file(target),
                f"{name} already exists and is not an unchanged export. Move it before exporting.",
            )
    for name, content in outputs.items():
        write_file(lib.root / name, content, replace=True)
    write_file(marker, encode({k: hash_file(lib.root / k) for k in outputs}), replace=True)
    return {
        "mode": mode,
        "notes": len(data["notes"]),
        "files": [str(lib.root / name) for name in outputs],
    }
