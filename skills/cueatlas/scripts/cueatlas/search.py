"""Rebuildable SQLite search. Raw subtitles and reviewed notes stay in separate tables."""

import hashlib
import json
import os
import sqlite3
import tempfile
from contextlib import closing

from .common import normalized, require
from .library import validate_note


def flatten(obj):
    if isinstance(obj, dict):
        for value in obj.values():
            yield from flatten(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from flatten(value)
    elif obj is not None:
        yield str(obj)


def signature(lib):
    digest = hashlib.sha256(b"cueatlas-search-1")
    for pattern in ("sources/*.json", "notes/*.json", "asr/*/*.json"):
        for path in sorted(lib.root.glob(pattern)):
            st = path.stat()
            digest.update(f"{path.relative_to(lib.root)}|{st.st_size}|{st.st_mtime_ns}\n".encode())
    return digest.hexdigest()


def create(db, lib, stamp):
    sources, notes = lib.sources(), lib.notes()
    db.execute("CREATE TABLE meta (signature TEXT, trigram INTEGER)")
    db.execute("CREATE TABLE notes (id TEXT PRIMARY KEY, kind TEXT, body TEXT, data TEXT)")
    db.execute("CREATE TABLE cues (source TEXT, start REAL, body TEXT, data TEXT)")
    try:
        db.execute("CREATE VIRTUAL TABLE text_idx USING fts5(body, tokenize='trigram')")
        trigram = True
    except sqlite3.OperationalError:
        trigram = False
    for sid, src in sources.items():
        for cue in lib.cues(src):
            data = {"source": sid, **cue}
            db.execute(
                "INSERT INTO cues VALUES(?,?,?,?)",
                (sid, cue["start"], normalized(cue["text"]), json.dumps(data, ensure_ascii=False)),
            )
    for nid, note in notes.items():
        validate_note(note, sources, notes)
        fields = list(flatten(note))
        for ref in note["evidence"]:
            src = sources[ref["source"]]
            fields.extend(
                str(src[k]) for k in ("title", "by", "series", "version", "recorded") if src.get(k)
            )
        body = normalized("\n".join(fields))
        row = db.execute(
            "INSERT INTO notes VALUES (?,?,?,?)",
            (nid, note["kind"], body, json.dumps(note, ensure_ascii=False)),
        )
        if trigram:
            db.execute("INSERT INTO text_idx(rowid,body) VALUES (?,?)", (row.lastrowid, body))
    db.execute("INSERT INTO meta VALUES (?,?)", (stamp, trigram))
    db.commit()
    return {"notes": len(notes), "sources": len(sources), "trigram": trigram}


def rebuild(lib):
    require((lib.root / "sources").is_dir(), "No library here. Ingest a source or run demo first.")
    stamp = signature(lib)
    with tempfile.TemporaryDirectory(dir=lib.root) as tmp:
        path = os.path.join(tmp, "index.sqlite")
        with closing(sqlite3.connect(path)) as db:
            result = create(db, lib, stamp)
        require(signature(lib) == stamp, "Library changed while indexing. Run rebuild again.")
        os.replace(path, lib.root / "index.sqlite")
    return result


def connect(lib):
    path = lib.root / "index.sqlite"
    if path.is_file():
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            row = db.execute("SELECT signature FROM meta").fetchone()
            if row and row[0] == signature(lib):
                return db
        except sqlite3.DatabaseError:
            pass
        db.close()
    rebuild(lib)
    return sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)


def matches(src, source, by, version, series):
    filters = {"id": source, "by": by, "version": version, "series": series}
    return all(normalized(src.get(k) or "") == normalized(v) for k, v in filters.items() if v)


def search(
    lib,
    query="",
    *,
    kind=None,
    tags=(),
    by=None,
    source=None,
    version=None,
    series=None,
    raw=False,
    limit=50,
):
    terms = normalized(query).split()
    require(limit > 0, "Use a positive result limit.")
    require(not raw or (not kind and not tags), "Tags and note kinds apply to notes only.")
    sources = lib.sources()
    fields, args = [], []
    selected = {normalized(t) for t in tags}
    if kind:
        fields.append("kind=?")
        args.append(kind)
    for term in terms:
        fields.append("instr(body,?)>0")
        args.append(term)
    with closing(connect(lib)) as db:
        long_terms = [term for term in terms if len(term) >= 3]
        if not raw and long_terms and db.execute("SELECT trigram FROM meta").fetchone()[0]:
            fields.append("rowid IN (SELECT rowid FROM text_idx WHERE text_idx MATCH ?)")
            args.append(" AND ".join('"' + term.replace('"', '""') + '"' for term in long_terms))
        condition = " WHERE " + " AND ".join(fields) if fields else ""
        body = "cues" if raw else "notes"
        order = "source,start" if raw else "id"
        rows = db.execute(f"SELECT data FROM {body}{condition} ORDER BY {order}", args)
        result = []
        for (data,) in rows:
            item = json.loads(data)
            ids = [item["source"]] if raw else [r["source"] for r in item["evidence"]]
            if not any(matches(sources[sid], source, by, version, series) for sid in ids):
                continue
            if not raw:
                topics = {normalized(t) for t in item.get("tags", []) + item.get("aliases", [])}
                if not selected.issubset(topics):
                    continue
                item = {
                    k: item[k]
                    for k in (
                        "id",
                        "kind",
                        "title",
                        "basis",
                        "result",
                        "text",
                        "primary",
                        "tags",
                        "evidence",
                        "related",
                        "relation",
                    )
                    if k in item
                }
            result.append(item)
            if len(result) == limit and not selected:
                break
    if selected:
        result.sort(key=lambda x: normalized(x.get("primary", "")) not in selected)
    return result[:limit]


def topics(lib, scope):
    groups = {}
    sources = lib.sources()
    for note in lib.notes().values():
        tags = note.get("tags", [])
        if scope == "note":
            groups[note["id"]] = set(tags)
        else:
            for ref in note["evidence"]:
                src = sources[ref["source"]]
                key = src["id"] if scope == "source" else src.get("by") or "(unattributed)"
                groups.setdefault(key, set()).update(tags)
    if scope != "note":
        for src in sources.values():
            key = src["id"] if scope == "source" else src.get("by") or "(unattributed)"
            groups.setdefault(key, set()).update(src.get("tags", []))
    return {k: sorted(v, key=normalized) for k, v in sorted(groups.items())}
