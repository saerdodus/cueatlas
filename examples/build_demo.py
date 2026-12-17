"""Build the public, bilingual example using only the bundled synthetic sources."""

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "cueatlas" / "scripts"))

from cueatlas import demo, render  # noqa: E402

PUBLIC_STYLE = """
.repo-link{font-size:13px;font-weight:650;text-decoration:none;color:var(--ink)}
.repo-link:hover{text-decoration:underline}
@media(max-width: 520px){.bar-right .status{display:none}.bar-right{gap:12px}}
@media(max-width: 340px){.wordmark{font-size:18px}.bar-right{gap:8px}}
"""

# These are translations of the six fixed example notes only. Captions stay verbatim.
PUBLIC_SCRIPT = """
const motionScope = "仅限《运动研究》中的两条轨道。";
const testFields = {
  scope: "有固定上限的模拟进度指示器。",
  environment: "Python，归一化时间区间 [0, 1]，共 1,001 个采样点。",
  expected: "每个采样值都不超过 1.0。",
  limits: "离散采样可以检验数值，无法判断动画的观感。",
};
const translations = {
  timing: {
    title: "用时相同，为什么速度感不同？",
    text: "在 00:01，橙色标记已经走完轨道的 52.8%，匀速运动的标记只走了 22.2%。两者同时抵达终点。",
    scope: motionScope,
  },
  overshoot: {
    title: "为什么标记会冲过 100%？",
    text: "在 00:06.125，回弹缓出曲线的读数为 110.0%，三次缓出曲线为 92.5%。橙色标记越过参考线，再退回终点。",
    scope: motionScope,
  },
  bounded: {
    title: "让进度指示器留在轨道内",
    text: "最后一幕中，橙色轨道改用三次缓出。橙色标记始终留在边界内，青绿色标记则越过了参考线。",
    scope: motionScope,
  },
  context: {
    title: "什么时候允许多走一点？",
    text: "Inez 认为，装饰性标记可以稍微越过目标来吸引注意力。进度条需要准确显示进度，标记应始终留在轨道内。",
    scope: "设计点评只有带时间码的文字，无法核对其画面或声音。",
  },
  "back-test": {
    ...testFields,
    title: "失败案例 · 回弹缓出超过上限",
    text: "当 t = 0.580 时，采样值达到峰值 1.1000。",
    steps: ["设 k = 1.70158。", "每隔 0.001 计算一次 1 + (k+1)(t−1)³ + k(t−1)²。"],
  },
  "cubic-test": {
    ...testFields,
    title: "复测通过 · 改用三次缓出",
    text: "最大值为 1.0，所有采样点的读数均未回退。",
    steps: ["保持采样时间不变。", "在每个采样点计算 1 − (1 − t)³。"],
  },
};
const originals = new Map(notes.map(n => [n.id, {...n}]));
const params = new URLSearchParams(location.search);
if (params.get("lang") === "zh") language = "zh";
function translateExample() {
  const zh = language === "zh";
  for (const n of notes) {
    const original = originals.get(n.id);
    const localized = translations[n.id];
    if (!localized) continue;
    Object.assign(n, original, zh ? localized : {});
    index.set(n.id, keyFor(original) + " " + keyFor({...original, ...localized}));
  }
  document.title = zh ? "CueAtlas · 视频知识库示例" : "CueAtlas · Interactive video library";
  $("list").setAttribute("aria-label", t("notes"));
  translate();
  refresh();
  const active = $("list").querySelector("[aria-current=true]");
  if (active && matchMedia("(max-width:720px)").matches) {
    $("list").scrollLeft = active.offsetLeft - $("list").offsetLeft;
  }
}
$("language").onclick = () => {
  language = language === "en" ? "zh" : "en";
  try {
    const url = new URL(location.href);
    url.searchParams.set("lang", language);
    history.replaceState(null, "", url.href);
  } catch { /* Language changes also work in local file viewers. */ }
  translateExample();
};
translateExample();
"""


def build():
    with tempfile.TemporaryDirectory() as folder:
        lib = demo.populate(Path(folder))
        page = render.viewer(lib, mode="demo")
    page = page.replace("</style>", PUBLIC_STYLE + "</style>", 1)
    page = page.replace(
        '<div class="bar-right">',
        '<div class="bar-right"><a class="repo-link" '
        'href="https://github.com/saerdodus/cueatlas">GitHub ↗</a>',
        1,
    )
    page = page.replace("</body>", "<script>" + PUBLIC_SCRIPT + "</script>\n</body>", 1)
    if "file:///" in page or page.count("data:video/mp4;base64,") != 1:
        raise ValueError("The showcase must contain only the public sample.")
    return page


if __name__ == "__main__":
    (ROOT / "docs" / "index.html").write_text(build(), encoding="utf-8", newline="\n")
