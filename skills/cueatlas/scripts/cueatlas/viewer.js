"use strict";
const db = JSON.parse(document.getElementById("library").textContent);
const $ = (id) => document.getElementById(id);
const words = {
  library: ["Library", "知识库"],
  notes: ["Notes", "条笔记"],
  sources: ["sources", "个来源"],
  results: ["Results", "检索结果"],
  demo: ["Sample library", "示例库"],
  local: ["Local library", "本地知识库"],
  portable: ["Portable copy", "便携副本"],
  reset: ["Reset", "重置"],
  search: ["Search notes, tags, speakers…", "搜索笔记、标签、讲者…"],
  all: ["All notes", "全部笔记"],
  lesson: ["Lesson", "知识点"],
  experiment: ["Experiment", "实验"],
  failure: ["Failure", "失败案例"],
  alltags: ["All tags", "全部标签"],
  allsources: ["All sources", "全部来源"],
  allby: ["All speakers", "全部讲者"],
  raw: ["Raw cues", "原始字幕"],
  noresults: [
    "No matches. Try another phrase or reset the filters.",
    "没有匹配结果。试试其他关键词或重置筛选。",
  ],
  empty: [
    "No notes yet. Select Raw cues to browse captions, or add a note and export again.",
    "暂无笔记。选择“原始字幕”查看字幕，或添加笔记后重新导出。",
  ],
  clip: ["Play", "播放"],
  cache: ["Play cached clip", "缓存片段"],
  file: ["Choose local media", "选择本地媒体"],
  original: ["Original", "原片"],
  source: ["Source", "来源"],
  basis: ["Evidence", "证据"],
  time: ["Time", "时间"],
  choose: [
    "Select the matching media file for this session. Check its hash before relying on it.",
    "本次会话可手动选择原始文件。引用前请核对文件摘要。",
  ],
  playback: [
    "Playback unavailable. Choose a compatible file or open the source in a local player.",
    "无法播放。请选择兼容文件或使用本地播放器。",
  ],
  wrong: [
    "Duration differs from the registered source. Check the revision.",
    "时长与登记的来源不一致，请核对版本。",
  ],
  attached: ["Temporary file selected. Its hash has not been verified.", "已选择临时文件，尚未验证摘要。"],
  related: ["Related notes", "关联笔记"],
  scope: ["Scope", "适用范围"],
  limits: ["Limits", "限制"],
  environment: ["Environment", "环境"],
  expected: ["Expected", "预期"],
  page: ["Page", "页码"],
  caption: ["Captions only", "仅字幕"],
  visual: ["Visual evidence", "画面依据"],
  audio: ["Audio", "音频"],
  audiovisual: ["Audio + video", "声画复核"],
  document: ["Document", "文档"],
  inference: ["Inference", "推断"],
  "cross-check": ["Cross-check", "多源对照"],
  passed: ["Passed", "通过"],
  failed: ["Failed", "失败"],
  inconclusive: ["Inconclusive", "未定"],
  location: ["Location", "位置"],
  version: ["Version", "版本"],
  date: ["Recorded", "录制日期"],
  transcript: ["Timed text", "时间轴文本"],
  rawlabel: ["Unreviewed cues", "未复核字幕"],
  ref: ["Source details", "来源详情"],
  relatedby: ["Related", "关联"],
  test: ["Test steps", "测试步骤"],
  back: ["Referenced by", "被引用"],
  supports: ["supports", "支持"],
  compares: ["compares", "对照"],
  corrects: ["corrects", "更正"],
  retests: ["retests", "复测"],
  contradicts: ["contradicts", "冲突"],
  qualifies: ["qualifies", "限定条件"],
  section: ["Reference", "引用"],
  collection: ["Series", "系列"],
};
let language = db.language === "zh" ? "zh" : "en";
const t = (key) => words[key]?.[language === "en" ? 0 : 1] || key;
const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
};
const btn = (text, cls, click) => {
  const b = el("button", cls, text);
  b.type = "button";
  b.onclick = click;
  return b;
};
const join = (parts) => parts.filter(Boolean).join("  ·  ");
const normalize = (s) => String(s).normalize("NFKC").toLowerCase();
const two = (v) => String(v).padStart(2, "0");
const time = (v) => {
  const m = Math.round(v * 1000),
    s = Math.floor(m / 1000),
    h = Math.floor(s / 3600);
  return (
    (h ? two(h) + ":" : "") +
    two(Math.floor(s / 60) % 60) +
    ":" +
    two(s % 60) +
    (m % 1000
      ? "." +
        String(m % 1000)
          .padStart(3, "0")
          .replace(/0+$/, "")
      : "")
  );
};
const where = (r) =>
  r.start != null
    ? time(r.start) + "–" + time(r.end)
    : r.page
      ? t("page") + " " + r.page
      : r.member || r.locator;
const ids = Object.keys(db.sources),
  notes = db.notes;
const raw = ids.flatMap((sid) =>
  db.sources[sid].cues.map((c, i) => ({
    id: "cue:" + sid + ":" + i,
    kind: "raw",
    title: c.text,
    text: c.text,
    basis: c.track === "asr" ? "ASR" : "caption",
    evidence: [{ source: sid, start: c.start, end: c.end }],
    speaker: c.speaker,
  })),
);
const tags = [...new Set(notes.flatMap((n) => n.tags || []))].sort();
const speakers = [...new Set(ids.map((id) => db.sources[id].by).filter(Boolean))].sort();
const keyFor = (n) =>
  normalize(
    [
      n.id,
      n.title,
      n.text,
      n.scope,
      n.environment,
      n.expected,
      n.limits,
      ...(n.steps || []),
      ...(n.tags || []),
      ...(n.aliases || []),
      ...n.evidence.flatMap((r) => {
        const s = db.sources[r.source];
        return [s.id, s.title, s.by, s.series, s.version, s.recorded, where(r)];
      }),
    ].join("\n"),
  );
const index = new Map([...notes, ...raw].map((n) => [n.id, keyFor(n)]));
const files = new Map();
let selected = location.hash.slice(1) || (db.mode === "demo" ? "overshoot" : ""),
  refIndex = 0,
  activePlayer = null;
function options(id, values) {
  const field = $(id),
    value = field.value;
  field.replaceChildren(...values.map(([key, label]) => new Option(label, key)));
  if (values.some((p) => p[0] === value)) field.value = value;
  field.setAttribute("aria-label", values[0][1]);
}
function translate() {
  document.documentElement.lang = language === "en" ? "en" : "zh-CN";
  $("language").textContent = language === "en" ? "中文" : "English";
  $("heading").textContent = t("library");
  $("mode").textContent = t(db.mode);
  $("reset").textContent = t("reset");
  $("q").placeholder = t("search");
  $("q").setAttribute("aria-label", t("search"));
  $("count").textContent =
    notes.length + " " + t("notes").toLowerCase() + " · " + ids.length + " " + t("sources");
  options("type", [["", t("all")], ...["lesson", "experiment", "failure", "raw"].map((k) => [k, t(k)])]);
  options("topic", [["", t("alltags")], ...tags.map((k) => [k, k])]);
  options("source", [["", t("allsources")], ...ids.map((id) => [id, db.sources[id].title])]);
  options("speaker", [["", t("allby")], ...speakers.map((k) => [k, k])]);
}
function clear() {
  for (const id of ["q", "type", "topic", "source", "speaker"]) $(id).value = "";
  refIndex = 0;
}
function go(id, reset = false) {
  if (reset) clear();
  selected = id;
  refIndex = 0;
  refresh();
  const active = $("list").querySelector("[aria-current=true]");
  if (active) active.scrollIntoView({ block: "nearest", inline: "nearest" });
  if (matchMedia("(max-width:720px)").matches) $("detail").scrollIntoView({ block: "start" });
}
function refresh() {
  const type = $("type").value,
    topic = $("topic").value,
    by = $("speaker").value,
    sid = $("source").value;
  const terms = normalize($("q").value.trim()).split(/\s+/).filter(Boolean);
  $("topic").disabled = type === "raw";
  const hits = (type === "raw" ? raw : notes).filter(
    (n) =>
      (!type || n.kind === type) &&
      (!topic || type === "raw" || n.tags?.includes(topic)) &&
      n.evidence.some((r) => (!sid || sid === r.source) && (!by || db.sources[r.source].by === by)) &&
      terms.every((w) => index.get(n.id).includes(w)),
  );
  let focus = hits.find((n) => n.id === selected);
  if (!focus) {
    focus = hits[0];
    refIndex = 0;
  }
  selected = focus?.id || "";
  $("results").textContent = t("results") + "  ·  " + hits.length;
  const container = $("list");
  container.replaceChildren();
  if (!hits.length) container.append(el("p", "empty", t(!notes.length && !type ? "empty" : "noresults")));
  // Render long transcripts in pages and keep the selected cue reachable.
  const perPage = 120;
  const page = Math.max(0, Math.floor(hits.indexOf(focus) / perPage));
  const pageJump = (start, end) => {
    const text = String(start + 1) + " — " + end;
    return btn(text, "entry", () => go(hits[start].id));
  };
  if (page) container.append(pageJump((page - 1) * perPage, page * perPage));
  for (const n of hits.slice(page * perPage, (page + 1) * perPage)) {
    const row = btn("", "entry", () => go(n.id)),
      first = n.evidence[0],
      src = db.sources[first.source];
    row.setAttribute("aria-current", String(n.id === selected));
    row.append(el("b", "", n.title));
    const meta = el("span", "sub");
    meta.append(
      el("i", "pip " + n.kind),
      el("span", "", join([t(n.kind), n.speaker || src.by || src.title])),
    );
    if (first.start != null) meta.append(el("time", "", time(first.start)));
    row.append(meta);
    container.append(row);
  }
  if ((page + 1) * perPage < hits.length)
    container.append(pageJump((page + 1) * perPage, Math.min(hits.length, (page + 2) * perPage)));
  if (activePlayer) {
    activePlayer.pause();
    activePlayer.removeAttribute("src");
    activePlayer.load();
    activePlayer = null;
  }
  const panel = el("div", "panel");
  $("detail").replaceChildren(panel);
  if (!focus) {
    panel.append(el("p", "empty", t(!notes.length && !type ? "empty" : "noresults")));
    return;
  }
  if (focus.kind !== "raw") {
    try {
      history.replaceState(null, "", "#" + selected);
    } catch {
      /* Some file viewers disable history. */
    }
  }
  detail(panel, focus);
}
function field(label, value) {
  const p = el("p", "context");
  p.append(el("strong", "", label), document.createTextNode(value));
  return p;
}
function player(panel, src, ref) {
  const stage = el("div", "stage"),
    node = el(src.kind === "video" ? "video" : "audio");
  const controls = el("div", "toolbar"),
    notice = el("p", "notice");
  node.controls = true;
  node.playsInline = true;
  node.preload = "metadata";
  activePlayer = node;
  stage.append(node);
  panel.append(stage, controls, notice);
  let offset = 0,
    stop = null,
    activeUrl = "";
  function load(url, base = 0, play = false) {
    if (!url) {
      stage.hidden = true;
      notice.textContent = t("choose");
      return;
    }
    stage.hidden = false;
    notice.textContent = "";
    node.pause();
    stop = null;
    offset = base;
    const start = ref.start - offset,
      frame = (ref.frames?.[0] ?? ref.start) - offset;
    const ready = () => {
      if (!node.isConnected) return;
      if (
        files.get(src.id) === url &&
        Number.isFinite(node.duration) &&
        Math.abs(node.duration - src.duration) > 0.35
      ) {
        notice.textContent = t("wrong");
        node.pause();
        return;
      }
      if (files.get(src.id) === url) notice.textContent = t("attached");
      node.currentTime = play ? start : Math.max(0, frame);
      if (play) {
        stop = ref.end - offset;
        node.play().catch(() => {
          if (node.isConnected) notice.textContent = t("playback");
        });
      }
    };
    if (activeUrl === url && node.readyState > 0) ready();
    else {
      node.onloadedmetadata = ready;
      node.onerror = () => {
        if (node.isConnected && node.hasAttribute("src")) notice.textContent = t("playback");
      };
      node.src = url;
      activeUrl = url;
    }
  }
  function checkEnd() {
    if (stop !== null && node.currentTime >= stop) {
      node.pause();
      node.currentTime = Math.max(0, stop - 0.001);
      stop = null;
    }
  }
  function watch() {
    if (node.paused || !node.isConnected) return;
    checkEnd();
    if (stop !== null) requestAnimationFrame(watch);
  }
  node.addEventListener("playing", watch);
  node.addEventListener("timeupdate", checkEnd);
  const current = () => files.get(src.id) || src.url;
  const play = btn("▶  " + t("clip"), "action", () => {
    if (current()) load(current(), 0, true);
    else if (ref.cache) load(ref.cache.url, ref.cache.offset, true);
    else picker.click();
  });
  play.append(el("time", "", where(ref)));
  controls.append(play);
  if (ref.cache)
    controls.append(btn(t("cache"), "secondary", () => load(ref.cache.url, ref.cache.offset, true)));
  const picker = el("input", "hidden");
  picker.type = "file";
  picker.accept = src.kind + "/*";
  picker.onchange = () => {
    const file = picker.files[0];
    if (!file) return;
    const old = files.get(src.id);
    if (old) URL.revokeObjectURL(old);
    files.set(src.id, URL.createObjectURL(file));
    load(current());
  };
  if (db.mode !== "demo")
    controls.append(
      btn(t("file"), "plain", () => picker.click()),
      picker,
    );
  if (current()) load(current());
  else if (ref.cache) load(ref.cache.url, ref.cache.offset);
  else load(null);
}
function detail(panel, n) {
  const ref = n.evidence[refIndex] || n.evidence[0],
    src = db.sources[ref.source];
  const line = el("div", "eyebrow");
  line.append(el("i", "pip " + n.kind), document.createTextNode(join([t(n.kind), t(n.basis || n.result)])));
  panel.append(
    line,
    el("h2", "", n.title),
    el("p", "metadata", join([src.title, n.speaker || src.by, src.version, src.recorded])),
  );
  if (n.evidence.length > 1) {
    const select = el("div", "row metadata");
    n.evidence.forEach((r, i) => {
      const b = btn(where(r), "secondary", () => {
        refIndex = i;
        refresh();
      });
      b.setAttribute("aria-pressed", String(refIndex === i));
      select.append(b);
    });
    panel.append(select);
  }
  if (["video", "audio"].includes(src.kind)) player(panel, src, ref);
  else panel.append(field(t("location"), where(ref)));
  if (n.kind !== "raw") panel.append(el("p", "summary", n.text));
  for (const k of ["scope", "environment", "expected", "limits"]) if (n[k]) panel.append(field(t(k), n[k]));
  if (n.steps) {
    const steps = el("ol", "context");
    for (const step of n.steps) steps.append(el("li", "", step));
    panel.append(el("h3", "", t("test")), steps);
  }
  if (n.tags?.length) {
    const chips = el("div", "row chips");
    for (const tag of n.tags)
      chips.append(
        btn("# " + tag, "chip", () => {
          clear();
          $("topic").value = tag;
          refresh();
        }),
      );
    panel.append(chips);
  }
  const cues = src.cues.filter((c) => c.start < ref.end && c.end > ref.start);
  if (src.kind === "transcript" && cues.length)
    for (const cue of cues) {
      const block = el("div", "cue");
      block.append(el("time", "", where(cue)), document.createTextNode(cue.text));
      panel.append(block);
    }
  const more = el("details");
  more.append(el("summary", "", t("ref")));
  for (const [label, value] of [
    ["ID", n.id],
    [t("source"), src.id],
    [t("collection"), src.series],
    [t("location"), where(ref)],
    ["SHA-256", src.sha256],
  ])
    if (value) more.append(field(label, value));
  if (cues.length && src.kind !== "transcript") {
    more.append(el("h3", "", t("rawlabel")));
    for (const cue of cues) {
      const block = el("div", "cue");
      block.append(el("time", "", where(cue)), document.createTextNode(cue.text));
      more.append(block);
    }
  }
  panel.append(more);
  const linked = notes.filter((d) => n.related?.includes(d.id) || d.related?.includes(n.id));
  if (linked.length) {
    const box = el("section", "linked");
    box.append(el("h3", "", t("related")));
    for (const other of linked) {
      const b = btn(other.title, "link", () => go(other.id, true));
      const incoming = other.related?.includes(n.id);
      const relation = t((incoming ? other : n).relation || "relatedby");
      b.append(el("span", "", (incoming ? "← " : "→ ") + relation + " · " + t(other.kind) + " ↗"));
      box.append(b);
    }
    panel.append(box);
  }
}
$("language").onclick = () => {
  language = language === "en" ? "zh" : "en";
  translate();
  refresh();
};
$("reset").onclick = () => {
  clear();
  refresh();
};
$("q").oninput = () => {
  refIndex = 0;
  refresh();
};
for (const id of ["type", "topic", "source", "speaker"])
  $(id).onchange = () => {
    refIndex = 0;
    refresh();
  };
document.addEventListener("keydown", (e) => {
  if (
    !e.metaKey &&
    !e.ctrlKey &&
    !e.altKey &&
    e.key === "/" &&
    !["INPUT", "SELECT"].includes(document.activeElement.tagName)
  ) {
    e.preventDefault();
    $("q").focus();
  }
});
translate();
if (!notes.length && raw.length) $("type").value = "raw";
refresh();
if (matchMedia("(max-width:720px)").matches) {
  const current = $("list").querySelector("[aria-current=true]");
  if (current) $("list").scrollLeft = current.offsetLeft - $("list").offsetLeft;
}
