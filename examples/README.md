# A four-second investigation

**Can this easing curve drive a progress bar that must stay within its track?**

The [motion study](../skills/cueatlas/scripts/cueatlas/sample/motion.mp4) is a silent, original 12-second clip. The [separate critique](../skills/cueatlas/scripts/cueatlas/sample/critique.vtt) is a fictional timed text source. Both names are illustrative. A numerical check is generated locally with [the demo](../skills/cueatlas/scripts/cueatlas/demo.py).

[Download the interactive file](https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html) or read the [Markdown](notes.md) and [JSON](notes.json) exports. The demonstration is self-contained. An ordinary export links to your original files and never embeds them.

## Reproduce the finding

From the project root, run these commands with Python 3.11 or newer.

```sh
python cue.py demo
python cue.py --root cueatlas-demo search --raw "overshoots"
python cue.py --root cueatlas-demo get overshoot
python cue.py --root cueatlas-demo search --kind failure
python cue.py --root cueatlas-demo get cubic-test
```

| Evidence | What it establishes |
| --- | --- |
| [Motion, 00:04–00:08](../skills/cueatlas/scripts/cueatlas/sample/motion.mp4#t=4,8) | At 6.125 s the orange marker reads 110.0% and the teal one reads 92.5%. |
| [Critique, 00:00–00:09.800](../skills/cueatlas/scripts/cueatlas/sample/critique.vtt) | The critic allows extra travel for decoration and rules it out for a bounded meter. This source contains text only. |
| `back-test` | Sampling the back curve at 1,001 evenly spaced times gives a peak near 1.1 at normalized time 0.580. |
| `cubic-test` | With the same sample times the cubic curve stays within the track and never moves backward. |

**For this meter, use the cubic curve.** The test says nothing about which animation feels more expressive. The reader lets you follow both the supporting test and the qualification.

## Write your own note

Start a second, empty library with the same source. The supplied duration lets you do this without FFmpeg. First open the video in a player and verify the numbers.

```sh
python cue.py --root .cueatlas-lab ingest skills/cueatlas/scripts/cueatlas/sample/motion.mp4 --id motion --duration 12 --captions skills/cueatlas/scripts/cueatlas/sample/motion.vtt
python cue.py --root .cueatlas-lab note motion 4 8 --id peak --basis visual --tag easing --title "Which marker crosses the guide?" --text "At 6.125 s orange reads 110.0% and teal reads 92.5%." --scope "The middle scene only."
python cue.py --root .cueatlas-lab get peak
python cue.py --root .cueatlas-lab progress motion
python cue.py --root .cueatlas-lab export
```

Open `.cueatlas-lab/index.html`. The four cited seconds are separate from the time a reviewer has recorded as watched. To log only a passage you actually reviewed, use [the review commands](../skills/cueatlas/references/review.md).

## Try a tool request

Suppose a different recording has an unreadable scale. The [request example](../skills/cueatlas/references/tools.md) shows how to describe the missing capability, scope, data transfer, fallback and verification. The host presents the request. A local record grants no access.

## Rebuild the bilingual web demo

Run `python examples/build_demo.py` from the repository root. This regenerates [the static page](../docs/index.html) from the bundled sample only. It includes a hand-written Chinese version of the six example notes. The original captions and the English notes remain available. The regular export never translates your library automatically.
