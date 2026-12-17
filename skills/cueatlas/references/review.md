# Resumable review

Each registered source has a review task at revision 0. The original, its captions, cited intervals and submitted drafts have distinct meanings. A worker can be a single local reviewer. No background scheduler or automatic agent creation is involved.

Review pending [tool requests](tools.md) in `status` or `show SOURCE`. Pass the request ID, source and unresolved locator in the handoff. The coordinator can combine matching requests across recordings.

## Resume

Read `status` and `show SOURCE`. Check the last saved draft, outstanding questions, next action and `progress SOURCE`. Prioritize submitted drafts and interrupted work. Keep each source with one reviewer at a time. If parallel work is authorized, split by recording, then route difficult subquestions separately. A coordinator should consolidate and check the final library.

The example assumes `talk` is at revision 0 and is at least 120 seconds long. Supply the current revision from the last successful operation. Each transition creates one immutable JSON file. A stale writer must reread state.

```sh
work talk claim --actor ana --rev 0
work talk save --actor ana --rev 1 --seen 0 32 --note "Opening checked" --next "Check the cut at 32"
work talk pause --actor ana --rev 2 --draft draft.md --note "Unclear label" --next "Read the label at 34"
work talk claim --actor ren --rev 3
work talk submit --actor ren --rev 4 --seen 32 120 --note "First two minutes checked" --draft draft.md
work talk accept --actor coordinator --rev 5 --note "Citations checked for the assigned excerpt"
```

- `--seen START END` may repeat. Only report inspected material. For a transcript this means text review. For a PDF use `--page N`. Overlaps count once. A sample at two endpoints does not cover the time in between.
- For an abandoned active task, a different reviewer can use `takeover` with a reason in `--note` and the current revision. The previous writer can no longer save against that revision.
- `submit` requires a nonempty UTF-8 draft. The coordinator checks coverage, verifies references and adds approved notes before `accept`. Use `return` with `--note` and `--next` for unresolved problems. Acceptance tracks the assigned scope. It does not mark unseen intervals as reviewed.
- Use `history SOURCE` for all drafts and earlier revisions. `progress SOURCE` reports gaps independently. Review IDs are coordination labels, not access controls. Keep the library on a trusted local filesystem supporting atomic hard links. Avoid sharing an active writer directory through asynchronous file sync.
