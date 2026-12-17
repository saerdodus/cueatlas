"""Immutable, human-readable sources and notes. Search is a disposable projection."""

import re
from datetime import date
from pathlib import Path

from . import captions, media
from .common import (
    check_id,
    coverage,
    hash_file,
    labels,
    nonempty,
    read,
    require,
    save,
    seconds,
    span,
)

KINDS = ("lesson", "experiment", "failure")
BASES = ("caption", "audio", "visual", "audiovisual", "document", "inference", "cross-check")
TIMED = ("video", "audio", "transcript")
RELATIONS = ("supports", "contradicts", "corrects", "qualifies", "retests", "compares")


def fingerprint(path):
    stat = path.stat()
    require(path.is_file(), f"Expected a regular file at {path}.")
    digest = hash_file(path)
    after = path.stat()
    require(
        (stat.st_size, stat.st_mtime_ns) == (after.st_size, after.st_mtime_ns),
        "The source changed while being read. Register the new revision separately.",
    )
    return {
        "path": str(path),
        "bytes": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
        "sha256": digest,
    }


def verify_file(info, full):
    path = Path(info["path"])
    stat = path.stat()
    require(stat.st_size == info["bytes"], f"{path.name} changed size. Check the source revision.")
    if full:
        require(hash_file(path) == info["sha256"], f"Hash mismatch for {path.name}.")
    else:
        require(stat.st_mtime_ns == info["mtime_ns"], f"{path.name} changed. Verify its revision.")


def validate_ref(src, ref):
    kind = src["kind"]
    expected = {"source"}
    if kind in TIMED:
        expected.update(("start", "end", "frames"))
    else:
        expected.add({"pdf": "page", "archive": "member"}.get(kind, "locator"))
    require(set(ref) <= expected, "Unexpected citation fields. Use the source's locator type.")
    if kind in TIMED:
        require(
            all(type(ref.get(key)) in (int, float) for key in ("start", "end")),
            "A timed reference needs numeric start and end in source seconds.",
        )
        a, b = span(ref["start"], ref["end"], src["duration"])
        if "frames" in ref:
            require(kind == "video" and isinstance(ref["frames"], list), "Frames require video.")
            for frame in ref["frames"]:
                require(
                    type(frame) in (int, float) and a <= seconds(frame) < b,
                    "Frame outside the cited interval.",
                )
    elif kind == "pdf":
        page = ref.get("page")
        require(
            type(page) is int and src["pages"] and 1 <= page <= src["pages"],
            "Expected an accessible, one-based PDF page.",
        )
    elif kind == "archive":
        require(ref.get("member") in src["members"], "Member missing from archive listing.")
    else:
        nonempty(ref.get("locator"), "a section or object locator")


def validate_note(note, sources, known):
    require(isinstance(note, dict), "Expected one JSON note object.")
    nid = check_id(note["id"])
    for field in ("title", "text", "scope"):
        nonempty(note.get(field), field)
    require(note["kind"] in KINDS, f"Choose a kind from {KINDS}.")
    for field in ("tags", "aliases", "related"):
        labels(note.get(field, []), field)
    refs = note.get("evidence")
    require(isinstance(refs, list) and refs, "Cite at least one source.")
    kinds, hashes = set(), set()
    for ref in refs:
        require(isinstance(ref, dict), "Each citation must be an object.")
        sid = check_id(ref["source"])
        require(sid in sources, f"No registered source {sid}.")
        src = sources[sid]
        validate_ref(src, ref)
        kinds.add(src["kind"])
        hashes.add(src["sha256"])
    related = note.get("related", [])
    for ref in related:
        require(check_id(ref) != nid and ref in known, f"Invalid related note {ref}.")
    if "relation" in note:
        require(
            note["relation"] in RELATIONS and related,
            "A relation needs related IDs and a supported verb.",
        )
    if "primary" in note:
        require(note["primary"] in note.get("tags", []), "Include the primary topic in tags.")
    if note["kind"] == "lesson":
        basis = note.get("basis")
        require(basis in BASES, f"State the basis of the claim. Choose from {BASES}.")
        require("result" not in note, "Put test outcomes in separate experiment or failure notes.")
        if basis in {"visual", "audiovisual"}:
            require("video" in kinds, "A visual claim needs a video source.")
        if basis in {"audio", "audiovisual"}:
            require(
                any(
                    sources[r["source"]]["kind"] in ("audio", "video")
                    and sources[r["source"]].get("audio") is not False
                    for r in refs
                ),
                "An audible claim needs a media source with sound.",
            )
        if basis == "cross-check":
            require(len(hashes) >= 2, "Cross-checks need at least two distinct source revisions.")
        if basis == "caption":
            require(kinds.intersection(TIMED), "Captions require a timed source.")
        if basis == "document":
            require(kinds.difference(TIMED), "Cite a document, report or archive member.")
    else:
        require(related, "Link the test to the lesson or prior attempt.")
        require("basis" not in note, "Practice results are separate from a lesson's basis.")
        for field in ("environment", "expected", "limits"):
            nonempty(note.get(field), field)
        require(labels(note.get("steps"), "steps"), "Supply reproducible steps.")
        require(note.get("result") in ("passed", "failed", "inconclusive"), "Missing test result.")
        require(
            note["kind"] != "failure" or note["result"] == "failed",
            "Failure requires a failed test.",
        )
    return note


class Library:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve()

    def _path(self, folder, ident):
        return self.root / folder / (check_id(ident) + ".json")

    def _rows(self, folder):
        output = {}
        for file in sorted((self.root / folder).glob("*.json")):
            data = read(file)
            require(check_id(data["id"]) == file.stem, f"ID mismatch in {file.name}.")
            output[file.stem] = data
        return output

    def sources(self):
        return self._rows("sources")

    def notes(self):
        return self._rows("notes")

    def source(self, sid, *, verify=False, full=False):
        path = self._path("sources", sid)
        require(path.is_file(), f"Unknown source {sid}. Run ingest first.")
        src = read(path)
        require(src["id"] == sid, "Source ID mismatch.")
        if verify or full:
            verify_file(src, full)
            if "sidecar" in src:
                verify_file(src["sidecar"], full)
        return src

    def ingest(
        self,
        path,
        *,
        sid=None,
        title=None,
        by=None,
        series=None,
        version=None,
        recorded=None,
        tags=(),
        sidecar=None,
        duration=None,
    ):
        path = Path(path).expanduser().resolve(strict=True)
        if recorded:
            recorded = date.fromisoformat(recorded).isoformat()
        info = fingerprint(path)
        slug = re.sub("[^a-z0-9]+", "-", path.stem.lower()).strip("-")[:60]
        sid = check_id(sid or f"{slug or 'source'}-{info['sha256'][:8]}")
        cur = self._path("sources", sid)
        src = {
            "id": sid,
            "title": nonempty(title or path.stem, "title"),
            "by": by,
            "series": series,
            "version": version,
            "recorded": recorded,
            "tags": labels(list(tags)),
            **info,
        }
        if path.suffix.lower() in media.CAPTIONS:
            require(
                sidecar is None and duration is None, "A subtitle file already defines a timeline."
            )
            rows = captions.load(path)
            src.update(
                kind="transcript",
                duration=max(r["end"] for r in rows),
                duration_basis="last cue",
                cues=rows,
            )
        else:
            src.update(media.inspect(path, duration))
            if sidecar is not None:
                require(src["kind"] in {"audio", "video"}, "--captions requires media.")
                sub = Path(sidecar).expanduser().resolve(strict=True)
                src["sidecar"] = fingerprint(sub)
                src["cues"] = captions.load(sub, src["duration"])
                verify_file(src["sidecar"], False)
        verify_file(src, False)
        if not self.root.exists():
            self.root.mkdir(parents=True, exist_ok=True)
        ignore = self.root / ".gitignore"
        if not ignore.exists() and (
            not any(self.root.iterdir()) or (self.root / ".cueatlas-example").is_file()
        ):
            write_ignore(ignore)
        save(cur, src)
        return {
            key: value for key, value in src.items() if key not in {"cues", "members", "sidecar"}
        }

    def add(self, note):
        require(
            isinstance(note, dict) and isinstance(note.get("evidence"), list),
            "Provide a JSON note with an evidence list.",
        )
        sources = {}
        for ref in note["evidence"]:
            require(isinstance(ref, dict), "Each citation needs a source ID.")
            sid = check_id(ref["source"])
            sources[sid] = self.source(sid, verify=True)
        known = {p.stem for p in (self.root / "notes").glob("*.json")}
        validate_note(note, sources, known)
        path = self._path("notes", note["id"])
        if path.exists():
            require(
                read(path) == note, "Note ID already in use. Link a new revision with 'corrects'."
            )
        else:
            save(path, note)
        return {"id": note["id"], "file": str(path)}

    def chunks(self, src):
        for path in sorted((self.root / "asr" / src["id"]).glob("*.json")):
            chunk = read(path)
            config = chunk["config"]
            require(config["source_sha256"] == src["sha256"], "ASR source version mismatch.")
            span(config["start"], config["end"], src["duration"])
            yield chunk

    def cues(self, src):
        for cue in src.get("cues", []):
            yield {**cue, "track": "captions"}
        for chunk in self.chunks(src):
            for cue in chunk["cues"]:
                yield {**cue, "track": "asr"}

    def clips(self, ref):
        if "start" not in ref:
            return
        for p in sorted((self.root / "evidence" / check_id(ref["source"])).glob("*")):
            if p.suffix not in {".mp4", ".wav", ".png"} or not p.is_file():
                continue
            match = re.fullmatch(r"(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?", p.stem)
            if match:
                a = float(match[1])
                b = float(match[2]) if match[2] else None
                if a < ref["end"] and (b > ref["start"] if b else a >= ref["start"]):
                    yield {"path": str(p), "start": a, "end": b}

    def get(self, nid):
        check_id(nid)
        notes, sources = self.notes(), self.sources()
        require(nid in notes, f"Unknown note {nid}.")
        note = validate_note(notes[nid], sources, notes)
        refs = []
        for ref in note["evidence"]:
            src = sources[ref["source"]]
            refs.append(
                {
                    "citation": ref,
                    "source": {
                        k: src.get(k)
                        for k in (
                            "id",
                            "title",
                            "path",
                            "sha256",
                            "by",
                            "recorded",
                            "version",
                            "series",
                        )
                    },
                    "available": Path(src["path"]).is_file(),
                    "cached": list(self.clips(ref)),
                    "raw_cues": [
                        c
                        for c in self.cues(src)
                        if "start" in ref and c["start"] < ref["end"] and c["end"] > ref["start"]
                    ],
                }
            )
        return {
            "note": note,
            "sources": refs,
            "backlinks": [
                {
                    "id": d["id"],
                    "title": d["title"],
                    "relation": d.get("relation", "related"),
                    "kind": d["kind"],
                }
                for d in notes.values()
                if nid in d.get("related", [])
            ],
        }

    def progress(self, sid):
        from .review import current

        src = self.source(sid)
        job = current(self, sid)
        refs = [r for n in self.notes().values() for r in n["evidence"] if r["source"] == sid]
        result = {
            "source": sid,
            "state": job["state"],
            "revision": job["rev"],
            "next": job["next"],
            "citations": len(refs),
        }
        if src["kind"] in TIMED:
            duration = src["duration"]
            chunks = list(self.chunks(src))
            result.update(
                duration=duration,
                duration_basis=src["duration_basis"],
                caption_cues=coverage(
                    [(c["start"], c["end"]) for c in src.get("cues", [])], duration
                ),
                asr_processed=coverage(
                    [(c["config"]["start"], c["config"]["end"]) for c in chunks], duration
                ),
                check_silence=[
                    [c["config"]["start"], c["config"]["end"]]
                    for c in chunks
                    if c["status"] == "check_silence"
                ],
                cited=coverage([(r["start"], r["end"]) for r in refs], duration),
                reviewed=coverage(job["seen"], duration),
            )
        elif src["kind"] == "pdf":
            result.update(pages=src["pages"], reviewed_pages=job["pages"])
        return result

    def audit(self):
        from .review import history

        sources, notes = self.sources(), self.notes()
        checkpoints = 0
        for sid, src in sources.items():
            self.source(sid, full=True)
            checkpoints += len(history(self, sid))
            for cue in self.cues(src):
                span(cue["start"], cue["end"], src["duration"])
        for note in notes.values():
            validate_note(note, sources, notes)
        return {"sources": len(sources), "notes": len(notes), "checkpoints": checkpoints}


def write_ignore(path):
    from .common import write_file

    write_file(path, "# Local evidence and paths are private by default.\n*\n")
