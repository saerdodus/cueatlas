"""Read UTF-8 SRT and WebVTT cues without conflating words with visual evidence."""

import html
import re

from .common import nonempty, require, seconds, span

TIMECODE = re.compile(
    r"^((?:\d+:)?\d{2}:\d{2}[.,]\d{1,3})\s+-->\s+"
    r"((?:\d+:)?\d{2}:\d{2}[.,]\d{1,3})(?:\s+.*)?$"
)
MARKUP = re.compile(r"</?(?:b|i|u|ruby|rt|c|lang|v|font)(?:[ .][^>]*)?>|<[\d:.]+>", re.I)


def parse(text):
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    rows = []
    for number, block in enumerate(re.split(r"\n[ \t]*\n+", text), 1):
        lines = [line.strip() for line in block.splitlines()]
        if not lines or lines[0].split(" ", 1)[0] in {"NOTE", "STYLE", "REGION"}:
            continue
        if number == 1 and lines[0].startswith("WEBVTT"):
            if not any("-->" in line for line in lines):
                continue
            lines = lines[1:]
        i = 0 if "-->" in lines[0] else 1
        match = TIMECODE.fullmatch(lines[i]) if i < len(lines) else None
        require(match, f"Invalid subtitle block {number}. Expected an SRT or WebVTT time range.")
        start, end = map(seconds, match.groups())
        require(start < end, f"Empty or reversed subtitle block {number}.")
        raw = "\n".join(lines[i + 1 :])
        speaker = re.match(r"<v(?:\.[^ >]+)* ([^>]+)>", raw)
        cue = html.unescape(MARKUP.sub("", raw)).strip()
        nonempty(cue, f"subtitle block {number}")
        row = {"start": start, "end": end, "text": cue}
        if speaker:
            row["speaker"] = html.unescape(speaker[1])
        rows.append(row)
    require(rows, "No timed cues found. Supply UTF-8 WebVTT or SRT.")
    return sorted(rows, key=lambda r: (r["start"], r["end"]))


def load(path, duration=None):
    rows = parse(path.read_text(encoding="utf-8-sig"))
    if duration is not None:
        for row in rows:
            span(row["start"], row["end"], duration)
    return rows
