<p align="center">
  <strong>English</strong> · <a href="docs/i18n/README.zh-CN.md">简体中文</a> · <a href="docs/i18n/README.zh-TW.md">繁體中文</a> · <a href="docs/i18n/README.ja.md">日本語</a> · <a href="docs/i18n/README.ko.md">한국어</a> · <a href="docs/i18n/README.es.md">Español</a> · <a href="docs/i18n/README.pt-BR.md">Português (Brasil)</a> · <a href="docs/i18n/README.fr.md">Français</a> · <a href="docs/i18n/README.de.md">Deutsch</a> · <a href="docs/i18n/README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">Find the answer. Replay the moment that proves it.</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/"><strong>▶ Try the live demo</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">Download HTML</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="examples/notes.md">Sample notes</a> &nbsp;·&nbsp; <a href="skills/cueatlas/references/commands.md">CLI guide</a> &nbsp;·&nbsp; <a href="LICENSE">MIT</a>
</p>

CueAtlas turns tutorials, lectures and recordings into a searchable local knowledge base. Ask a question, open the cited clip, then follow the links to a second source, a failed test or a correction.

> [!IMPORTANT]
> Designed for **GPT 6.3 and newer models**. The full skill may not work correctly if the model or host lacks **native video understanding**. The demo, local search and exports work without a model.

## Why did the marker pass 100%?

Open the live demo or download the HTML file and open it in a browser. Select **Play 00:04–00:08**. At `00:06.125`, the orange marker reads **110.0%** and the teal one **92.5%**. The whole clip lasts 12 seconds.

[![CueAtlas reader showing two motion curves, a four-second clip and the evidence behind a note](docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/)

Follow `overshoot` to `back-test`. The first curve breaks the limit in a 1,001-point test. Open `cubic-test` to see the same test pass with a different curve. The separate critique explains why a decorative flourish and a progress bar have different constraints.

## Use it in Codex

Paste this into Codex. The skill ships with its own Python scripts.

```text
$skill-installer Install the skill from
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

In the next turn, give it a recording and a question.

> Use $cueatlas to study the videos in ./workshop. Where do the two presenters give different advice about easing? Replay both moments, keep the conditions for each recommendation, and export a searchable library. Tell me what you could not verify.

## Try the CLI

The demo needs **Python 3.11+** and the standard library. No API key, model download or FFmpeg is required for this example.

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo
python cue.py --root cueatlas-demo search "overshoot"
python cue.py --root cueatlas-demo get back-test
```

Open `cueatlas-demo/index.html`. The folder also contains `notes.md` and `notes.json`. The reader has English and Chinese controls. Your notes keep their original language.

## Bring your own recording

Replace the paths with your files. Use FFmpeg or FFprobe to read the duration, or supply a known length with `--duration SECONDS`. Omit `--captions` if you have no subtitles.

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export
```

`ingest` registers the file and indexes supplied captions on the next search. The skill or a human reviewer watches the relevant passages and writes the notes. The CLI keeps caption coverage, processed audio, citations and reviewed intervals separate.

[Write your first note with the included clip →](examples/README.md#write-your-own-note)

## What happens when a tool is missing?

If a tiny label matters, the skill first checks the original frame and available tools. If the value is still ambiguous, it asks for the minimum capability it needs, explains any download or data transfer and offers a fallback. After approval it verifies the result on a sample. Other sections can proceed meanwhile.

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` checks availability. `tools brief ID` drafts a request for the current conversation. The request log survives a handoff. Recording a request does not install software, send a message or grant permission.

## Local files and sharing

The default library is `.cueatlas/`. Originals stay in place. Local exports can contain file paths, subtitles and names. `export --portable` removes generated media links and leaves the text intact. Review the result before sharing. Check the host’s data handling before opening a private recording with a video tool.

---

[SKILL.md](skills/cueatlas/SKILL.md) · [Evidence & tests](skills/cueatlas/references/evidence.md) · [Resume a review](skills/cueatlas/references/review.md) · [Optional tools](skills/cueatlas/references/tools.md) · [Contributing](CONTRIBUTING.md) · [MIT © saerdodus](LICENSE)
