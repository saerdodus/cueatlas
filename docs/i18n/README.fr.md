<p align="center">
  <a href="../../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português (Brasil)</a> · <strong>Français</strong> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">Trouvez la réponse et revoyez la scène qui la justifie.</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/"><strong>▶ Essayer la démo</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">Télécharger le HTML</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">Exemples</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">Commandes</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

CueAtlas transforme tutoriels, cours et enregistrements en une base de connaissances locale interrogeable. Depuis une note, rejouez le passage cité et suivez les liens vers une deuxième source, un essai infructueux ou une correction.

> [!IMPORTANT]
> Conçu pour **GPT 6.3 et les modèles plus récents**. Si le modèle ou l’application hôte ne prend pas en charge la **compréhension native de la vidéo**, la skill risque de mal fonctionner. La démo, la recherche locale et l’export fonctionnent sans modèle.

## Pourquoi le repère dépasse-t-il 100 % ?

Ouvrez la démo en ligne ou téléchargez le HTML pour l’ouvrir dans votre navigateur. Cliquez sur **Play 00:04–00:08**. À `00:06.125`, le repère orange indique **110,0 %** et le repère turquoise **92,5 %**. La vidéo entière dure 12 secondes.

[![Lecteur CueAtlas avec deux courbes de mouvement, un extrait de quatre secondes et les sources de la note](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/)

Passez de `overshoot` à `back-test`. Un test sur 1 001 points révèle que la première courbe franchit la limite. Dans `cubic-test`, une autre courbe réussit le même test. La critique de design explique pourquoi une animation décorative et une barre de progression obéissent à des contraintes différentes.

## Utiliser la skill dans Codex

Collez cette instruction dans Codex. Les scripts Python sont fournis avec la skill.

```text
$skill-installer Installe la skill depuis
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

Au tour suivant, indiquez l’enregistrement à étudier et posez votre question.

> Avec $cueatlas, étudie les vidéos de ./workshop. À quels moments les deux intervenants donnent-ils des conseils différents sur les courbes d’accélération ? Rejoue les deux extraits, précise les conditions de chaque recommandation et exporte une base de connaissances consultable. Signale ce qui reste à vérifier.

## Essayer la ligne de commande

La démo nécessite uniquement **Python 3.11+** et la bibliothèque standard. Vous pouvez l’essayer sans clé API, sans télécharger de modèle et sans FFmpeg.

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo
python cue.py --root cueatlas-demo search "overshoot"
python cue.py --root cueatlas-demo get back-test
```

Ouvrez `cueatlas-demo/index.html`. Le dossier contient aussi `notes.md` et `notes.json`. Les commandes du lecteur sont disponibles en anglais et en chinois. Les notes conservent leur langue d’origine.

## Utiliser vos enregistrements

Remplacez les chemins par ceux de vos fichiers. Utilisez FFmpeg ou FFprobe pour lire la durée, ou indiquez-la avec `--duration SECONDES`. En l’absence de sous-titres, omettez `--captions` et le chemin associé.

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export
```

`ingest` enregistre le fichier dans la bibliothèque. La première recherche indexe les sous-titres fournis. La skill ou une personne examine les passages pertinents et rédige les notes. La couverture des sous-titres, l’audio traité, les citations et les séquences visionnées sont comptabilisés séparément.

[Rédiger une première note avec la vidéo fournie →](../../examples/README.md#write-your-own-note)

## Que se passe-t-il quand un outil manque ?

Si un petit libellé change la réponse, la skill examine d’abord l’image d’origine et les outils disponibles. Si le doute persiste, elle demande la capacité nécessaire, précise les téléchargements ou transferts de données et propose une solution de repli. Après autorisation, elle teste l’outil sur un échantillon. Les autres passages peuvent être étudiés entre-temps.

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` détecte les outils. `tools brief ID` rédige une demande pour la conversation en cours. L’historique reste accessible lors du passage de relais. Consigner une demande ne déclenche aucune installation, aucun envoi ni aucune autorisation.

## Fichiers locaux et partage

La bibliothèque est créée dans `.cueatlas/` par défaut. Les originaux restent en place. Les exports peuvent contenir des chemins, des sous-titres et des noms. `export --portable` supprime les liens multimédias générés et conserve le texte. Relisez le résultat avant de le partager. Vérifiez comment l’application hôte traite les fichiers avant d’ouvrir une vidéo privée.

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [Sources et expériences](../../skills/cueatlas/references/evidence.md) · [Reprendre la lecture](../../skills/cueatlas/references/review.md) · [Outils facultatifs](../../skills/cueatlas/references/tools.md) · [Contribuer](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
