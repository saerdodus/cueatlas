<p align="center">
  <a href="../../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <strong>繁體中文</strong> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">找到答案，回放支持這個結論的那幾秒。</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/?lang=zh"><strong>▶ 線上體驗</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">下載離線版</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">範例筆記</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">指令手冊</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

CueAtlas 將教學影片、演講與螢幕錄影整理成可搜尋的本機知識庫。從一則筆記就能回到原始片段，也能沿著連結查看其他講者的觀點、失敗紀錄與後續修正。

> [!IMPORTANT]
> 本專案為 **GPT 6.3 及更新的模型**設計。若模型或執行環境不支援**原生影片理解**，完整的 Skill 可能無法正常運作。離線示範、本機搜尋與匯出皆無須模型。

## 進度條為什麼會超過 100%？

開啟線上示範，或用瀏覽器開啟下載的 HTML 檔。按下 **播放 00:04–00:08**。在 `00:06.125` 這一格，橘色標記已達 **110.0%**，藍綠色標記才到 **92.5%**。整段影片只有 12 秒。

[![CueAtlas 閱讀器顯示兩條運動曲線、四秒回放與筆記引用的證據](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/?lang=zh)

從 `overshoot` 前往 `back-test`，可看到第一條曲線在 1,001 個取樣點的測試中超出上限。再開啟 `cubic-test`，換一條曲線便通過相同的測試。另一份設計講評說明了裝飾動畫與進度指示器各有什麼限制。

## 在 Codex 中使用

將這段話貼到 Codex。Skill 已隨附所需的 Python 指令碼。

```text
$skill-installer 請從這個儲存庫路徑安裝技能
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

下一輪提供一段影片，提出你想釐清的問題。

> 用 $cueatlas 研讀 ./workshop 裡的影片。兩位講者對緩動效果的建議有何差異？回放雙方的原始片段，註明各自的適用條件，匯出可搜尋的知識庫，並列出尚未確認的部分。

## 試用命令列

示範只需要 **Python 3.11+** 與標準函式庫，無須 API 金鑰、模型權重或 FFmpeg。

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo --lang zh
python cue.py --root cueatlas-demo search "过冲"
python cue.py --root cueatlas-demo get back-test
```

開啟 `cueatlas-demo/index.html`。同一個資料夾還有 `notes.md` 和 `notes.json`。閱讀器介面可切換中英文，筆記會保留原本的語言。

## 匯入自己的錄影

請換成自己的檔案路徑。用 FFmpeg 或 FFprobe 讀取片長，或以 `--duration 秒數` 指定已知片長。沒有字幕時請省略 `--captions` 及其路徑。

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export --lang zh
```

`ingest` 會登錄檔案，第一次搜尋時再為已有的字幕建立索引。接著由 Skill 或審閱者觀看相關片段並撰寫筆記。系統會分開記錄字幕涵蓋範圍、語音辨識進度、引用區段與實際看過的區段。

[用範例影片撰寫第一則筆記 →](../../examples/README.md#write-your-own-note)

## 缺少工具時，Skill 會主動提出申請

如果畫面上的小數點會影響判斷，Skill 會先檢查原始影格和現有工具。仍然無法辨識時，它會說明需要的功能、下載項目、資料流向與替代方案。取得同意後，先用小樣本驗證，等候時繼續處理其他片段。

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` 檢查可用工具，`tools brief ID --lang zh` 會產生中文申請草稿。工作交接後仍可查看申請紀錄。登錄申請不會安裝軟體、代發訊息或授予權限。

## 本機檔案與分享

知識庫預設存放於 `.cueatlas/`，原始影片留在原處。匯出檔可能含有路徑、字幕與人名。`export --portable` 會移除自動產生的媒體連結，保留文字。分享前請檢查內容。用影片工具開啟私人錄影前，請先確認執行環境如何處理檔案。

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [證據與實驗](../../skills/cueatlas/references/evidence.md) · [接續審閱](../../skills/cueatlas/references/review.md) · [選用工具](../../skills/cueatlas/references/tools.md) · [參與貢獻](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
