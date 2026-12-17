"""One append-only review history per source. A checkpoint is a compare-and-swap."""

from collections import Counter
from datetime import UTC, datetime

from .common import check_id, coverage, nonempty, read, require, save
from .library import TIMED

ACTIONS = ("claim", "save", "pause", "takeover", "submit", "accept", "return")


def history(lib, sid):
    files = sorted((lib.root / "reviews" / check_id(sid)).glob("*.json"))
    events = []
    version = lib.source(sid)["sha256"]
    for rev, file in enumerate(files, 1):
        event = read(file)
        require(
            file.name == f"{rev:08d}.json"
            and event["rev"] == rev
            and event["source"] == sid
            and event["sha256"] == version,
            f"Missing or mismatched checkpoint for {sid} at revision {rev}.",
        )
        events.append(event)
    return events


def current(lib, sid):
    events = history(lib, sid)
    if not events:
        return {
            "source": sid,
            "rev": 0,
            "state": "pending",
            "owner": None,
            "seen": [],
            "pages": [],
            "next": "Check the source and review the first relevant section.",
        }
    latest = events[-1].copy()
    draft = next((e for e in reversed(events) if e.get("draft")), None)
    if draft:
        latest["last_draft"] = {"rev": draft["rev"], "text": draft["draft"]}
    return latest


def status(lib):
    jobs = [current(lib, sid) for sid in lib.sources()]
    return {
        "counts": dict(Counter(job["state"] for job in jobs)),
        "items": [{k: job[k] for k in ("source", "state", "rev", "owner", "next")} for job in jobs],
    }


def commit(lib, sid, action, rev, actor, *, note="", resume="", seen=(), pages=(), draft=None):
    check_id(actor)
    require(action in ACTIONS, "Unknown review action.")
    src = lib.source(sid, verify=action in ("claim", "takeover", "accept"))
    old = current(lib, sid)
    require(rev == old["rev"], "Stale revision. Read status before continuing.")
    state = old["state"]
    if action == "claim":
        require(state in ("pending", "paused"), "Only pending or paused tasks can be claimed.")
    elif action == "takeover":
        require(state == "active" and old["owner"] != actor, "Expected another active reviewer.")
        nonempty(note, "takeover reason")
    elif action in ("accept", "return"):
        require(state == "submitted" and actor == "coordinator", "Coordinator review required.")
    else:
        require(
            state == "active" and old["owner"] == actor, "The current reviewer must save this task."
        )
    if action not in ("claim", "takeover"):
        nonempty(note, "checkpoint note")
        if action not in ("submit", "accept"):
            nonempty(resume, "next action")
    if seen or pages or draft is not None:
        require(action in ("save", "pause", "submit"), "Only the active reviewer can add evidence.")
    if action == "submit":
        nonempty(draft, "handoff draft")
    ranges = list(old["seen"])
    if seen:
        require(src["kind"] in TIMED, "Only timed sources accept reviewed intervals.")
        ranges = coverage([*ranges, *seen], src["duration"])["ranges"]
    for p in pages:
        require(
            src["kind"] == "pdf" and src["pages"] and type(p) is int and 1 <= p <= src["pages"],
            "Invalid reviewed page.",
        )
    state = {
        "submit": "submitted",
        "pause": "paused",
        "return": "paused",
        "accept": "accepted",
    }.get(action, "active")
    event = {
        "source": sid,
        "sha256": src["sha256"],
        "rev": rev + 1,
        "action": action,
        "owner": actor,
        "state": state,
        "at": datetime.now(UTC).isoformat(),
        "seen": ranges,
        "pages": sorted(set(old["pages"]).union(pages)),
        "note": note.strip() or old.get("note", ""),
        "next": {
            "submit": "Review the draft, check citations and merge approved notes.",
            "accept": "",
        }.get(action, resume.strip() or old["next"]),
    }
    if draft is not None:
        event["draft"] = nonempty(draft, "draft")
    save(lib.root / "reviews" / sid / f"{rev + 1:08d}.json", event)
    return {k: v for k, v in event.items() if k != "draft"}
