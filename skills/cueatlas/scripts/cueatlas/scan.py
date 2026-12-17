"""Inventory a course directory, grouping only unambiguous subtitle pairs."""

import os
import subprocess
import zipfile
from pathlib import Path

from . import media
from .common import require

SUPPORTED = media.VIDEO | media.AUDIO | media.CAPTIONS | {".pdf", ".zip", ".7z", ".rar"}


def inventory(lib, folder):
    root = Path(folder).expanduser().resolve(strict=True)
    require(
        root.is_dir() and not root.is_relative_to(lib.root),
        "Choose an input folder outside the library.",
    )
    matched, skipped = [], []

    def failed(exc):
        raise exc

    for base, dirs, names in os.walk(root, onerror=failed, followlinks=False):
        parent = Path(base)
        dirs[:] = sorted(
            d
            for d in dirs
            if not d.startswith(".")
            and (parent / d).resolve() == parent / d
            and parent / d != lib.root
        )
        files = []
        for name in sorted(names):
            p = parent / name
            if (
                name.startswith(".")
                or p.is_symlink()
                or not p.is_file()
                or p.suffix.lower() not in SUPPORTED
            ):
                skipped.append(str(p.relative_to(root)))
            else:
                files.append(p)
        groups = {}
        for path in files:
            groups.setdefault(path.stem.casefold(), []).append(path)
        for group in groups.values():
            subs = [p for p in group if p.suffix.lower() in media.CAPTIONS]
            videos = [p for p in group if p.suffix.lower() in media.VIDEO | media.AUDIO]
            paired = len(subs) == len(videos) == 1
            for path in group:
                if paired and path == subs[0]:
                    continue
                row = {"file": str(path.relative_to(root))}
                if paired and path == videos[0]:
                    row["captions"] = str(subs[0].relative_to(root))
                matched.append(row)
    return root, matched, skipped


def scan(lib, folder, *, ingest=False, by=None, series=None):
    root, rows, skipped = inventory(lib, folder)
    errors = {}
    if ingest:
        for row in rows:
            try:
                result = lib.ingest(
                    root / row["file"],
                    by=by,
                    series=series,
                    sidecar=root / row["captions"] if "captions" in row else None,
                )
                row["id"] = result["id"]
            except (ValueError, OSError, subprocess.SubprocessError, zipfile.BadZipFile) as exc:
                errors[row["file"]] = str(exc)
    return {
        "mode": "ingest" if ingest else "preview",
        "directory": str(root),
        "items": rows,
        "skipped": skipped,
        "errors": errors,
    }
