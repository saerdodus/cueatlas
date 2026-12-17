# Command reference

Run `python -B "/absolute/path/to/cueatlas/scripts" --root "/path/to/library" COMMAND` from any directory. In the repository, `python cue.py` is a shorter prefix. After an optional `python -m pip install .`, the command is `cueatlas`. The installed skill includes its own scripts and needs no package install.

The root defaults to `.cueatlas` under the working directory, overridden by `CUEATLAS_HOME` or `--root` before the subcommand. Use a dedicated directory. Inputs are local paths. The CLI returns UTF-8 JSON on success, errors on stderr and a nonzero exit code on failure. A partial folder import returns its error map and exits 1.

## Create and query

```sh
scan "./recordings"
scan "./recordings" --ingest --series "Design lab"
ingest talk.mp4 --id talk --by "Mira" --series "Workshop" --captions talk.vtt
ingest critique.srt --id critique
sources
search --raw "baseline" --source talk
note talk 01:20 01:29 --id alignment --title "Which edge moved?" --text "The left edge stays fixed as the right edge moves." --scope "The first resize in this clip." --basis visual --tag layout
search "edge" --tag layout --by Mira
get alignment
tags --scope speaker
progress talk
export
```

Examples are independent. Use actual files and observations. `scan` previews recognized video, audio, caption, ZIP, 7z, RAR and PDF files recursively. It skips hidden entries and links, excludes the library and pairs a subtitle with matching media only when unambiguous in that folder. Review the skipped list and register other materials individually. `--ingest` hashes the chosen sources and registers them. It never watches a video or submits a draft. Rerunning a matching registration is safe. Resolve collisions using an explicit new ID.

- `ingest` keeps the original in place. IDs use lowercase ASCII letters, digits, underscores and hyphens. Use `--title`, `--by`, `--series`, `--recorded YYYY-MM-DD`, `--version` and repeated `--tag` when known. Use FFprobe or FFmpeg for timed media, or `--duration 123.4` for a known length. See [capture](capture.md) for optional tools.
- `search` intersects literal, case-folded terms. It supports one-character queries and uses SQLite FTS5 trigram when available. `--raw` searches unreviewed captions and ASR separately. Combine `--source`, `--by`, `--series` and `--version` for the same source. For notes, `--kind` accepts `lesson`, `experiment` or `failure`. Repeated `--tag` requires every specified tag or alias. The default limit is 50. Use `--limit N` to change it.
- `tags --scope note|source|speaker` rolls up topics. A broad speaker tag is not copied down to every note. `get ID` returns the note, original paths, matching cues, cached media, and incoming links. Keep its output private.
- `verify ID` checks a source and its sidecar by SHA-256. `audit` checks the full library and rebuilds the index. `rebuild` refreshes the index without the media. Search lazily reindexes changed JSON. The review history lives outside SQLite.
- `export` refreshes `index.html`, `notes.md` and `notes.json`. Use `--lang zh` for Chinese reader controls and Markdown labels. The original notes keep their language. Open the HTML file directly for local media access. Browser codec support varies. `export --portable` omits generated local media links but retains text, names and timestamps. Inspect the contents before sharing. It does not package the video.
- `demo` creates the independent `cueatlas-demo` folder unless `--root` is set. The embedded video and fictional speakers are for demonstration only.

## Structured notes

Use `add note.json` to write a UTF-8 JSON draft. Keep drafts outside `notes/`. Submission is idempotent for identical data. Give corrections a new ID, `related` and `relation`. For a single timed observation, the `note` shortcut above is equivalent to this format.

```json
{
  "id": "alignment",
  "kind": "lesson",
  "title": "Which edge moved?",
  "text": "The left edge stays fixed as the right edge moves.",
  "scope": "The first resize in this clip.",
  "basis": "visual",
  "primary": "layout",
  "tags": ["layout", "resize"],
  "aliases": ["缩放"],
  "evidence": [{"source": "talk", "start": 80, "end": 89, "frames": [81.5, 87]}]
}
```

`id`, `kind`, `title`, `text`, `scope`, and a nonempty `evidence` list are required. Lessons require `basis`. Use [evidence and tests](evidence.md) for practice records and [review and handoff](review.md) for job transitions. Each citation uses one registered `source` and exactly the locator appropriate to its kind.

| Source kind | Locator |
| --- | --- |
| Video, audio, standalone captions | Numeric `start` and `end` in seconds. For video only, optional `frames` inside the interval |
| PDF | `page`, an integer starting at 1 |
| Archive | `member`, an exact listed member name |
| Other file | `locator`, a specific section, object or result |

Only the JSON source records, notes, transcripts, review events and actual evidence need preservation. The CLI writes no remote database. Back up the original media independently.
