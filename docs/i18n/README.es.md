<p align="center">
  <a href="../../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <strong>Español</strong> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="../../docs/assets/cover.webp" alt="CueAtlas" width="100%">
</p>

<h3 align="center">Encuentra la respuesta y reproduce el momento que la demuestra.</h3>

<p align="center">
  <a href="https://saerdodus.github.io/cueatlas/"><strong>▶ Probar la demo</strong></a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/CueAtlas-demo.html">Descargar HTML</a> &nbsp;·&nbsp; <a href="https://github.com/saerdodus/cueatlas/releases/latest/download/cueatlas-skill.zip">Skill ZIP</a> &nbsp;·&nbsp; <a href="../../examples/notes.md">Ver notas</a> &nbsp;·&nbsp; <a href="../../skills/cueatlas/references/commands.md">Comandos</a> &nbsp;·&nbsp; <a href="../../LICENSE">MIT</a>
</p>

CueAtlas convierte tutoriales, clases y grabaciones en una base de conocimiento local con buscador. Abre el fragmento citado en una nota y sigue los enlaces hasta otra fuente, una prueba fallida o una corrección.

> [!IMPORTANT]
> Diseñado para **GPT 6.3 y modelos posteriores**. Si el modelo o la aplicación no admite **comprensión nativa de vídeo**, es posible que la skill no funcione correctamente. La demo, la búsqueda local y la exportación funcionan sin modelo.

## ¿Por qué superó el marcador el 100 %?

Abre la demo en línea o descarga el HTML y ábrelo en el navegador. Pulsa **Play 00:04–00:08**. En `00:06.125` el marcador naranja indica **110,0 %** y el verde azulado **92,5 %**. El vídeo completo dura 12 segundos.

[![Lector de CueAtlas con dos curvas de movimiento, un fragmento de cuatro segundos y las fuentes de la nota](../../docs/assets/library.jpg)](https://saerdodus.github.io/cueatlas/)

Sigue el enlace de `overshoot` a `back-test`. La primera curva rebasa el límite en una prueba de 1001 puntos. En `cubic-test` otra curva supera la misma prueba. La crítica de diseño explica por qué un adorno animado y una barra de progreso tienen restricciones distintas.

## Usar en Codex

Pega esta instrucción en Codex. La skill incluye sus propios scripts de Python.

```text
$skill-installer Instala la skill desde
https://github.com/saerdodus/cueatlas/tree/main/skills/cueatlas
```

En el siguiente turno, indica dónde está la grabación y qué quieres averiguar.

> Usa $cueatlas para estudiar los vídeos de ./workshop. ¿En qué momentos discrepan los dos ponentes sobre las curvas de aceleración? Reproduce ambos fragmentos, anota cuándo se aplica cada consejo y exporta una base de conocimiento con buscador. Indica qué falta por verificar.

## Probar la línea de comandos

La demo solo necesita **Python 3.11+** y la biblioteca estándar. Puedes probarla sin clave de API, sin descargar modelos y sin FFmpeg.

```sh
git clone https://github.com/saerdodus/cueatlas.git
cd cueatlas
python cue.py demo
python cue.py --root cueatlas-demo search "overshoot"
python cue.py --root cueatlas-demo get back-test
```

Abre `cueatlas-demo/index.html`. En la misma carpeta encontrarás `notes.md` y `notes.json`. Los controles están disponibles en inglés y chino. Las notas conservan su idioma original.

## Usar tus propias grabaciones

Sustituye las rutas por las de tus archivos. Usa FFmpeg o FFprobe para leer la duración, o indícala con `--duration SEGUNDOS`. Si no tienes subtítulos, omite `--captions` y su ruta.

```sh
python cue.py ingest workshop.mp4 --id workshop --captions workshop.vtt
python cue.py search --raw "easing" --source workshop
python cue.py progress workshop
python cue.py export
```

`ingest` registra el archivo y los subtítulos se indexan en la primera búsqueda. La skill o una persona revisa los fragmentos y escribe las notas. El programa distingue entre subtítulos disponibles, audio procesado, intervalos citados y partes revisadas.

[Escribe tu primera nota con el vídeo de ejemplo →](../../examples/README.md#write-your-own-note)

## ¿Qué ocurre si falta una herramienta?

Si una etiqueta pequeña cambia la respuesta, la skill comprueba primero el fotograma original y las herramientas disponibles. Si persiste la duda, pide solo la capacidad necesaria, explica las descargas o transferencias de datos y ofrece una alternativa. Tras obtener permiso, hace una prueba con una muestra. Mientras tanto puede revisar otras secciones.

```sh
python cue.py doctor native-video capture ocr
python cue.py tools list --pending
```

`doctor` detecta herramientas. `tools brief ID` prepara una solicitud para la conversación en curso. El registro se conserva al cambiar de revisor. Anotar una solicitud no instala programas, envía mensajes ni concede permisos.

## Archivos locales y uso compartido

La biblioteca se guarda en `.cueatlas/` y los originales permanecen en su sitio. Las exportaciones pueden incluir rutas, subtítulos y nombres. `export --portable` quita los enlaces multimedia generados y conserva el texto. Revisa el resultado antes de compartirlo. Comprueba cómo trata los datos la aplicación antes de abrir una grabación privada.

---

[SKILL.md](../../skills/cueatlas/SKILL.md) · [Evidencias y pruebas](../../skills/cueatlas/references/evidence.md) · [Reanudar la revisión](../../skills/cueatlas/references/review.md) · [Herramientas opcionales](../../skills/cueatlas/references/tools.md) · [Cómo contribuir](../../CONTRIBUTING.md) · [MIT © saerdodus](../../LICENSE)
