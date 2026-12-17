"""Shared disk and time conventions. All time spans are [start, end) in seconds."""

import hashlib
import json
import math
import os
import re
import tempfile
import unicodedata
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_id(value):
    require(
        isinstance(value, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,95}", value),
        "Use a lowercase ID with letters, digits, underscores or hyphens (1–96 characters).",
    )
    require(not re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", value), "Reserved filename.")
    return value


def nonempty(value, label):
    require(isinstance(value, str) and value.strip(), f"Expected nonempty text for {label}.")
    return value


def labels(values, name="tags"):
    require(isinstance(values, list), f"{name} must be a list.")
    return list(dict.fromkeys(nonempty(v, name).strip() for v in values))


def normalized(text):
    return unicodedata.normalize("NFKC", text).casefold()


def hash_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def write_file(path, contents, *, replace=False):
    """Publish a complete file. Immutable IDs accept identical retries only."""
    path.parent.mkdir(exist_ok=True, parents=True)
    data = contents.encode("utf-8") if isinstance(contents, str) else contents
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        if replace:
            os.replace(tmp, path)
        else:
            try:
                os.link(tmp, path)
            except FileExistsError:
                require(
                    path.read_bytes() == data,
                    f"{path.name} already exists with different content. Use a new ID or revision.",
                )
    finally:
        tmp.unlink(missing_ok=True)


def save(path, obj):
    write_file(path, encode(obj))


def seconds(value):
    if isinstance(value, str):
        fields = value.replace(",", ".").split(":")
        require(
            1 <= len(fields) <= 3
            and all(f.isdigit() for f in fields[:-1])
            and re.fullmatch(r"\d+(?:\.\d+)?", fields[-1]),
            f"Invalid time {value!r}.",
        )
        require(all(float(v) < 60 for v in fields[1:]), f"Invalid time {value!r}.")
        value = sum(float(v) * 60**i for i, v in enumerate(reversed(fields)))
    require(
        type(value) in (int, float) and math.isfinite(value) and value >= 0,
        "Time must be finite, nonnegative seconds or [HH:]MM:SS.sss.",
    )
    return float(value)


def span(start, end, duration):
    a, b = seconds(start), seconds(end)
    require(
        0 <= a < b <= seconds(duration),
        f"Range {a:g}–{b:g} falls outside 0–{duration:g} seconds or is empty.",
    )
    return a, b


def coverage(windows, duration):
    merged = []
    for a, b in sorted(span(a, b, duration) for a, b in windows):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a, b])
    gaps, cursor = [], 0
    for a, b in merged:
        if cursor < a:
            gaps.append([cursor, a])
        cursor = b
    if cursor < duration:
        gaps.append([cursor, duration])
    return {"ranges": merged, "seconds": round(sum(b - a for a, b in merged), 6), "gaps": gaps}


def stamp(value):
    milliseconds = round(value * 1000)
    minutes, ms = divmod(milliseconds, 60000)
    hours, minute = divmod(minutes, 60)
    prefix = f"{hours:02}:" if hours else ""
    return f"{prefix}{minute:02}:{ms // 1000:02}" + (f".{ms % 1000:03}" if ms % 1000 else "")
