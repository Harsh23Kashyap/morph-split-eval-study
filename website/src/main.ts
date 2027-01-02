import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Side { eval_f1: number; new_test_f1: number; eval_unseen_rate: number; new_test_unseen_rate: number; reweighted_eval: number; raw_abs_error: number; reweighted_abs_error: number }
interface Draw { seed: number; new_test_n: number; random: Side; adversarial: Side; d: number }
interface Summary { n: number; n_dropped: number; mean_diff: number; ci95: [number, number]; margin: number; verdict: string }

const PREFS_KEY = "segsplit-bench";
const SLIP_CLAIMS = ["C1", "C2", "C3"];
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

const f4 = (x: number) => x.toFixed(4);
const f3 = (x: number) => x.toFixed(3);
const signed = (x: number) => (x < 0 ? "-" : "+") + Math.abs(x).toFixed(4);

let data: StudyData;
let draws: Draw[] = [];
let summary: Summary;
let selected = 0;
let compared = 1;
let playback: Playback | undefined;

function slipHtml(d: Draw): string {
  const a = d.adversarial, r = d.random;
  return `<p class="slip-seed">Seed <span class="fig" data-role="seed">${d.seed}</span>, <span class="fig">${d.new_test_n}</span> new-test words</p>
  <dl class="pair-list slip-list">
    <dt>New-test F1, adversarial split</dt><dd class="fig">${f4(a.new_test_f1)}</dd>
    <dt>Adversarial eval F1, reweighted</dt><dd class="fig accent">${f4(a.reweighted_eval)} <span class="miss">misses by ${f4(a.reweighted_abs_error)}</span></dd>
    <dt>Adversarial eval F1, raw</dt><dd class="fig">${f4(a.eval_f1)} <span class="miss">misses by ${f4(a.raw_abs_error)}</span></dd>
    <dt>New-test F1, random split</dt><dd class="fig">${f4(r.new_test_f1)}</dd>
    <dt>Random eval F1, the control</dt><dd class="fig">${f4(r.eval_f1)} <span class="miss">misses by ${f4(r.raw_abs_error)}</span></dd>
    <dt>Unseen-morpheme share, adversarial eval vs new test</dt><dd class="fig">${f3(a.eval_unseen_rate)} vs ${f3(a.new_test_unseen_rate)}</dd>
    <dt>Paired difference D</dt><dd class="fig">${signed(d.d)}</dd>
  </dl>`;
}

function differenceStrip(compact: boolean): SVGSVGElement {
  const w = compact ? 280 : 640;
  const h = 176, padX = 32, base = 96;
  const lo = Math.min(...draws.map((d) => d.d), summary.ci95[0]);
  const hi = Math.max(...draws.map((d) => d.d), summary.margin);
  const span = hi - lo;
  const x = (v: number) => padX + ((v - (lo - span * 0.05)) / (span * 1.1)) * (w - 2 * padX);
  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
  svg.setAttribute("role", "img");
  svg.classList.add(compact ? "compact" : "wide");
  svg.setAttribute("aria-label", `Strip of ${draws.length} paired differences; mean ${f4(summary.mean_diff)}, 95 percent interval ${f4(summary.ci95[0])} to ${f4(summary.ci95[1])}, margin ${summary.margin}`);
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const el = document.createElementNS(SVG, tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
    if (text) el.textContent = text;
    svg.appendChild(el);
    return el;
  };
  add("line", { x1: padX, x2: w - padX, y1: base, y2: base, class: "axis" });
  for (const t of [-0.04, -0.02, 0, 0.02, 0.04]) {
    if (t < lo - span * 0.05 || t > hi + span * 0.05) continue;
    add("line", { x1: x(t), x2: x(t), y1: base, y2: base + 6, class: "axis" });
    add("text", { x: x(t), y: base + 22, class: "tick" }, t === 0 ? "0" : t.toFixed(2));
  }
  add("line", { x1: x(0), x2: x(0), y1: 16, y2: base, class: "zero" });
  add("line", { x1: x(summary.margin), x2: x(summary.margin), y1: 16, y2: base, class: "margin" });
  add("text", { x: compact ? w - 8 : x(summary.margin) + 4, y: 26, class: compact ? "label end" : "label" }, `margin ${summary.margin}`);
  add("rect", { x: x(summary.ci95[0]), y: base + 32, width: x(summary.ci95[1]) - x(summary.ci95[0]), height: 4, class: "ci" });
  add("line", { x1: x(summary.mean_diff), x2: x(summary.mean_diff), y1: base + 28, y2: base + 40, class: "mean" });
  add("text", { x: compact ? w / 2 : x(summary.ci95[0]), y: base + 58, class: "label" }, `mean ${f4(summary.mean_diff)}, 95% interval`);
  draws.forEach((d, i) => {
    const sel = i === selected, cmp = i === compared;
    const top = sel ? 30 : cmp ? 44 : 56;
    const g = add("g", { class: sel ? "mark sel" : cmp ? "mark cmp" : "mark", "data-i": i });
    const stem = document.createElementNS(SVG, "line");
    stem.setAttribute("x1", String(x(d.d))); stem.setAttribute("x2", String(x(d.d)));
    stem.setAttribute("y1", String(top)); stem.setAttribute("y2", String(base));
    const foot = document.createElementNS(SVG, "line");
    foot.setAttribute("x1", String(x(d.d))); foot.setAttribute("x2", String(x(d.d) + 5));
    foot.setAttribute("y1", String(base)); foot.setAttribute("y2", String(base));
    g.append(stem, foot);
  });
  return svg;
}

function drawChart(): void {
  document.querySelector("#chart")!.replaceChildren(differenceStrip(false), differenceStrip(true));
}

function renderList(): void {
  const list = document.querySelector<HTMLElement>("#draw-list")!;
  list.replaceChildren(...draws.map((d, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.seed = String(d.seed);
    b.setAttribute("aria-pressed", String(i === selected));
    b.innerHTML = `<span>Seed <span class="fig">${d.seed}</span></span><span class="fig d">D ${signed(d.d)}</span>`;
    b.addEventListener("click", () => select(i));
    return b;
  }));
}

function renderCompare(): void {
  const sel = document.querySelector<HTMLSelectElement>("#compare")!;
  sel.replaceChildren(...draws.map((d, i) => {
    const o = document.createElement("option");
    o.value = String(d.seed);
    o.textContent = `Seed ${d.seed}`;
    o.selected = i === compared;
    return o;
  }));
}

function update(): void {
  const s = draws[selected], c = draws[compared];
  document.querySelector<HTMLElement>("#slip")!.innerHTML = slipHtml(s);
  document.querySelector<HTMLElement>("#slip-compare")!.innerHTML = slipHtml(c);
  document.querySelectorAll<HTMLButtonElement>("#draw-list button").forEach((b, i) => b.setAttribute("aria-pressed", String(i === selected)));
  const closer = (d: Draw) => (d.d < 0 ? "the reweighted estimate was closer" : "the random control was closer");
  document.querySelector<HTMLElement>("#compare-line")!.textContent =
    `Seed ${s.seed}: ${closer(s)} (D ${signed(s.d)}). Seed ${c.seed}: ${closer(c)} (D ${signed(c.d)}).`;
  drawChart();
  writePrefs(PREFS_KEY, { seed: s.seed, compare: c.seed });
}

function select(i: number): void { selected = i; update(); }

function render(): void {
  draws = data.draws as Draw[];
  summary = data.summary as Summary;
  const prefs = readPrefs(PREFS_KEY, { seed: draws[0].seed, compare: draws[1].seed });
  const idx = (seed: unknown, fallback: number) => { const i = draws.findIndex((d) => d.seed === seed); return i >= 0 ? i : fallback; };
  selected = idx(prefs.seed, 0);
  compared = idx(prefs.compare, 1);
  document.querySelector<HTMLElement>("#saved-slip")!.innerHTML = slipHtml(draws[0]);
  renderList();
  renderCompare();
  update();
}

function wire(): void {
  document.querySelector<HTMLSelectElement>("#compare")!.addEventListener("change", (e) => {
    const seed = Number((e.target as HTMLSelectElement).value);
    compared = Math.max(0, draws.findIndex((d) => d.seed === seed));
    update();
  });
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  playback = new Playback(draws.length, 600, (i) => select(i), (s) => {
    state.textContent = s;
    pause.disabled = s !== "playing";
  });
  pause.disabled = true;
  const syncMotion = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; state.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { if (selected >= draws.length - 1) playback!.jump(0); playback!.play(); });
  pause.addEventListener("click", () => playback!.pause());
  document.querySelector<HTMLButtonElement>("#export")!.addEventListener("click", () => {
    const d = draws[selected];
    downloadJson(`draw-slip-seed-${d.seed}.json`, { kind: "draw slip", draw: d, compare_seed: draws[compared].seed }, data, SLIP_CLAIMS);
  });
}

let wired = false;
const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    data = await loadData();
    if (!Array.isArray(data.draws) || data.draws.length < 2 || typeof data.summary !== "object") throw new Error("unexpected data shape");
    render();
    if (!wired) { wire(); wired = true; }
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
