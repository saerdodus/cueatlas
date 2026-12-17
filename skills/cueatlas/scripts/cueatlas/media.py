"""Optional local media helpers. External programs are invoked without a shell."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from .common import hash_file, read, require, save, seconds, span

VIDEO = {".mp4", ".m4v", ".mov", ".mkv", ".avi", ".webm", ".mpeg", ".mpg", ".ts"}
AUDIO = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".opus", ".aac", ".aiff"}
CAPTIONS = {".srt", ".vtt"}


def program(name):
    return os.getenv(f"CUEATLAS_{name.upper()}") or shutil.which(name)


def run(args, *, timeout=None):
    proc = subprocess.run(args, capture_output=True, stdin=subprocess.DEVNULL, timeout=timeout)
    if proc.returncode:
        detail = proc.stderr.decode("utf-8", "replace").strip()[-700:]
        raise ValueError(f"{Path(args[0]).name} failed ({proc.returncode}). {detail}")
    return proc.stdout


def probe(path):
    probe_bin = program("ffprobe")
    if probe_bin:
        info = json.loads(
            run(
                [
                    probe_bin,
                    "-v",
                    "error",
                    "-protocol_whitelist",
                    "file,pipe",
                    "-show_entries",
                    "format=duration:stream=codec_type,duration",
                    "-of",
                    "json",
                    str(path),
                ],
                timeout=90,
            )
        )
        streams = info.get("streams", [])
        types = {s.get("codec_type") for s in streams}
        duration = info.get("format", {}).get("duration")
        if duration in (None, "N/A"):
            duration = max(
                (float(s["duration"]) for s in streams if s.get("duration") not in (None, "N/A")),
                default=0,
            )
        require(types & {"video", "audio"} and float(duration) > 0, "No timed media stream.")
        return {
            "duration": seconds(float(duration)),
            "audio": "audio" in types,
            "video": "video" in types,
            "duration_basis": "ffprobe",
        }
    ff = program("ffmpeg")
    require(ff, "Install FFmpeg or pass --duration in seconds from a trusted player.")
    info = subprocess.run(
        [ff, "-nostdin", "-hide_banner", "-protocol_whitelist", "file,pipe", "-i", str(path)],
        capture_output=True,
        timeout=90,
    )
    log = info.stderr.decode("utf-8", "replace")
    match = re.search(r"Duration: (\d+:\d+:\d+(?:\.\d+)?)", log)
    require(match and ("Video:" in log or "Audio:" in log), "No readable media duration.")
    return {
        "duration": seconds(match[1]),
        "audio": "Audio:" in log,
        "video": "Video:" in log,
        "duration_basis": "ffmpeg",
    }


def pdf_reader(path):
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ValueError("Install the optional pypdf package to read PDF pages.") from None
    return PdfReader(str(path))


def ocr(lib, sid, *, at=None, page=None):
    """Return unreviewed local OCR hints for one frame or PDF page."""
    try:
        from PIL import Image
        from rapidocr import RapidOCR
    except ImportError:
        raise ValueError("Install the visual extra or run doctor ocr for prerequisites.") from None
    src = lib.source(sid, verify=True)
    if at is not None:
        require(src["kind"] == "video" and page is None, "--at requires video.")
        frame = capture(lib, sid, at)
        with Image.open(frame) as image:
            original = image.convert("RGB")
        locator = {"time": at}
    else:
        require(
            src["kind"] == "pdf" and src["pages"] and page and 1 <= page <= src["pages"],
            "Choose an accessible PDF page, starting at 1.",
        )
        try:
            import pypdfium2 as pdfium
        except ImportError:
            raise ValueError("Install pypdfium2 to render PDF pages.") from None
        with pdfium.PdfDocument(src["path"]) as document:
            sheet = document[page - 1]
            scale = min(2.5, 2400 / max(sheet.get_width(), sheet.get_height()))
            bitmap = sheet.render(scale=scale)
            original = bitmap.to_pil().convert("RGB")
            bitmap.close()
            sheet.close()
        locator = {"page": page}
    engine = RapidOCR(
        params={
            "EngineConfig.onnxruntime.intra_op_num_threads": 2,
            "EngineConfig.onnxruntime.inter_op_num_threads": 1,
        }
    )
    result = engine(original)
    rows = []
    for i, text in enumerate(result.txts or []):
        rows.append(
            {
                "text": text,
                "score": round(float(result.scores[i]), 5),
                "box": result.boxes[i].tolist(),
            }
        )
    return {
        "source": sid,
        **locator,
        "size": list(original.size),
        "status": "unreviewed",
        "lines": rows,
    }


def inspect(path, duration=None):
    suffix = path.suffix.lower()
    if suffix in VIDEO | AUDIO:
        if duration is None:
            media = probe(path)
        else:
            media = {
                "duration": seconds(duration),
                "duration_basis": "declared",
                "audio": True if suffix in AUDIO else None,
                "video": suffix in VIDEO,
            }
        require(media["duration"] > 0, "Media duration must be positive.")
        require(suffix not in VIDEO or media["video"], "The source has no video stream.")
        return {"kind": "video" if suffix in VIDEO else "audio", **media}
    require(duration is None, "--duration applies only to audio and video.")
    if suffix == ".pdf":
        pdf = pdf_reader(path)
        return {"kind": "pdf", "pages": None if pdf.is_encrypted else len(pdf.pages)}
    if suffix == ".zip":
        with zipfile.ZipFile(path) as archive:
            return {
                "kind": "archive",
                "members": [m.filename for m in archive.infolist() if not m.is_dir()],
            }
    if suffix in {".rar", ".7z"}:
        seven = program("7z") or shutil.which("7zz")
        require(seven, "Install 7-Zip for read-only RAR and 7z listings.")
        data = run([seven, "l", "-slt", "-ba", "-sccUTF-8", "-p", "--", str(path)], timeout=90)
        return {
            "kind": "archive",
            "members": re.findall(r"(?m)^Path = (.+?)\r?$", data.decode("utf-8", "replace")),
        }
    return {"kind": "document"}


def convert(path, dest, start, end, audio):
    ff = program("ffmpeg")
    require(ff, "Install FFmpeg or set CUEATLAS_FFMPEG to its executable.")
    args = [
        ff,
        "-v",
        "error",
        "-nostdin",
        "-protocol_whitelist",
        "file,pipe",
        "-ss",
        f"{start:.9f}",
        "-i",
        str(path),
        "-map_metadata",
        "-1",
    ]
    if end is None:
        args.extend(["-map", "0:v:0", "-frames:v", "1"])
    else:
        args.extend(["-t", f"{end - start:.9f}"])
        if audio:
            args.extend(["-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le"])
        else:
            args.extend(
                [
                    "-map",
                    "0:v:0",
                    "-map",
                    "0:a:0?",
                    "-vf",
                    "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                    "-c:v",
                    "libx264",
                    "-crf",
                    "18",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-movflags",
                    "+faststart",
                ]
            )
    run([*args, str(dest)])
    require(dest.is_file() and dest.stat().st_size > 0, "FFmpeg produced no media.")


def capture(lib, sid, start, end=None, audio=False):
    src = lib.source(sid, verify=True)
    require(src["kind"] in {"video", "audio"}, "Capture requires original media.")
    require(audio or src["kind"] == "video", "For an audio source, use --audio with an end time.")
    require(
        not audio or (end is not None and src["audio"] is not False),
        "Audio requires an end time and a source with sound.",
    )
    start, stop = span(start, src["duration"] if end is None else end, src["duration"])
    suffix = "wav" if audio else "mp4" if end is not None else "png"
    name = str(start) + (f"-{stop}" if end is not None else "") + "." + suffix
    target = lib.root / "evidence" / sid / name
    if target.is_file() and target.stat().st_size:
        return target
    target.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        out = Path(folder) / name
        convert(src["path"], out, start, None if end is None else stop, audio)
        lib.source(sid, verify=True)
        os.replace(out, target)
    return target


def transcribe(lib, sid, model, *, language=None, start=0, end=None, chunk=240, threads=4):
    """Persist completed ASR windows even when a later decode is interrupted."""
    src = lib.source(sid, verify=True)
    require(
        src["kind"] in {"video", "audio"} and src["audio"] is not False,
        "Transcription requires media with an audio track.",
    )
    start, stop = span(start, src["duration"] if end is None else end, src["duration"])
    require(chunk > 0 and threads > 0, "Use a positive chunk length and thread count.")
    model = model.resolve(strict=True)
    require((model / "model.bin").is_file(), "--model needs a local CTranslate2 model directory.")
    try:
        import faster_whisper
    except ImportError:
        raise ValueError("Install the optional faster-whisper package for local ASR.") from None
    engine, saved, reused = None, 0, 0
    settings = {
        "language": language,
        "engine": faster_whisper.__version__,
        "model_sha256": hash_file(model / "model.bin"),
        "source_sha256": src["sha256"],
    }
    while start < stop:
        finish = min(stop, start + chunk)
        config = {**settings, "start": start, "end": finish}
        dest = lib.root / "asr" / sid / f"{start}-{finish}.json"
        if dest.exists():
            require(read(dest)["config"] == config, "ASR settings changed. Use a new source ID.")
            reused += 1
        else:
            if engine is None:
                engine = faster_whisper.WhisperModel(
                    str(model),
                    device="cpu",
                    compute_type="int8",
                    cpu_threads=threads,
                    local_files_only=True,
                )
            with tempfile.TemporaryDirectory() as folder:
                wav = Path(folder) / "audio.wav"
                convert(src["path"], wav, start, finish, True)
                pieces, _ = engine.transcribe(
                    str(wav),
                    language=language,
                    beam_size=3,
                    vad_filter=True,
                    condition_on_previous_text=False,
                )
                rows = []
                for piece in pieces:
                    a, b = max(start, start + piece.start), min(finish, start + piece.end)
                    if a < b and piece.text.strip():
                        rows.append(
                            {
                                "start": a,
                                "end": b,
                                "text": piece.text.strip(),
                                "logprob": round(piece.avg_logprob, 4),
                            }
                        )
            lib.source(sid, verify=True)
            save(
                dest,
                {
                    "config": config,
                    "status": "unreviewed" if rows else "check_silence",
                    "cues": rows,
                },
            )
            saved += 1
        start = finish
    return {"source": sid, "saved": saved, "reused": reused}
