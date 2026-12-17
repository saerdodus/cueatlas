<p align="center">
  <a href="../../README.md">English</a> · <strong>简体中文</strong> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">搜到答案，点回原片，看清它是怎么得出来的。</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/?lang=zh"><strong>▶ 在线体验</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">下载离线版</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">示例笔记</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">命令手册</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

CueAtlas 把课程、讲座和录屏整理成可搜索的本地知识库。打开一条结论就能回放对应片段，还能顺着链接找到另一位讲者的看法、失败记录和后续更正。

> [!IMPORTANT]
> 本项目为 **GPT 6.3 及更新的模型**设计。如果模型或宿主环境不支持**原生视频理解**，完整 Skill 可能无法正常使用。离线演示、本地检索和导出无需模型。

## 为什么进度条会冲过 100%？

打开在线演示，或下载 HTML 文件后用浏览器打开。点击 **播放 00:04–00:08**。在 `00:06.125` 这一帧，橙色标记已经到了 **110.0%**，青绿色标记才到 **92.5%**。整段演示只有 12 秒。

[![CueAtlas 阅读器中并排展示两条运动曲线、四秒回放和笔记证据](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/?lang=zh)

从 `overshoot` 点进 `back-test`，可以看到第一条曲线在 1,001 个采样点的测试中越过了上限。再看 `cubic-test`，换一条曲线就通过了同一项测试。另一份设计点评解释了为什么装饰动画可以有回弹，而进度指示器要守住边界。

## 在 Codex 中使用

把这句话发给 Codex。Skill 已自带所需的 Python 脚本。

```text
$skill-installer 请从这个仓库路径安装技能
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

下一轮给它一段视频和一个具体问题。

> 用 $cueatlas 研读 ./workshop 里的视频。两位讲者在哪些地方给出了不同的缓动建议？回放双方的原片，写清各自的适用条件，导出可搜索的知识库，并列出还没核实的地方。

## 先在命令行试一遍

演示只需要 **Python 3.11+** 和标准库，无需 API 密钥、模型权重或 FFmpeg。

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo --lang zh
python cue.py --root cueatlas-demo search "过冲"
python cue.py --root cueatlas-demo get back-test
```

打开 `cueatlas-demo/index.html`。同一目录还有 `notes.md` 和 `notes.json`。阅读器界面可在中英文间切换，笔记保留写作时的语言。

## 换成自己的视频

把示例路径替换成自己的文件。可用 FFmpeg 或 FFprobe 读取时长，也可以用 `--duration 秒数` 指定已知时长。没有字幕就省略 `--captions` 参数及其路径。

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export --lang zh
```

`ingest` 负责登记文件，首次检索时会为已有字幕建立索引。接下来由 Skill 或人工审阅者观看相关片段并撰写笔记。字幕覆盖、语音识别进度、引用区间和实际看过的区间分别统计。

[跟着样片写下第一条笔记 →](../../examples/README.md#write-your-own-note)

## 缺少工具时，Skill 会主动申请

比如某一帧的小数点会影响判断，Skill 会先检查原始画面和现有工具。仍看不清时，它会说明缺少什么能力、需要下载什么、哪些数据会离开本机，以及不用该工具时的替代办法。获准后先用小样本验证，等待期间继续处理其他片段。

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` 检查工具是否可用，`tools brief ID --lang zh` 为当前对话生成中文申请草稿。交接后仍能看到申请记录。登记申请不会安装软件、代发消息或授予权限。

## 本地文件与分享

知识库默认写入 `.cueatlas/`，原片留在原处。本地导出物可能含有路径、字幕和人名。`export --portable` 会去掉自动生成的媒体链接，保留文本，分享前请检查内容。用视频工具查看私人录制内容前，先确认宿主如何处理文件。

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [证据与实验](../../skills/cueatlas/references/evidence.md) · [断点续看](../../skills/cueatlas/references/review.md) · [可选工具](../../skills/cueatlas/references/tools.md) · [参与贡献](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
