<p align="center">
  <a href="../../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.fr.md">Français</a> · <strong>Deutsch</strong> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">Finde die Antwort und spiele die entscheidende Szene noch einmal ab.</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/"><strong>▶ Live-Demo öffnen</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">HTML herunterladen</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">Beispielnotizen</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">Befehle</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

CueAtlas macht aus Tutorials, Vorträgen und Aufnahmen eine lokal durchsuchbare Wissensdatenbank. Spiele die zitierte Stelle direkt aus einer Notiz ab und folge den Verweisen zu einer zweiten Quelle, einem fehlgeschlagenen Test oder einer Korrektur.

> [!IMPORTANT]
> Entwickelt für **GPT 6.3 und neuere Modelle**. Ohne **natives Videoverständnis** im Modell oder in der Host-Anwendung funktioniert der Skill möglicherweise nur eingeschränkt. Demo, lokale Suche und Export kommen ohne Modell aus.

## Warum läuft die Markierung über 100 % hinaus?

Öffne die Online-Demo oder lade die HTML-Datei herunter und öffne sie im Browser. Wähle **Play 00:04–00:08**. Bei `00:06.125` steht die orangefarbene Markierung bei **110,0 %**, die türkise bei **92,5 %**. Der ganze Film dauert 12 Sekunden.

[![CueAtlas mit zwei Bewegungskurven, einem viersekündigen Ausschnitt und den Belegen für eine Notiz](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/)

Folge dem Link von `overshoot` zu `back-test`. Der Test an 1.001 Messpunkten zeigt, dass die erste Kurve die Grenze überschreitet. Unter `cubic-test` besteht eine andere Kurve denselben Test. Eine Designkritik erklärt, warum für ein Zierelement andere Grenzen gelten als für einen Fortschrittsbalken.

## In Codex verwenden

Füge diese Anweisung in Codex ein. Der Skill bringt seine Python-Skripte mit.

```text
$skill-installer Installiere den Skill aus
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

Gib in der nächsten Nachricht eine Aufnahme und deine Frage an.

> Untersuche mit $cueatlas die Videos in ./workshop. An welchen Stellen empfehlen die beiden Vortragenden unterschiedliche Beschleunigungskurven? Spiele beide Ausschnitte ab, halte die jeweiligen Voraussetzungen fest und exportiere eine durchsuchbare Wissensdatenbank. Nenne offene Fragen.

## Die Kommandozeile ausprobieren

Für die Demo reichen **Python 3.11+** und die Standardbibliothek. Du brauchst weder einen API-Schlüssel noch einen Modell-Download oder FFmpeg.

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo
python cue.py --root cueatlas-demo search "overshoot"
python cue.py --root cueatlas-demo get back-test
```

Öffne `cueatlas-demo/index.html`. Im selben Ordner liegen `notes.md` und `notes.json`. Die Bedienoberfläche ist auf Englisch und Chinesisch verfügbar. Die Notizen behalten ihre ursprüngliche Sprache.

## Eigene Aufnahmen verwenden

Ersetze die Pfade durch deine Dateien. FFmpeg oder FFprobe ermitteln die Dauer. Ist sie bekannt, kannst du sie mit `--duration SEKUNDEN` angeben. Lasse `--captions` samt Pfad weg, wenn keine Untertitel vorliegen.

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export
```

`ingest` registriert die Datei. Die erste Suche erstellt den Untertitelindex. Der Skill oder eine Person prüft die relevanten Szenen und schreibt die Notizen. Untertitel, verarbeitetes Audio, Zitate und tatsächlich geprüfte Abschnitte werden getrennt erfasst.

[Schreibe deine erste Notiz zum Beispielfilm →](../../examples/README.md#write-your-own-note)

## Was passiert, wenn ein Werkzeug fehlt?

Ist eine kleine Beschriftung entscheidend, prüft der Skill zunächst das Originalbild und die vorhandenen Werkzeuge. Bleibt der Wert unklar, bittet er gezielt um die fehlende Funktion, erläutert Downloads oder Datenübertragungen und nennt eine Alternative. Nach der Freigabe prüft er das Ergebnis an einer Stichprobe. Andere Abschnitte können in der Zwischenzeit bearbeitet werden.

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` prüft, welche Werkzeuge vorhanden sind. `tools brief ID` entwirft eine Anfrage für das laufende Gespräch. Das Protokoll bleibt bei einer Übergabe erhalten. Ein Eintrag installiert keine Software, verschickt keine Nachricht und erteilt keine Berechtigung.

## Lokale Dateien und Weitergabe

Standardmäßig liegt die Bibliothek in `.cueatlas/`. Die Originale bleiben an ihrem Ort. Exporte können Pfade, Untertitel und Namen enthalten. `export --portable` entfernt die erzeugten Medienlinks und behält den Text. Prüfe den Inhalt vor der Weitergabe und kläre vor dem Öffnen privater Aufnahmen, wie die Host-Anwendung Daten verarbeitet.

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [Belege und Tests](../../skills/cueatlas/references/evidence.md) · [Prüfung fortsetzen](../../skills/cueatlas/references/review.md) · [Optionale Werkzeuge](../../skills/cueatlas/references/tools.md) · [Mitwirken](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
