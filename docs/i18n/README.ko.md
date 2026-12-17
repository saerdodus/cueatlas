<p align="center">
  <a href="../../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <strong>한국어</strong> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">답을 찾았다면, 근거가 된 장면을 바로 재생하세요.</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/"><strong>▶ 온라인 데모</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">HTML 다운로드</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">예시 노트</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">명령어 안내</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

CueAtlas는 튜토리얼, 강의, 화면 녹화를 검색 가능한 로컬 지식 베이스로 정리합니다. 노트에서 근거가 된 구간을 재생하고 다른 발표자의 견해, 실패한 실험, 이후의 정정 내용까지 따라갈 수 있습니다.

> [!IMPORTANT]
> **GPT 6.3 이상 모델**을 위해 설계했습니다. 모델이나 실행 환경이 **네이티브 동영상 이해**를 지원하지 않으면 전체 스킬이 정상적으로 작동하지 않을 수 있습니다. 데모, 로컬 검색, 내보내기에는 모델이 필요 없습니다.

## 표시가 왜 100%를 넘어갔을까요?

온라인 데모를 열거나 HTML 파일을 다운로드해 브라우저에서 여세요. **Play 00:04–00:08**을 누르세요. `00:06.125` 시점에 주황색 표시는 **110.0%**, 청록색 표시는 **92.5%**입니다. 영상 전체 길이는 12초입니다.

[![두 가지 움직임 곡선과 4초 재생 구간, 노트의 근거를 보여 주는 CueAtlas 화면](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/)

`overshoot`에서 `back-test`로 이동하면 1,001개 지점을 검사한 결과 첫 번째 곡선이 상한을 넘었음을 확인할 수 있습니다. `cubic-test`에서는 다른 곡선으로 같은 검사를 통과합니다. 별도의 디자인 리뷰에서는 장식용 애니메이션과 진행률 표시줄에 서로 다른 조건을 적용하는 이유를 설명합니다.

## Codex에서 사용하기

아래 내용을 Codex에 붙여 넣으세요. 필요한 Python 스크립트가 스킬에 포함되어 있습니다.

```text
$skill-installer 다음 경로에서 스킬을 설치해 주세요
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

다음 대화에서 녹화 파일과 구체적인 질문을 전달하세요.

> $cueatlas 로 ./workshop 폴더의 동영상을 검토해 줘. 두 강사가 이징에 대해 서로 다른 조언을 하는 장면을 각각 재생하고, 각 조언이 적용되는 조건을 기록해 줘. 검색 가능한 지식 베이스로 내보내고 아직 확인하지 못한 부분도 알려 줘.

## 명령줄에서 체험하기

데모에는 **Python 3.11+** 및 표준 라이브러리만 필요합니다. API 키, 모델 다운로드, FFmpeg는 필요 없습니다.

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo
python cue.py --root cueatlas-demo search "overshoot"
python cue.py --root cueatlas-demo get back-test
```

`cueatlas-demo/index.html`을 여세요. 같은 폴더에 `notes.md`와 `notes.json`도 있습니다. 화면 언어는 영어와 중국어 중에서 선택할 수 있으며 노트는 작성한 언어로 유지됩니다.

## 내 녹화 파일 가져오기

경로를 실제 파일로 바꾸세요. FFmpeg 또는 FFprobe로 길이를 읽거나 알고 있는 길이를 `--duration SECONDS`로 지정하세요. 자막이 없으면 `--captions`와 자막 경로를 생략하세요.

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export
```

`ingest`는 파일을 등록하고 첫 검색 시 제공된 자막을 색인합니다. 스킬이나 검토자가 해당 구간을 시청하고 노트를 작성합니다. 자막이 있는 구간, 음성 인식 처리 구간, 인용 구간, 실제 검토한 구간은 따로 기록합니다.

[예시 영상으로 첫 노트 작성하기 →](../../examples/README.md#write-your-own-note)

## 필요한 도구가 없을 때

작은 글자가 판단에 영향을 준다면 먼저 원본 프레임과 기존 도구를 확인합니다. 여전히 모호하면 필요한 기능만 요청하고 다운로드나 외부 데이터 전송 여부와 대안을 설명합니다. 승인을 받으면 샘플로 검증합니다. 기다리는 동안 다른 구간을 계속 검토할 수 있습니다.

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor`는 도구를 탐지하며 `tools brief ID`는 대화에 사용할 요청문 초안을 만듭니다. 인수인계 후에도 기록은 남습니다. 요청을 기록해도 소프트웨어가 설치되거나 메시지가 발송되거나 권한이 부여되지는 않습니다.

## 로컬 파일과 공유

기본 저장 위치는 `.cueatlas/`이며 원본은 이동하지 않습니다. 내보낸 파일에 경로, 자막, 이름이 들어갈 수 있습니다. `export --portable`은 자동 생성된 미디어 링크를 제거하고 텍스트는 남깁니다. 공유 전에 내용을 검토하고 비공개 녹화를 열기 전에 실행 환경의 데이터 처리 방식을 확인하세요.

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [근거와 실험](../../skills/cueatlas/references/evidence.md) · [검토 재개](../../skills/cueatlas/references/review.md) · [선택 도구](../../skills/cueatlas/references/tools.md) · [기여 안내](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
