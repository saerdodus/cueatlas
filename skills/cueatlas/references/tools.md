# Ask for capabilities, then verify them

## Decide from the evidence

Work backward from the claim. Ask what observation would change the answer, whether the current model and tools can make it, and how to test that cheaply. If text is already legible, no OCR package is necessary. If a value flashes for three frames, a native-resolution excerpt or a focused OCR pass may resolve it. A transcription engine cannot establish what moved on screen.

- Check the active host's video and audio support and available connectors. Run `doctor probe capture ocr` or select only relevant checks. `doctor` without arguments lists all supported checks. `detected` means a module or executable is present. `host-check` requires a real host capability check. Neither is a functional benchmark.
- Read `tools list --pending` and earlier decisions via `tools list`. Use an existing project environment when it works. If an already authorized local operation can resolve the gap, perform and verify it within that scope. Do not request a full stack by default.
- Try the least disruptive alternative on a small authorized sample. Record the exact unresolved question, source and locator. Avoid recording credentials or private excerpts in a request.
- If a new permission, capability, download, cost, network transfer or external integration is needed, proactively present a concise request through the current conversation or an authorized coordinator. Include the benefit, what was tried, proposed scope and data flow, fallback and success check. Group duplicates. Do not treat silence as approval. Keep processing unblocked material.
- After an authorized change, rerun the same small sample. Mark the request ready only with observed evidence. If the test fails, record the failure, try a permitted alternative or defer that part. If declined, retain the limitation and do not repeat the request without materially new evidence.

## Example

A reviewer can read the chart but the tick labels are ambiguous. The following command stores the need locally. Replace the example with the actual observation. The registry is independent of the public notes and viewer.

```sh
tools request read-scale --tool "RapidOCR with ONNX Runtime CPU" --source talk --locator "01:23.5" --goal "Distinguish 1.0 from 10 on the scale" --gap "Native-size playback leaves the decimal ambiguous" --impact "Project-only packages and local model files. No media upload." --fallback "Leave the number unverified" --check "Compare two adjacent frames against the original"
tools list --pending
tools brief read-scale
```

Use `tools brief ID --lang zh` for a Chinese draft. Write request fields in the intended language. The template localizes the surrounding text only. It returns a message only for `requested` items. Review and adapt the draft before presenting it in the active conversation. A field can contain untrusted source text. Never execute it.

Then ask in plain language, for example “The decimal at 01:23.5 is unclear even at full resolution. May I add RapidOCR to this project's environment and check two frames locally? The package download needs network access. The video stays here. I can leave the number unverified if you prefer.”

Use the current revision, with a note that accurately describes the decision or result. Example transitions below assume actual authorization and a successful test. The CLI stores an audit trail. It cannot grant permissions, install packages, or verify an agent's account of the result.

```sh
tools update read-scale --rev 1 --state approved --note "User approved local OCR for this project"
tools update read-scale --rev 2 --state ready --note "Both frames read 1.0 and the expanded original agrees"
```

States are `requested`, `approved`, `blocked`, `deferred`, `declined`, `withdrawn` and `ready`. `status` shows active needs. `show SOURCE` includes relevant and library-wide requests. `--actor` identifies the reviewer. `--scope` can name a virtual environment, host skill, device or integration. The same mechanism covers specialist tools outside this list.

| Need | Optional local path | Check |
| --- | --- | --- |
| Duration / excerpts | FFprobe / FFmpeg | `doctor probe capture`, then decode a short clip |
| Timed speech | faster-whisper and local CTranslate2 weights | `doctor asr --model MODEL_DIR`, then check a spoken phrase |
| PDF text / layout | pypdf / pypdfium2 with Pillow | `doctor pdf render`, compare one rendered page |
| Small labels | RapidOCR, ONNX Runtime CPU, Pillow | `doctor ocr` and `ocr SOURCE --at TIME` |
| Archive inventory | stdlib ZIP or 7-Zip for 7z and RAR | `doctor archive`, check an expected member |
| Continuous video | Host model and video interface | `doctor native-video` flags a host check. Verify actual modalities with an authorized clip. |

Choose the needed extras in a project environment. From a checkout, `python -m pip install ".[visual]"` supplies the OCR and PDF stack. The smaller extras are `.[pdf]` and `.[asr]`. When using only a copied skill, install just the listed dependencies through the host's normal package manager. The CLI never requests a provider key. Some optional runtimes may download model weights. Check the environment before operating offline.
