<p align="center">
  <a href="../../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <strong>日本語</strong> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">答えを見つけたら、根拠になった数秒を再生。</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/"><strong>▶ デモを開く</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">HTML を保存</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">ノートの見本</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">コマンド一覧</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

CueAtlas はチュートリアルや講義、画面録画を検索できるローカルの知識ベースにまとめます。ノートから該当箇所を再生し、別の講師の見解や失敗した実験、後から加わった訂正もたどれます。

> [!IMPORTANT]
> **GPT 6.3 以降のモデル**向けに設計しています。モデルや実行環境が**ネイティブの動画理解**に対応していない場合、スキルの一部が正常に動作しないことがあります。デモ、ローカル検索、書き出しにはモデルは不要です。

## なぜマーカーは 100% を超えたのか？

オンラインデモを開くか、HTML をダウンロードしてブラウザーで開きます。**Play 00:04–00:08** を押してください。`00:06.125` でオレンジのマーカーは **110.0%**、青緑は **92.5%** を示します。動画全体はわずか 12 秒です。

[![2 本の曲線と 4 秒間の再生範囲、ノートの根拠が並ぶ CueAtlas の画面](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/)

`overshoot` から `back-test` に進むと、1,001 点を調べたテストで最初の曲線が上限を超えたことがわかります。`cubic-test` では別の曲線が同じテストに合格します。デザイン講評では、装飾と進捗バーで条件が異なる理由を説明しています。

## Codex で使う

次の文を Codex に貼り付けます。Python スクリプトはスキルに同梱されています。

```text
$skill-installer 次のスキルをインストールしてください
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

次のターンで、録画と調べたいことを伝えます。

> $cueatlas で ./workshop の動画を調べてください。イージングについて 2 人の講師の意見が分かれる箇所を再生し、それぞれの前提条件を記録してください。検索できる知識ベースに書き出し、未確認の点も挙げてください。

## コマンドラインで試す

デモに必要なのは **Python 3.11+** と標準ライブラリだけです。API キー、モデルのダウンロード、FFmpeg は不要です。

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo
python cue.py --root cueatlas-demo search "overshoot"
python cue.py --root cueatlas-demo get back-test
```

`cueatlas-demo/index.html` を開きます。同じフォルダーに `notes.md` と `notes.json` もあります。画面は英語と中国語を切り替えられ、ノートは元の言語のまま残ります。

## 自分の録画を使う

パスを手元のファイルに置き換えます。長さは FFmpeg か FFprobe で取得するか、既知の秒数を `--duration SECONDS` で指定します。字幕がなければ `--captions` とそのパスを省略します。

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export
```

`ingest` はファイルを登録し、最初の検索時に字幕の索引を作ります。該当する映像を確認してノートを書くのはスキルまたはレビュー担当者です。字幕、音声認識、引用、実際に確認した範囲は別々に記録されます。

[サンプル動画で最初のノートを書く →](../../examples/README.md#write-your-own-note)

## 必要なツールがないとき

小さな数値が判断を左右する場合、まず元のフレームと手元のツールを確認します。それでも判別できなければ、必要な機能に絞って利用を申請し、ダウンロードや外部へのデータ送信、代替案を説明します。承認後は短いサンプルで動作を確認します。回答を待つ間も他の箇所を調べられます。

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` で利用環境を確認し、`tools brief ID` で会話用の依頼文を作成します。申請記録は引き継げます。記録しただけでインストール、メッセージの送信、権限の付与が行われることはありません。

## ローカルファイルと共有

保存先は既定で `.cueatlas/` です。元の録画は移動しません。出力にはパス、字幕、名前が含まれる場合があります。`export --portable` は自動生成されたメディアリンクを除き、テキストを残します。共有前に内容を確認し、非公開の録画を開く前にホスト側のデータの扱いを確かめてください。

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [根拠と実験](../../skills/cueatlas/references/evidence.md) · [レビューの再開](../../skills/cueatlas/references/review.md) · [追加ツール](../../skills/cueatlas/references/tools.md) · [貢献ガイド](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
