"""`lantern report` — write the views out as plain text.

`4. 운영 기록/보고/현황.md` is always the latest; each run also writes
`보고/지난 보고/YYYY-MM-DD.md` (one per day, same day overwrites) with a comparison
to the previous report. The AI writes only the three summary lines.

Not here:
    - the docs-vs-code drift itself → report/scan.py
    - AI work evaluation numbers → report/evaluate.py
    - the kanban and the timeline as HTML pages → report/page.py
"""

from __future__ import annotations

import datetime as _dt
import json
import re
from pathlib import Path
from typing import Any

from ..core import frontmatter
from ..core.messages import msg
from ..core.project import Project, git_out, nfc, now_minute, read, today, wikilink, work_id_of, work_name_of, write
from ..core.taskfile import Task, TaskGraph, parse_criteria, parse_tasks
from ..learn import debt as debt_mod
from . import obsidian, page

VIEWS = ["kanban", "timeline", "domain", "trace", "debt", "sync", "eval"]
VIEW_TITLE = {  # English; msg() translates them
    "kanban": "🗂 Kanban",
    "timeline": "📅 Timeline",
    "domain": "🧩 By domain · requirement",
    "trace": "🔗 Traceability",
    "debt": "📒 Debt Status",
    "sync": "🔄 Doc-code alignment",
    "eval": "📊 AI work evaluation",
}
SUM_START, SUM_END = "<!-- l-report:summary:start -->", "<!-- l-report:summary:end -->"
SHORT_TIMELINE = _dt.timedelta(days=5)  # the Obsidian plugin draws finer than days up to about this long (FINE_COLUMNS hours)


def _work_tasks(project: Project, w: Path) -> list[Task]:
    tf = project.doc_path(w, "tasks")
    return parse_tasks(read(tf), project.names) if tf.exists() else []


def _meta(p: Path) -> dict:
    return frontmatter.parse(read(p)).meta if p.exists() else {}


def _cell(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


# --------------------------------------------------------------------------- views


def kanban(project: Project, data: dict[str, Any] | None) -> str:
    """Draw the works as a board: for the Lantern Kanban plugin when it is on, else the tasks of works in progress as a table.

    The board puts every work (archived ones too) in its stage's column, with its tasks a click away.
    The table, for vaults without the plugin, has the tasks of works in progress by state (to do · blocked · in progress · done).

    Args:
        project: The project.
        data: The board's data (kanban_data).

    Returns:
        The board's code block, or a Markdown table; an empty string when there is nothing to show.

    Example:
        >>> kanban(project, kanban_data(project)).splitlines()[0]  # doctest: +SKIP
        '| 📥 할 일 (1) | ⛔ 막힘 (0) | ▶ 진행 중 (1) | ✅ 완료 (2) |'
    """
    if obsidian.plugin_on(project, obsidian.KANBAN_PLUGIN):
        return _plugin_block(obsidian.KANBAN_PLUGIN, json.dumps(data, ensure_ascii=False, separators=(",", ":"))) if data else ""
    return _kanban_table(project)


def _plugin_block(plugin: str, text: str) -> str:
    """Wrap JSON as the code block a bundled plugin draws; a backtick inside could close the block early."""
    return "```" + plugin + "\n" + text.replace("`", "\\u0060") + "\n```"


def _task_state(task: Task, graph: TaskGraph) -> str:
    if task.done:
        return "done"
    if task.started:
        return "doing"
    return "blocked" if graph.blocked_reason(task) else "todo"


def _who(task: Task) -> dict:
    """Who did a task, for the charts: the names on its line and whether they are people, AI models or both."""
    from ..tools import who_did

    names = task.workers
    return {"by": names, "who": who_did(names)} if names else {}


def _worked(tasks: list[Task], log: dict) -> dict:
    """The time finished tasks ran, added up, in minutes; under a minute is said apart from not known."""
    from .evaluate import task_seconds

    known = [s for t in tasks if (s := task_seconds(t, log)) is not None]
    return {"worked": round(sum(known) / 60), **({"under_minute": True} if known and sum(known) < 60 else {})}


def kanban_data(project: Project) -> dict[str, Any] | None:
    """Collect every work (archived ones too) with its stage and tasks, and the words around them, as the board draws them.

    Args:
        project: The project.

    Returns:
        labels, stages, today, recent_days and works; None when there are no works.

    Example:
        >>> kanban_data(project)["works"][0]["stage"]  # doctest: +SKIP
        'plan'
    """
    from .evaluate import load_runs, task_log
    from .status import open_unknowns

    enums, names = project.enums, project.names
    log = task_log(load_runs(project))
    open_marks = dict(open_unknowns(project))
    person = f"- {names.marker('person_check')}:"
    works = []
    for w in project.work_dirs(include_archive=True):
        plan_meta = _meta(project.doc_path(w, "plan"))
        stage = enums["work_status"].role_of(frontmatter.as_str(plan_meta.get("status"))) or "plan"
        tasks = _work_tasks(project, w)
        graph = TaskGraph(tasks)
        record = project.doc_path(w, "record")
        finished = max((t.finished for t in tasks if t.done and t.finished), default="")
        wid = work_id_of(w)
        works.append(
            {
                "id": wid,
                "name": work_name_of(w),
                "stage": stage,
                "approved": frontmatter.as_str(_meta(project.doc_path(w, "design")).get("approved"))[:10],
                "unknown": sum(n for d, n in open_marks.items() if d.startswith(project.docs_rel(w) + "/")),
                "person": sum(line.startswith(person) for line in read(record).split("\n")) if record.exists() else 0,
                "finished": (finished or frontmatter.as_str(plan_meta.get("updated")))[:10],
                **_worked(tasks, log),
                "tasks": [
                    {
                        "id": t.id.split("-")[-1],
                        "title": _plain_title(t.title),
                        "state": _task_state(t, graph),
                        "size": t.size,
                        "after": [d.removeprefix(wid + "-") for d in t.deps],
                        "criteria": t.criteria,
                        **_who(t),
                    }
                    for t in tasks
                ],
            }
        )
    if not works:
        return None
    stages = [
        {"role": role, "name": enums.value("work_status", role), "icon": enums.icon("work_status", role)}
        for role in ("plan", "design", "tasks", "build", "done", "on_hold")
    ]
    labels = {
        "before": msg("Not started"),
        "doing": msg("In progress"),
        "ended": msg("Finished"),
        "waiting": msg("Waiting for a person"),
        "recent": msg("Done in the last 2 weeks"),
        "next_plan": "/l-design",
        "next_design": msg("approval · /l-task"),
        "next_tasks": "/l-build",
        "next_build": msg("wrap-up · /l-finish"),
        "done_hint": msg("by finish date · time worked"),
        "works": msg("{{n}} works"),
        "more": msg("{{n}} more ▸"),
        "group_auto": msg("Auto"),
        "group_day": msg("Day"),
        "group_week": msg("Week"),
        "group_month": msg("Month"),
        "group_quarter": msg("Quarter"),
        "group_year": msg("Year"),
        "range": msg("{{from}} – {{to}}"),
        "month": msg("{{y}}/{{m}}"),
        "quarter": msg("Q{{q}} {{y}}"),
        "year": msg("{{y}}"),
        "unknown": msg("{{n}} need an answer"),
        "design_wait": msg("design awaiting approval"),
        "person": msg("{{n}} waiting for a person"),
        "progress": msg("tasks {{done}}/{{total}}"),
        "blocked": msg("{{n}} blocked"),
        "now": msg("now {{id}}"),
        "approved": msg("design approved"),
        "next": msg("next"),
        "date": msg("{{m}}/{{d}}"),
        "empty": msg("None"),
        "task": msg("Task"),
        "state": msg("State"),
        "size": names.attr("size"),
        "after": names.attr("after"),
        "criteria": names.attr("criteria"),
        "todo": msg("To do"),
        "state_blocked": msg("Blocked"),
        "state_doing": msg("Doing"),
        "state_done": msg("Done"),
        "read_only": msg("Read only — /l-build checks tasks off as it leaves tests and evidence"),
        "who_ai": msg("AI"),
        "by": names.attr("worked_by"),
        "under_minute": msg("under 1 min"),
        "minutes": msg("{{n}} min"),
        "hours": msg("{{n}} h"),
        "days": msg("{{n}} d"),
    }
    return {"labels": labels, "stages": stages, "today": today(), "recent_days": 14, "works": works}


def _kanban_table(project: Project) -> str:
    """Draw the tasks of works in progress as a Markdown table, for vaults without the Lantern Kanban plugin."""
    cols: dict[str, list[str]] = {"todo": [], "blocked": [], "doing": [], "done": []}
    for w in project.work_dirs():
        tasks = _work_tasks(project, w)
        graph = TaskGraph(tasks)
        for t in tasks:
            label = (
                f"{t.id} {_plain_title(t.title)}"
                + (f" [{t.size}]" if t.size else "")
                + (f" @{t.attrs['owner']}" if t.attrs.get("owner") else "")
            )
            if t.done:
                cols["done"].append(label)
            elif t.started:
                cols["doing"].append(label)
            elif graph.blocked_reason(t):
                cols["blocked"].append(f"{label} — {graph.blocked_reason(t)}")
            else:
                cols["todo"].append(label)
    rows = max((len(v) for v in cols.values()), default=0)
    if rows == 0:
        return ""
    lines = [
        msg(
            "| 📥 To do ({count}) | ⛔ Blocked ({count2}) | ▶ Doing ({count3}) | ✅ Done ({count4}) |",
            count=len(cols["todo"]),
            count2=len(cols["blocked"]),
            count3=len(cols["doing"]),
            count4=len(cols["done"]),
        ),
        "|---|---|---|---|",
    ]
    for i in range(rows):
        lines.append("| " + " | ".join(_cell(cols[k][i]) if i < len(cols[k]) else "" for k in ("todo", "blocked", "doing", "done")) + " |")
    return "\n".join(lines)


def _gantt_name(s: str) -> str:
    return re.sub(r"[:#;]", " ", s).strip()[:60]


def _parse_dt(s: str) -> _dt.datetime | None:
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return _dt.datetime.strptime(s.strip(), fmt)
        except ValueError:
            continue
    return None


def _plain_title(title: str) -> str:
    """Drop the document links a task line carries: a chart shows what the task is, not where it is described."""
    return re.sub(r"[\s—·,-]+$", "", re.sub(r"\[\[[^\]]*\]\]", "", title)).strip()


def _work_bars(project: Project, w: Path, log: dict) -> list[dict]:
    """Date each task of a work by its actual times, as recorded, else the dates a person planned.

    A task with neither has no date: it is left off the time axis ("unscheduled") with its size,
    rather than given a guessed length, since a size is how much work it is, not when it happens.
    """
    from .evaluate import task_seconds

    bars = []
    for t in _work_tasks(project, w):
        start, end = _parse_dt(t.started), _parse_dt(t.finished)
        planned_s, planned_e = _parse_dt(t.attrs.get("start_plan", "")), _parse_dt(t.attrs.get("due_plan", ""))
        bar: dict = {
            "id": t.id.split("-")[-1],
            "title": _plain_title(t.title),
            "state": "done" if t.done else "doing" if t.started else "todo",
            "size": t.size,
        }
        if by := t.workers:
            bar["by"] = by
        if start:
            # a task in progress runs until now
            end = end or max(_dt.datetime.now(), start)
            bar |= {"basis": "actual", "start": f"{start:%Y-%m-%d %H:%M}", "end": f"{end:%Y-%m-%d %H:%M}"}
            if (seconds := task_seconds(t, log)) is not None:
                bar["seconds"] = seconds
        elif planned_s:
            # as written: a date alone is a day to do it in, a date with a time is that time
            raw_s, raw_e = t.attrs["start_plan"].strip(), t.attrs.get("due_plan", "").strip()
            bar |= {"basis": "planned", "start": raw_s, "end": raw_e if planned_e else raw_s}
        else:
            bar["basis"] = "unscheduled"
        bars.append({**bar, "after": t.deps} if t.deps else bar)
    return bars


STAGE_OF_SKILL = {"l-plan": "plan", "l-design": "design", "l-task": "tasks", "l-build": "build"}  # the skill that makes each stage


def _run_minute(iso: object) -> str:
    """A run-log time as the timeline writes times ("2026-11-19 10:02"); "" when it can't be read."""
    try:
        return _dt.datetime.fromisoformat(str(iso)).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return ""


def _stage_times(runs: list[dict], work_id: str) -> list[dict]:
    """The time each stage of a work took, from the skill runs the run log timed (`skill_time` lines).

    Runs of one stage are merged: the first start, the last end, the seconds the AI worked added up, and every model.
    """
    stages: dict[str, dict] = {}
    for r in runs:
        role = STAGE_OF_SKILL.get(str(r.get("skill")))
        start, end = _run_minute(r.get("start")), _run_minute(r.get("end"))
        if r.get("kind") != "skill_time" or r.get("work") != work_id or not (role and start and end):
            continue
        stage = stages.setdefault(role, {"role": role, "start": start, "end": end, "worked": 0, "by": []})
        stage["start"], stage["end"] = min(stage["start"], start), max(stage["end"], end)
        stage["worked"] += int(r.get("worked") or 0)
        if r.get("model") and r["model"] not in stage["by"]:
            stage["by"].append(r["model"])
    return [stages[role] for role in STAGE_OF_SKILL.values() if role in stages]


def _timeline_rows(project: Project) -> list[dict]:
    """Collect every work (archived ones too) with its dated tasks, the time its stages took and the day its idea appeared."""
    from .evaluate import load_runs, task_log

    runs = load_runs(project)
    log = task_log(runs)
    rows = []
    for w in project.work_dirs(include_archive=True):
        plan_meta = _meta(project.doc_path(w, "plan"))
        row: dict = {
            "id": work_id_of(w),
            "name": work_name_of(w),
            "file": project.docs_rel(project.doc_path(w, "tasks")),
            "tasks": _work_bars(project, w, log),
        }
        if stages := _stage_times(runs, work_id_of(w)):
            row["stages"] = stages
        for link in frontmatter.as_list(plan_meta.get("links")):
            m = re.search(r"(IDEA-\d{3,})", str(link))
            idea = project.find_by_id(m.group(1)) if m else None
            created = frontmatter.as_str(_meta(idea).get("created")) if idea else ""
            if m and created:
                row["idea"] = {"id": m.group(1), "date": created}
        if not any(t["basis"] != "unscheduled" for t in row["tasks"]):  # nothing dated yet: show when the plan started
            row["created"] = frontmatter.as_str(plan_meta.get("created")) or today()
        rows.append(row)
    return sorted(rows, key=lambda r: r["id"])


def timeline_data(project: Project) -> dict[str, Any] | None:
    """Collect every work (archived ones too) with its dated tasks, and the words around them, as the timeline draws them.

    Args:
        project: The project.

    Returns:
        labels, fields (how to read a task's line) and works; None when there are no works.

    Example:
        >>> timeline_data(project)["works"][0]["id"]  # doctest: +SKIP
        'W-001'
    """
    rows = _timeline_rows(project)
    if not rows:
        return None
    labels = {
        "done": msg("Done"),
        "doing": msg("Doing"),
        "todo": msg("To do"),
        "actual": msg("actual dates"),
        "planned": msg("planned dates"),
        "unscheduled": msg("No date yet"),
        "stage_title": msg("Stage"),
        "stage_plan": project.enums.value("work_status", "plan"),
        "stage_design": project.enums.value("work_status", "design"),
        "stage_tasks": msg("Splitting into tasks"),
        "stage_build": project.enums.value("work_status", "build"),
        "tasks_title": msg("Tasks in the build"),
        "ai_worked": msg("AI worked"),
        "idea": msg("idea added"),
        "plan": msg("plan started"),
        "after": msg("Order (before → after)"),
        "late": msg("Out of order — planned before the task it follows"),
        "not_saved": msg("Dates not changed: the task has started, or its line is gone"),
        "legend_todo": msg("Not started · planned"),
        "column": msg("One column = {{size}}"),
        "hour": msg("{{hour}}h"),
        "under_minute": msg("under 1 min"),
        "minutes": msg("{{n}} min"),
        "hours": msg("{{n}} h"),
        "days": msg("{{n}} d"),
        "worked": msg("time worked"),
        "elapsed": msg("time taken"),
        "after_hint": msg("In a finished work, point at a task to see its order"),
        "past": msg("{{n}} earlier works"),
        "needs": msg("Comes after: {{ids}}"),
        "needs_none": msg("Comes after nothing"),
        "by": project.names.attr("worked_by"),
        "size_label": project.names.attr("size"),
        "planned_for": msg("planned"),
    }
    names = project.names
    fields = {role: names.attr(role) for role in ("start", "start_plan", "due_plan")} | {"unknown": names.marker("unknown")}
    return {"labels": labels, "fields": fields, "works": rows}


def _timeline_mermaid(rows: list[dict]) -> str:
    """Write the rows as a Mermaid Gantt chart, with hours on the axis when every task fits in a few days."""
    times = [_parse_dt(t.get(k, "")) for row in rows for t in row["tasks"] for k in ("start", "end")]
    known = [d for d in times if d]
    short = bool(known) and max(known) - min(known) <= SHORT_TIMELINE
    lines = [
        "```mermaid",
        "gantt",
        "  dateFormat YYYY-MM-DD HH:mm",
        f"  axisFormat {'%m-%d %H:%M' if short else '%m-%d'}",
        "  todayMarker on",
    ]
    for row in rows:
        wid = row["id"]
        lines.append(f"  section {_gantt_name(wid + ' ' + row['name'])}")
        if "idea" in row:
            lines.append(f"  💡 {row['idea']['id']} :milestone, {wid.lower().replace('-', '')}idea, {row['idea']['date']} 00:00, 0d")
        for t in row["tasks"]:
            if t["basis"] == "unscheduled":  # no date, so no place on the axis
                continue
            tid = f"{wid}{t['id']}".lower().replace("-", "")
            tag = {"done": "done, ", "doing": "active, "}.get(t["state"], "")
            start, end = t["start"], t["end"]
            if len(end) == 10:  # a planned date alone is the whole day
                end = f"{_dt.date.fromisoformat(end) + _dt.timedelta(days=1)} 00:00"
            start = start if len(start) > 10 else f"{start} 00:00"
            if t["basis"] == "actual" and end <= start:  # Mermaid draws nothing without a width: the least it can show
                end = f"{_dt.datetime.strptime(start, '%Y-%m-%d %H:%M') + _dt.timedelta(minutes=1):%Y-%m-%d %H:%M}"
            lines.append(f"  {_gantt_name(t['id'] + ' ' + t['title'])} :{tag}{tid}, {start}, {end}")
        if "created" in row:
            lines.append(
                msg(
                    "  {gantt_name} plan :milestone, {replace}m, {created} 00:00, 0d",
                    gantt_name=_gantt_name(wid),
                    replace=wid.lower().replace("-", ""),
                    created=row["created"],
                )
            )
    lines.append("```")
    return "\n".join(lines)


def timeline(project: Project, data: dict[str, Any] | None) -> str:
    """Draw every work (archived ones too) on a timeline: for the Lantern Timeline plugin when it is installed, else as Mermaid.

    Tasks use their actual times when they have them, else planned dates; a task with neither has no place on the axis
    and waits, with its size, to be given a date. The idea a work came from shows as a milestone.

    Args:
        project: The project.
        data: The timeline's data (timeline_data).

    Returns:
        The chart's code block with a note on how it was drawn; an empty string when there are no works.

    Example:
        >>> timeline(project, timeline_data(project)).splitlines()[1]  # doctest: +SKIP
        'gantt'
    """
    if not data:
        return ""
    if obsidian.plugin_on(project, obsidian.TIMELINE_PLUGIN):
        chart = _plugin_block(obsidian.TIMELINE_PLUGIN, json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        freshness = msg(
            "Tasks without a date wait in the column on the right; drag one onto a day to plan it. "
            "Checkboxes and planned dates show at once; the rest when `lantern report` runs again."
        )
    else:
        chart = _timeline_mermaid(data["works"])
        freshness = msg("Drawn when `lantern report` ran — after changing tasks, run it again. Tasks without a date aren't drawn.")
    note = "" if any(row["tasks"] for row in data["works"]) else msg("\n_No tasks yet, so only the start of each work is shown._")
    return (
        chart
        + msg("\n\n> {freshness} Tasks are drawn by their actual times, else by the dates a person planned.", freshness=freshness)
        + note
    )


def domain(project: Project) -> str:
    """Group works by their plan's `domain`, with stage and progress.

    Args:
        project: The project.

    Returns:
        A Markdown table (domain · work · stage · criteria done · tasks done); a short note when there are no works.

    Example:
        >>> domain(project).splitlines()[0]  # doctest: +SKIP
        '| 도메인 | 작업 | 단계 | 수락 기준 | 할 일 |'
    """
    groups: dict[str, list[str]] = {}
    for w in project.work_dirs(include_archive=True):
        meta = _meta(project.doc_path(w, "plan"))
        dom = str(meta.get("domain") or "")
        if not dom or "{{" in dom:
            dom = msg("(no domain)")
        acs = parse_criteria(read(project.doc_path(w, "plan"))) if (project.doc_path(w, "plan")).exists() else []
        tasks = _work_tasks(project, w)
        row = (
            f"| {_cell(dom)} | {wikilink(project, project.doc_path(w, 'plan'), work_id_of(w) + ' ' + work_name_of(w), table=True)} | "
            f"{meta.get('status', '')} | {sum(a.done for a in acs)}/{len(acs)} | {sum(t.done for t in tasks)}/{len(tasks)} |"
        )
        groups.setdefault(dom, []).append(row)
    if not groups:
        return msg("_No works._")
    lines = [msg("| Domain | Work | Stage | Acceptance criteria | Tasks |"), "|---|---|---|---|---|"]
    for dom in sorted(groups):
        lines += groups[dom]
    return "\n".join(lines)


def trace(project: Project) -> str:
    """Trace each idea to the works it became and their commits.

    Args:
        project: The project.

    Returns:
        A Markdown table (idea · status · work · commit count · last commit); a short note when there are no ideas.

    Example:
        >>> trace(project).splitlines()[0]  # doctest: +SKIP
        '| 아이디어 | 상태 | 작업 | 커밋 | 마지막 커밋 |'
    """
    rows = [msg("| Idea | Status | Work | Commits | Last commit |"), "|---|---|---|---|---|"]
    ideas_folder = project.folder("ideas")
    works = project.work_dirs(include_archive=True)
    work_by_idea: dict[str, list[Path]] = {}
    for w in works:
        for link in frontmatter.as_list(_meta(project.doc_path(w, "plan")).get("links")):
            m = re.search(r"(IDEA-\d{3,})", str(link))
            if m:
                work_by_idea.setdefault(m.group(1), []).append(w)
    ideas = sorted(ideas_folder.rglob("*.md"), key=lambda p: p.name) if ideas_folder.exists() else []
    for idea in ideas:
        iid = nfc(idea.stem).split(" ")[0]
        meta = _meta(idea)
        linked = work_by_idea.get(iid, [])
        if not linked:
            rows.append(f"| {wikilink(project, idea, nfc(idea.stem), table=True)} | {meta.get('status', '')} | — | — | — |")
            continue
        for w in linked:
            wid = work_id_of(w)
            log = git_out(["log", "--all", "--no-merges", "--format=%h %ad", "--date=short", f"--grep={wid}"], project.root).splitlines()
            last = log[0] if log else "—"
            rows.append(
                f"| {wikilink(project, idea, nfc(idea.stem), table=True)} | {meta.get('status', '')} | "
                f"{wikilink(project, project.doc_path(w, 'plan'), wid, table=True)} | {len(log)} | {last} |"
            )
    if len(rows) == 2:
        return msg("_No ideas._")
    return "\n".join(rows)


def debt_view(project: Project) -> str:
    """Refresh the debt status page and summarize it.

    Args:
        project: The project.

    Returns:
        Open and resolved counts, a link to the status page and the kind × topic table;
        an empty string when the learning track is off.

    Example:
        >>> debt_view(project).splitlines()[0]  # doctest: +SKIP
        '열린 부채 **3개** · ✅ 해결 1개 — 자세히: [[📒 부채/부채 현황|부채 현황]]'
    """
    if not project.folder("debt").exists():
        return ""
    debt_mod.write_status(project)
    s = debt_mod.stats(project)
    status = project.folder("debt") / project.names.file("debt_status")
    return msg(
        "Open debt **{open}** · {label} {resolved} — details: {wikilink}\n\n",
        open=s["open"],
        label=project.enums.label("debt_status", "resolved"),
        resolved=s["resolved"],
        wikilink=wikilink(project, status, project.names.doc("debt_status")),
    ) + debt_mod.status_markdown(project)


def sync_view(project: Project) -> tuple[str, int]:
    """Run the docs-vs-code drift scan for the report.

    Args:
        project: The project.

    Returns:
        The scan's text and its number of findings.

    Example:
        >>> sync_view(project)[1]  # doctest: +SKIP
        0
    """
    from . import scan

    res = scan.run(project, limit=100)
    return res.format(), res.total


# --------------------------------------------------------------------------- stats & compare


def collect_stats(project: Project, sync_total: int | None) -> dict:
    """Collect the numbers a report keeps in its frontmatter (and the next report compares against).

    Args:
        project: The project.
        sync_total: Number of drift findings; left out when None.

    Returns:
        tasks_done, tasks_total, works_active, works_archived, debt_open, debt_resolved, debt_total,
        approval_waiting (works whose design waits for approval) and, when given, sync_issues.

    Example:
        >>> collect_stats(project, None)["works_active"]  # doctest: +SKIP
        1
    """
    tasks_done = tasks_total = 0
    for w in project.work_dirs(include_archive=True):
        ts = _work_tasks(project, w)
        tasks_total += len(ts)
        tasks_done += sum(t.done for t in ts)
    active = project.work_dirs()
    approvals = [
        work_id_of(w) for w in active if project.doc_path(w, "design").exists() and not _meta(project.doc_path(w, "design")).get("approved")
    ]
    d = debt_mod.stats(project) if project.folder("debt").exists() else {"open": 0, "resolved": 0, "total": 0}
    s = {
        "tasks_done": tasks_done,
        "tasks_total": tasks_total,
        "works_active": len(active),
        "works_archived": len(project.work_dirs(include_archive=True)) - len(active),
        "debt_open": d["open"],
        "debt_resolved": d["resolved"],
        "debt_total": d["total"],
        "approval_waiting": approvals,
    }
    if sync_total is not None:
        s["sync_issues"] = sync_total
    return s


def _previous(project: Project) -> dict | None:
    folder = project.folder("past_reports")
    if not folder.exists():
        return None
    past = sorted(p for p in folder.glob("*.md") if re.match(r"\d{4}-\d{2}-\d{2}$", p.stem) and p.stem < today())
    if not past:
        return None
    meta = _meta(past[-1])
    return {"date": past[-1].stem, "stats": meta.get("stats") or {}}


def compare(project: Project, cur: dict, prev: dict | None) -> str:
    """Compare the current numbers with the previous report.

    Args:
        project: The project.
        cur: Numbers from collect_stats.
        prev: The previous report's date and stats; None for the first report.

    Returns:
        One line with the changes in finished tasks, new debt and resolved debt.

    Example:
        >>> compare(project, stats, None)  # doctest: +SKIP
        '_첫 보고입니다 — 다음 보고부터 비교가 나옵니다._'
    """
    if not prev:
        return msg("_This is the first report — comparisons start with the next one._")
    p = prev["stats"]
    done = cur["tasks_done"] - int(p.get("tasks_done", 0))
    new_debt = cur["debt_total"] - int(p.get("debt_total", 0))
    resolved = cur["debt_resolved"] - int(p.get("debt_resolved", 0))
    return msg(
        "Since the last report ({date}): ✅ tasks done **{done:+d}** · 📒 new debt **{new_debt:+d}** "
        "· {label} debt **{resolved:+d}** · {works_active} works in progress",
        date=prev["date"],
        done=done,
        new_debt=new_debt,
        label=project.enums.label("debt_status", "resolved"),
        resolved=resolved,
        works_active=cur["works_active"],
    )


def _existing_summary(path: Path) -> str | None:
    if not path.exists():
        return None
    text = read(path)
    s, e = text.find(SUM_START), text.find(SUM_END)
    if s == -1 or e == -1:
        return None
    return text[s + len(SUM_START) : e].strip("\n")


def run(project: Project, views: list[str] | None = None, summary: list[str] | None = None, *, scan_sync: bool = True) -> tuple[Path, Path]:
    """Write the report: `현황.md` (latest), today's copy under `지난 보고/`, and a page of the kanban and the timeline when asked for.

    The three summary lines are kept from the previous `현황.md` unless new ones are given.
    A view with nothing to show (no tasks in progress, the learning track off, no works) is left out, heading and all.

    Args:
        project: The project.
        views: Views to include; `report.views` when None.
        summary: Up to three summary lines written by the AI.
        scan_sync: Run the docs-vs-code drift scan when the `sync` view was not requested; False keeps the last count.

    Returns:
        The latest report and today's copy.

    Raises:
        ValueError: A view name is unknown.

    Example:
        >>> [p.name for p in run(project, ["kanban"])]  # doctest: +SKIP
        ['현황.md', '2026-10-28.md']
    """
    views = views or list(project.profile.get("report.views") or ["kanban", "timeline", "debt"])
    bad = [v for v in views if v not in VIEWS]
    if bad:
        raise ValueError(msg("Unknown view: {items} (available: {items2})", items=", ".join(bad), items2=", ".join(VIEWS)))
    current = project.folder("reports") / project.names.file("report")
    sections: list[str] = []
    shown: list[str] = []
    sync_total: int | None = None
    for v in views:
        if v == "kanban":
            data = kanban_data(project)
            body = kanban(project, data)
            if data:
                page.write_page(project, v, msg(VIEW_TITLE[v]), data)
        elif v == "timeline":
            data = timeline_data(project)
            body = timeline(project, data)
            if data:
                page.write_page(project, v, msg(VIEW_TITLE[v]), data)
        elif v == "domain":
            body = domain(project)
        elif v == "trace":
            body = trace(project)
        elif v == "debt":
            body = debt_view(project)
        elif v == "eval":
            from .evaluate import markdown as eval_markdown

            body = eval_markdown(project)
        else:
            body, sync_total = sync_view(project)
        if not body:  # nothing to show, so the view gets no heading either
            continue
        shown.append(v)
        sections.append(f"## {msg(VIEW_TITLE[v])}\n\n{body}")
    if sync_total is None:  # stale docs are checked whenever the report is opened
        if scan_sync:
            from . import scan

            sync_total = scan.run(project, limit=100).total
        else:
            prev_sync = (_meta(current).get("stats") or {}).get("sync_issues")
            sync_total = int(prev_sync) if isinstance(prev_sync, int) else None
    stats = collect_stats(project, sync_total)
    prev = _previous(project)
    if summary:
        summary_text = "\n".join(
            f"{i}. {line.strip()}" if not re.match(r"^\d+\.", line.strip()) else line.strip() for i, line in enumerate(summary[:3], start=1)
        )
    else:
        summary_text = _existing_summary(current) or msg('> The AI fills in 3 lines: `lantern report --summary "…" "…" "…"`')
    waiting = stats["approval_waiting"]
    head = [
        msg("# 📊 Status Report"),
        "",
        msg(
            "> ⚙️ Generated — `lantern report` · **as of {now_minute}** · views: {items}",
            now_minute=now_minute(),
            items=", ".join(msg(VIEW_TITLE[v]) for v in shown) or "—",
        ),
        "",
        f"> [!abstract] {project.names.marker('glance')}",
        msg(
            "> {works_active} works in progress · tasks {tasks_done}/{tasks_total} done · {debt_open} open debts",
            works_active=stats["works_active"],
            tasks_done=stats["tasks_done"],
            tasks_total=stats["tasks_total"],
            debt_open=stats["debt_open"],
        )
        + (msg(" · ⏳ design awaiting approval {items}", items=", ".join(waiting)) if waiting else "")
        + (
            msg(" · 🔄 {sync_issues} doc-code mismatches (`/l-sync`)", sync_issues=stats["sync_issues"]) if stats.get("sync_issues") else ""
        ),
        "",
        msg("## 3-line summary"),
        SUM_START,
        summary_text,
        SUM_END,
        "",
        msg("## Compared with the last report"),
        compare(project, stats, prev),
        "",
    ]
    body = "\n".join(head) + "\n" + "\n\n".join(sections) + "\n"
    meta = {
        "id": "OPS-report",
        "type": "report",
        "status": project.enums.value("current_status", "active"),
        "generated": True,
        "updated": today(),
        "views": shown,
        "stats": stats,
    }
    write(current, frontmatter.render(meta, body))
    past = project.folder("past_reports") / f"{today()}.md"
    meta_past = dict(meta, id=f"OPS-report-{today()}")
    write(past, frontmatter.render(meta_past, body.replace(msg("# 📊 Status Report"), msg("# 📊 {today} Report", today=today()), 1)))
    return current, past


def refresh(project: Project) -> bool:
    """Rewrite the status report so the kanban and timeline reflect a stage or task change right away.

    Skipped when the project has no reports folder yet or inside a parallel worktree (where shared
    documents are left to `/l-finish`).

    Args:
        project: The project.

    Returns:
        True when the report was rewritten, False when skipped.

    Example:
        >>> refresh(project)  # doctest: +SKIP
        True
    """
    if not project.folder("reports").exists():
        return False
    from ..work.branches import parallel_work_here

    if parallel_work_here(project):
        return False
    run(project, scan_sync=False)
    return True
