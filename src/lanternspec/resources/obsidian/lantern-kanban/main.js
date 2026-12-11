// Draws a `lantern-kanban` code block: the JSON that `lantern report` writes (report/views.py).
// Which stage a work is at and what its tasks are is decided there. This file only draws them, and reads nothing else
// in the vault and writes nothing: stages move by the skills and their approvals, tasks are checked off by /l-build.
// The one thing it keeps is how the done column is grouped, in Obsidian's local storage for this vault.
const { MarkdownRenderChild, Modal, Plugin } = require("obsidian");

const BEFORE = ["plan", "design", "tasks"]; // the stages shown under "not started"
const COLUMNS = [...BEFORE, "build", "done"];
const MS_PER_DAY = 86400000;
const DONE_ROWS = 4; // finished works shown at first; the rest folds into "n more" and into one summary line per period
const UNITS = ["day", "week", "month", "quarter", "year"]; // the periods the done column groups by, smallest first
const AUTO_UNITS = [[7, "day"], [31, "week"], [92, "month"], [365, "quarter"]]; // by days ago: the further back, the larger
const UNIT_KEY = "lantern-kanban-done-unit";
// labels a report written by an older lantern lacks: the plugin can be newer than the report it draws
const DEFAULTS = {
  more: "+{n} ▸",
  group_auto: "Auto",
  group_day: "Day",
  group_week: "Week",
  group_month: "Month",
  group_quarter: "Quarter",
  group_year: "Year",
  range: "{from} – {to}",
  month: "{y}/{m}",
  quarter: "Q{q} {y}",
  year: "{y}",
};

function make(parent, className, text) {
  const el = document.createElement("div");
  el.className = className;
  if (text !== undefined) el.textContent = text;
  parent.appendChild(el);
  return el;
}

const fill = (template, values) => template.replace(/\{(\w+)\}/g, (whole, key) => (key in values ? String(values[key]) : whole));
const dateLabel = (text, labels) => fill(labels.date, { m: Number(text.slice(5, 7)), d: Number(text.slice(8, 10)) });

// "34분", "1시간 20분", "2일 3시간": the two largest units, in the report's language.
function duration(minutes, labels) {
  const unit = (key, n) => fill(labels[key], { n });
  const days = Math.floor(minutes / 1440);
  const hours = Math.floor((minutes % 1440) / 60);
  const mins = Math.round(minutes % 60);
  const parts = days ? [unit("days", days), hours && unit("hours", hours)] : hours ? [unit("hours", hours), mins && unit("minutes", mins)] : [unit("minutes", mins)];
  return parts.filter(Boolean).join(" ");
}

const dayNumber = (text) => {
  const [y, m, d] = text.slice(0, 10).split("-").map(Number);
  return Date.UTC(y, m - 1, d) / MS_PER_DAY;
};
const label = (labels, key) => labels[key] ?? DEFAULTS[key];

// The period a day falls in, as a key and the words to show: day → "12/8", week (Monday first) → "12/1 – 12/7",
// month → "2026/12", quarter → "Q4 2026", year → "2026". A day or week of another year says the year too.
function period(n, unit, labels, thisYear) {
  const ymd = (day) => {
    const date = new Date(day * MS_PER_DAY);
    return { y: date.getUTCFullYear(), m: date.getUTCMonth() + 1, d: date.getUTCDate() };
  };
  const dayText = (day) => {
    const { y, m, d } = ymd(day);
    const text = fill(labels.date, { m, d });
    return y === thisYear ? text : `${fill(label(labels, "year"), { y })} ${text}`;
  };
  const { y, m } = ymd(n);
  if (unit === "day") return { key: n, text: dayText(n) };
  if (unit === "week") {
    const start = n - ((n + 3) % 7); // day 0 (1970-01-01) was a Thursday
    return { key: start, text: fill(label(labels, "range"), { from: dayText(start), to: dayText(start + 6) }) };
  }
  if (unit === "month") return { key: `${y}-${m}`, text: fill(label(labels, "month"), { y, m }) };
  if (unit === "quarter") {
    const q = Math.ceil(m / 3);
    return { key: `${y}-${q}`, text: fill(label(labels, "quarter"), { y, q }) };
  }
  return { key: y, text: fill(label(labels, "year"), { y }) };
}

const autoUnit = (daysAgo) => (AUTO_UNITS.find(([days]) => daysAgo < days) || [0, "year"])[1];

// What a work waits on, if anything: a person (approval or a check) or an answer.
// "gate" stops the whole work until a person acts (red); a check or an answer holds back only a part of it (orange).
function flags(work, labels) {
  const out = [];
  if (work.unknown) out.push(["ask", fill(labels.unknown, { n: work.unknown })]);
  if (work.stage === "design" && !work.approved) out.push(["gate", labels.design_wait]);
  if (work.person) out.push(["wait", fill(labels.person, { n: work.person })]);
  return out;
}

const counts = (work) => ({
  done: work.tasks.filter((t) => t.state === "done").length,
  blocked: work.tasks.filter((t) => t.state === "blocked").length,
  doing: work.tasks.filter((t) => t.state === "doing"),
});

// An AI is on a task when its names say so: an AI alone, or a person with AI.
const aiOn = (task) => task.state === "doing" && (task.who === "ai" || task.who === "both");

class TaskWindow extends Modal {
  constructor(app, board, work) {
    super(app);
    this.board = board;
    this.work = work;
  }

  onOpen() {
    const { labels, stages } = this.board.data;
    const work = this.work;
    const stage = stages.find((s) => s.role === work.stage) || stages[0];
    this.modalEl.addClass("lk-window");
    const el = this.contentEl;
    el.empty();
    const head = make(el, `lk-window-head lk-stage-${work.stage}`);
    make(head, "lk-window-stage", stage.name);
    const title = make(head, "lk-window-title");
    make(title, "lk-id", work.id);
    title.appendText(work.name);
    const facts = make(head, "lk-window-facts");
    const fact = (label, value) => {
      const span = make(facts, "");
      span.appendText(`${label} `);
      span.createEl("b", { text: value });
    };
    if (work.approved) fact(labels.approved, dateLabel(work.approved, labels));
    if (work.tasks.length) {
      const c = counts(work);
      fact("", `${fill(labels.progress, { done: c.done, total: work.tasks.length })} · ${fill(labels.blocked, { n: c.blocked })}`);
    }
    const next = this.board.nextStep(work);
    if (next) fact(labels.next, next);
    const body = make(el, "lk-window-body");
    if (!work.tasks.length) {
      make(body, "lk-window-empty", labels.empty);
    } else {
      const table = body.createEl("table");
      const header = table.createEl("tr");
      for (const name of [labels.task, labels.state, labels.size, labels.after, labels.criteria, labels.by]) header.createEl("th", { text: name });
      const stateName = { todo: labels.todo, blocked: labels.state_blocked, doing: labels.state_doing, done: labels.state_done };
      for (const task of work.tasks) {
        const row = table.createEl("tr");
        // the name only; what follows its dash is the detail, kept for pointing at it
        const [name] = task.title.split(" — ");
        row.createEl("td", { text: `${task.id} ${name}`, cls: "lk-t" }).title = task.title;
        const state = row.createEl("td").createSpan({ cls: `lk-state lk-state-${task.state}` });
        state.createEl("i");
        state.appendText(stateName[task.state]);
        const size = row.createEl("td", { cls: "lk-nw" });
        if (task.size) size.createSpan({ cls: "lk-size", text: task.size });
        row.createEl("td", { text: task.after.join(", "), cls: "lk-mono lk-nw" });
        row.createEl("td", { text: task.criteria.join(", "), cls: "lk-mono" });
        // who did it, colored as people · people with AI · AI; the exact names as written
        const by = row.createEl("td", { cls: "lk-by" });
        if (task.who) by.createSpan({ cls: `lk-who-dot lk-who-${task.who}` });
        by.appendText((task.by || []).join(", "));
      }
    }
    make(body, "lk-window-foot", labels.read_only);
  }

  onClose() {
    this.contentEl.empty();
  }
}

class Board extends MarkdownRenderChild {
  constructor(el, data, app) {
    super(el);
    this.el = el;
    this.data = data;
    this.app = app;
    this.showHold = false;
    this.dayOpen = new Map(); // period → open or shut, as a person clicked it (overrides the row budget)
    const saved = app?.loadLocalStorage?.(UNIT_KEY);
    this.unit = UNITS.includes(saved) ? saved : "auto"; // auto: days for the last week, then weeks, months, quarters, years
  }

  onload() {
    this.draw();
  }

  nextStep(work) {
    const { labels } = this.data;
    if (work.stage === "plan") return `/l-design ${work.id}`;
    if (work.stage === "design") return work.approved ? `/l-task ${work.id}` : labels.design_wait;
    if (work.stage === "tasks" || work.stage === "build") return `/l-build ${work.id}`;
    return "";
  }

  open(work) {
    new TaskWindow(this.app, this, work).open();
  }

  card(parent, work) {
    const card = make(parent, `lk-card lk-stage-${work.stage}`);
    card.addEventListener("click", () => this.open(work));
    make(card, "lk-id", work.id);
    make(card, "lk-title", work.name);
    const { labels } = this.data;
    if (work.tasks.length) {
      // one segment per task: done · doing · blocked · to do
      const segs = make(card, "lk-segs");
      for (const task of work.tasks) make(segs, `lk-seg-${task.state}`).title = [task.id, ...(task.by || [])].join(" · ");
      const c = counts(work);
      const meta = make(card, "lk-meta");
      const parts = [fill(labels.progress, { done: c.done, total: work.tasks.length })];
      if (c.blocked) parts.push(fill(labels.blocked, { n: c.blocked }));
      meta.textContent = parts.join(" · ");
      for (const task of c.doing) {
        // one line per task in progress, with who is on it; a name never breaks across lines
        const now = make(card, "lk-now-line", fill(labels.now, { id: task.id }));
        for (const name of task.by || []) {
          now.appendText(" · ");
          now.createSpan({ text: name });
        }
      }
      if (c.doing.length) card.addClass("lk-now");
    }
    for (const [kind, text] of flags(work, labels)) make(card, `lk-flag lk-flag-${kind}`, text);
  }

  // Finished works, newest first, grouped by period: the chosen unit, or in auto a larger one the further back they are.
  // DONE_ROWS rows in all are open at first; a period that doesn't fit shows what does and one "n more" line, and every
  // later period folds into one line — period · count · time worked. A click opens a period one unit finer, a day whole.
  // Which periods start open never depends on clicks: shutting one leaves the others as they are.
  doneList(parent, works) {
    const today = dayNumber(this.data.today);
    const unitOf = this.unit === "auto" ? (w) => (w.finished ? autoUnit(today - dayNumber(w.finished)) : "day") : () => this.unit;
    const longest = Math.max(1, ...works.map((w) => w.worked));
    this.periods(make(parent, "lk-done"), this.group(works, unitOf), { left: DONE_ROWS, longest });
  }

  // Works in a row that fall in the same period, one group each: { id, unit, text, works }.
  group(works, unitOf) {
    const { labels } = this.data;
    const thisYear = Number(this.data.today.slice(0, 4));
    const groups = [];
    for (const work of works) {
      const unit = unitOf(work);
      const { key, text } = work.finished ? period(dayNumber(work.finished), unit, labels, thisYear) : { key: "", text: "" };
      const id = `${unit}:${key}`;
      if (!groups.length || groups[groups.length - 1].id !== id) groups.push({ id, unit, text, works: [] });
      groups[groups.length - 1].works.push(work);
    }
    return groups;
  }

  // Each period is a node holding its line, its works and, opened, a box of its smaller periods: the levels read as a tree,
  // each node joined to its parent's line by a short branch (styles.css draws the lines).
  periods(list, groups, budget) {
    const { labels } = this.data;
    for (const { id, unit, text, works } of groups) {
      const clicked = this.dayOpen.get(id);
      const rows = Math.min(Math.max(budget.left, 0), works.length); // rows this period shows before any click
      budget.left -= rows;
      const open = clicked ?? rows > 0;
      const node = make(list, "lk-node");
      const head = make(node, open ? "lk-day" : "lk-day lk-day-shut", text);
      if (!open) {
        const worked = works.reduce((sum, w) => sum + (w.worked || 0), 0);
        const summary = [fill(labels.works, { n: works.length }), worked && duration(worked, labels)].filter(Boolean).join(" · ");
        make(head, "lk-day-sum", `· ${summary} ▸`);
      }
      head.addEventListener("click", () => {
        this.dayOpen.set(id, !open);
        this.draw();
      });
      if (!open) continue;
      if (unit !== "day") {
        const finer = UNITS[UNITS.indexOf(unit) - 1];
        this.periods(make(node, "lk-sub"), this.group(works, () => finer), { left: rows, longest: budget.longest });
        continue;
      }
      const shown = clicked ? works : works.slice(0, rows);
      for (const work of shown) {
        const row = make(node, "lk-row");
        row.addEventListener("click", () => this.open(work));
        make(row, "lk-id", work.id);
        make(row, "lk-row-title", work.name).title = work.name;
        const time = make(row, "lk-time", work.under_minute ? labels.under_minute : work.worked ? duration(work.worked, labels) : "");
        // time worked, as a short bar against the longest in the list
        if (work.worked) make(time, "lk-time-bar").style.width = `${Math.max(4, (work.worked / budget.longest) * 48)}px`;
      }
      if (shown.length < works.length) {
        const more = make(node, "lk-day-more", fill(label(labels, "more"), { n: works.length - shown.length }));
        more.addEventListener("click", () => {
          this.dayOpen.set(id, true);
          this.draw();
        });
      }
    }
  }

  // The units a person can group the done column by; the choice is kept for this vault.
  unitPicker(parent) {
    const { labels } = this.data;
    const picker = make(parent, "lk-units");
    for (const unit of ["auto", ...UNITS]) {
      const chip = make(picker, unit === this.unit ? "lk-unit lk-unit-on" : "lk-unit", label(labels, `group_${unit}`));
      chip.addEventListener("click", () => {
        this.unit = unit;
        this.dayOpen.clear();
        this.app?.saveLocalStorage?.(UNIT_KEY, unit === "auto" ? null : unit);
        this.draw();
      });
    }
  }

  draw() {
    const { labels, stages, works } = this.data;
    const today = dayNumber(this.data.today);
    const byStage = (role) => works.filter((w) => w.stage === role);
    const done = byStage("done").sort((a, b) => (a.finished < b.finished ? 1 : -1));
    const recent = done.filter((w) => w.finished && today - dayNumber(w.finished) < this.data.recent_days);
    const active = works.filter((w) => BEFORE.includes(w.stage) || w.stage === "build");
    const stops = (w) => flags(w, labels).some(([kind]) => kind === "gate");
    const waiting = active.filter((w) => stops(w) || flags(w, labels).some(([kind]) => kind === "wait")).length;

    const root = document.createElement("div");
    root.className = "lk-root";
    const top = make(root, "lk-top");
    const count = (label, n, cls = "") => {
      const span = make(top, cls);
      span.appendText(`${label} `);
      span.createEl("b", { text: String(n) });
    };
    count(labels.doing, active.length);
    count(labels.recent, recent.length);
    // the AIs on a task now (names on hover), shown once any task has an AI's name; kept next to "waiting for a person"
    const working = active.flatMap((w) => w.tasks.filter(aiOn).map((t) => `${w.id}-${t.id} · ${(t.by || []).join(", ")}`));
    if (works.some((w) => w.tasks.some((t) => t.who === "ai" || t.who === "both"))) {
      const key = make(top, "lk-top-who");
      make(key, "lk-who-dot lk-who-ai");
      key.appendText(labels.who_ai);
      key.createEl("b", { text: String(working.length) });
      key.title = working.join("\n");
    }
    count(labels.waiting, waiting, active.some(stops) ? "lk-top-gate" : waiting ? "lk-top-wait" : "");

    // the flow rail: the five steps as one line, with the three groups named on it
    const rail = make(root, "lk-rail lk-grid");
    for (const role of COLUMNS) {
      const dot = make(rail, `lk-rail-step lk-stage-${role}`);
      const group = role === "plan" ? labels.before : role === "build" ? labels.doing : role === "done" ? labels.ended : "";
      if (group) dot.createEl("em", { text: group });
    }

    const board = make(root, "lk-board lk-grid");
    for (const role of COLUMNS) {
      const stage = stages.find((s) => s.role === role);
      const col = make(board, `lk-col lk-stage-${role}`);
      const head = make(col, "lk-col-head");
      make(head, "lk-ico", stage.icon);
      make(head, "lk-col-name", stage.name);
      make(head, "lk-n", String(role === "done" ? done.length : byStage(role).length));
      make(col, "lk-next", role === "done" ? labels.done_hint : `→ ${labels[`next_${role}`]}`);
      if (role === "done") {
        if (done.length) {
          this.unitPicker(col);
          this.doneList(col, done);
        }
        const hold = byStage("on_hold");
        const holdStage = stages.find((s) => s.role === "on_hold");
        const holdEl = make(col, "lk-hold", `${holdStage.icon} ${holdStage.name} ${hold.length}${hold.length ? (this.showHold ? " ▾" : " ▸") : ""}`);
        if (hold.length) {
          holdEl.addEventListener("click", () => {
            this.showHold = !this.showHold;
            this.draw();
          });
          if (this.showHold) for (const work of hold) this.card(col, work);
        }
        continue;
      }
      const cards = byStage(role);
      if (!cards.length) make(col, "lk-empty", labels.empty);
      for (const work of cards) this.card(col, work);
    }
    this.el.replaceChildren(root);
  }
}

module.exports = class LanternKanban extends Plugin {
  onload() {
    this.registerMarkdownCodeBlockProcessor("lantern-kanban", (source, el, ctx) => {
      let data;
      try {
        data = JSON.parse(source);
      } catch (error) {
        make(el, "lk-error", `Lantern Kanban: ${error.message}`);
        return;
      }
      ctx.addChild(new Board(el, data, this.app));
    });
  }
};
