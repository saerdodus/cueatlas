# Contributing to CueAtlas

A useful change helps someone find, verify or revisit an observation. Include a small reproduction with the expected behavior. A few synthetic captions or a generated clip are usually enough.

## Run the checks

Use Python 3.11 or newer from a fresh checkout. The core has no third-party dependencies.

```sh
python -B -m unittest discover -s tests -v
python -B cue.py demo
python -B cue.py --root cueatlas-demo audit
```

Install FFmpeg with libx264, or point `CUEATLAS_FFMPEG` to its executable, to include the optional capture test. Open `cueatlas-demo/index.html`, play the cited window and follow the links from the failure to the retest. For reader changes, try a narrow window, keyboard navigation, the language switch and an unavailable original.

For a package change, build a wheel with `python -m pip wheel . --no-deps -w dist` and install it in a fresh virtual environment. Run `cueatlas demo` from outside this checkout. The interface files and the sample clip must travel with the package. The copied skill must also work on its own.

## Where things live

- [SKILL.md](skills/cueatlas/SKILL.md) defines when to watch, ask for a tool or cross-check a claim. Keep the detailed procedures under [references](skills/cueatlas/references).
- [The package](skills/cueatlas/scripts/cueatlas) supplies both the skill and CLI. `library.py` checks citations, `review.py` saves checkpoints, and `tooling.py` records tool requests.
- [The sample](skills/cueatlas/scripts/cueatlas/demo.py) pairs an original silent animation with a fictional critique and a numerical test. To refresh [the examples](examples), run the demo in an empty directory and copy only `notes.md` and `notes.json`.
- [The translated guides](docs/i18n) share the same demo, installation path and model limitations. Keep these consistent when changing the English guide.

## What to include

Use a focused regression test. Keep the Python standard library sufficient for the demo. Optional operations should explain what is missing and preserve work already completed. A new type of evidence should have a precise locator and a case that must be rejected.

Use synthetic or redistributable inputs. Review screenshots, logs and exported notes for private names, paths and tokens. Keep recordings, personal databases and model weights out of issues and pull requests. For sensitive reports, use GitHub’s private vulnerability reporting option if available. Do not publish secrets in an issue.

Contributions are made under the [MIT License](LICENSE).
