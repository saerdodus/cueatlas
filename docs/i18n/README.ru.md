<p align="center">
  <a href="../../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <strong>Русский</strong>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">Найдите ответ и пересмотрите фрагмент, который его подтверждает.</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/"><strong>▶ Открыть демо</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">Скачать HTML</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">Заметки</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">Команды</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

CueAtlas превращает уроки, лекции и записи экрана в локальную базу знаний с поиском. Из заметки можно воспроизвести нужный фрагмент, перейти к другому источнику, изучить неудачный опыт или найти исправление.

> [!IMPORTANT]
> Навык разработан для **GPT 6.3 и более новых моделей**. Если модель или приложение не поддерживает **нативное понимание видео**, навык может работать некорректно. Демоверсия, локальный поиск и экспорт работают без модели.

## Почему индикатор вышел за пределы 100 %?

Откройте демоверсию онлайн или скачайте HTML-файл и откройте его в браузере. Нажмите **Play 00:04–00:08**. На отметке `00:06.125` оранжевый индикатор показывает **110,0 %**, а бирюзовый — **92,5 %**. Всё видео длится 12 секунд.

[![Интерфейс CueAtlas с двумя кривыми движения, четырёхсекундным фрагментом и источниками заметки](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/)

Перейдите из `overshoot` в `back-test`. Проверка в 1 001 точке показывает, что первая кривая выходит за границу. В `cubic-test` другая кривая проходит ту же проверку. В отдельном разборе дизайна объясняют, почему требования к декоративной анимации и полосе прогресса различаются.

## Как использовать в Codex

Вставьте эту инструкцию в Codex. Скрипты Python входят в комплект навыка.

```text
$skill-installer Установи навык из
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

В следующем сообщении укажите запись и задайте вопрос.

> Изучи с помощью $cueatlas видео в ./workshop. В каких фрагментах два преподавателя дают разные советы о кривых плавности движения? Воспроизведи оба отрывка, укажи условия применимости каждого совета и экспортируй базу знаний с поиском. Отметь, что ещё предстоит проверить.

## Попробуйте командную строку

Для демонстрации достаточно **Python 3.11+** и стандартной библиотеки. Ключ API, загрузка модели и FFmpeg не требуются.

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo
python cue.py --root cueatlas-demo search "overshoot"
python cue.py --root cueatlas-demo get back-test
```

Откройте `cueatlas-demo/index.html`. В этой же папке находятся `notes.md` и `notes.json`. Интерфейс доступен на английском и китайском языках. Язык самих заметок сохраняется.

## Добавьте свою запись

Замените пути в примере на пути к своим файлам. FFmpeg или FFprobe определит длительность. Если она известна, задайте её через `--duration СЕКУНДЫ`. Если субтитров нет, опустите `--captions` и путь к ним.

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export
```

`ingest` регистрирует файл. При первом поиске создаётся индекс субтитров. Навык или человек просматривает нужные фрагменты и пишет заметки. Программа ведёт отдельный учёт субтитров, обработанного звука, цитат и просмотренных интервалов.

[Создайте первую заметку по видео из примера →](../../examples/README.md#write-your-own-note)

## Что произойдёт, если не хватает инструмента?

Если ответ зависит от мелкой надписи, навык сначала проверит исходный кадр и доступные средства. Если неясность останется, он запросит только нужную возможность, объяснит, что придётся скачать или передать, и предложит запасной вариант. После одобрения он проверит инструмент на небольшом примере. Пока идёт согласование, можно продолжать работу с другими фрагментами.

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` проверяет наличие инструментов. `tools brief ID` готовит текст запроса для текущего диалога. Журнал сохраняется при передаче работы. Запись в журнале не устанавливает программы, не отправляет сообщения и не выдаёт разрешений.

## Локальные файлы и публикация

Библиотека по умолчанию находится в `.cueatlas/`. Исходные файлы остаются на месте. Экспорт может содержать пути, субтитры и имена. `export --portable` убирает созданные ссылки на медиафайлы и сохраняет текст. Проверьте содержимое перед публикацией. Прежде чем открывать приватную запись, выясните, как приложение обрабатывает файлы.

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [Доказательства и тесты](../../skills/cueatlas/references/evidence.md) · [Продолжение проверки](../../skills/cueatlas/references/review.md) · [Дополнительные инструменты](../../skills/cueatlas/references/tools.md) · [Как внести вклад](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
