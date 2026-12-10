"""📊 AI work evaluation — "which setup helped the outcome?" (what the run log is for).

Reads `.lantern/runs.jsonl` (turn records from agent hooks, skill records from `lantern close`)
and the work folders, then compares configurations (model · skill · profile settings) by
cost (duration, tool calls, tokens) and outcome (check errors left at close, tasks done, size estimates).

Not here:
    - adding up the outside systems per work → report/integration.py
    - writing the run log → tools/runlog.py
    - the components the AI tool started with and how often their tools were called → report/components.py
"""

from __future__ import annotations

import datetime as _dt
import json
from collections import defaultdict
from collections.abc import Callable
from statistics import mean, median
from typing import Any

from ..core.messages import msg
from ..core.project import Project, read
from ..core.taskfile import Task, parse_tasks, size_role
from . import components, integration

CONFIG_KEYS = [
    "design.approval",
    "build.report_cycle",
    "build.merge_approval",
    "build.loop",
    "plan.max_questions",
    "learn.detect",
    "idea.capture",
]


def config_snapshot(project: Project) -> dict[str, Any]:
    """Take the profile settings that a run record keeps, so runs can be compared by configuration.

    Args:
        project: The project.

    Returns:
        Setting key → value for each key in CONFIG_KEYS.

    Example:
        >>> config_snapshot(project)["build.loop"]  # doctest: +SKIP
        'off'
    """
    return {k: project.profile.get(k) for k in CONFIG_KEYS}


def load_runs(project: Project) -> list[dict[str, Any]]:
    """Read the run log (the main checkout's, which every worktree of the project writes to); broken lines are skipped.

    Args:
        project: The project.

    Returns:
        One record per line; empty when there is no log.

    Example:
        >>> load_runs(project)[0]["kind"]  # doctest: +SKIP
        'turn'
    """
    p = project.log_state / "runs.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def _dt_of(s: str | None) -> _dt.datetime | None:
    if not s:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M"):
        try:
            d = _dt.datetime.strptime(s, fmt)
            return d.replace(tzinfo=None)
        except ValueError:
            continue
    try:
        return _dt.datetime.fromisoformat(s).replace(tzinfo=None)
    except ValueError:
        return None


def _minutes(rec: dict[str, Any]) -> float | None:
    a, b = _dt_of(rec.get("start")), _dt_of(rec.get("end"))
    if a and b and b >= a:
        return (b - a).total_seconds() / 60
    return None


def task_log(runs: list[dict[str, Any]]) -> dict[str, dict[str, list[_dt.datetime]]]:
    """Gather the seconds tasks started and finished at.

    Args:
        runs: The run log.

    Returns:
        Task ID → "start" and "done" → local times, in the order they were written.

    Example:
        >>> runs = [{"kind": "task", "event": "start", "task": "W-001-T01", "at": "2026-11-24T17:07:01"}]
        >>> task_log(runs)["W-001-T01"]["start"][0].second
        1
    """
    out: dict[str, dict[str, list[_dt.datetime]]] = {}
    for r in runs:
        if r.get("kind") != "task":
            continue
        try:
            at = _dt.datetime.fromisoformat(str(r.get("at"))).replace(tzinfo=None)
        except ValueError:
            continue
        out.setdefault(str(r.get("task")), {"start": [], "done": []}).setdefault(str(r.get("event")), []).append(at)
    return out


def task_seconds(task: Task, log: dict[str, dict[str, list[_dt.datetime]]]) -> int | None:
    """How long a finished task took: to the second when the run log agrees with the document, else by the document's minutes.

    Args:
        task: The task, as its line says.
        log: What `task_log` gathered.

    Returns:
        Seconds, 0 when only known to be within a minute; None when it can't be known: not finished, a date without a
        time, a finish before its start, or a task that was finished without ever being started.

    Example:
        >>> from lanternspec.core.names import load
        >>> from lanternspec.core.taskfile import parse_tasks
        >>> line = "- [x] W-001-T01 하나 [시작:: 2026-11-24 17:07] [완료:: 2026-11-24 17:07]"
        >>> task = parse_tasks(line, load("ko"))[0]
        >>> at = _dt.datetime(2026, 11, 24, 17, 7)
        >>> task_seconds(task, {}), task_seconds(task, {"W-001-T01": {"start": [at], "done": [at.replace(second=42)]}})
        (0, 42)
    """
    a, b = _dt_of(task.started), _dt_of(task.finished)
    if not task.done or not a or not b or b < a or len(task.started.strip()) < 16 or len(task.finished.strip()) < 16:
        return None
    events = log.get(task.id, {})
    starts = [t for t in events.get("start", []) if t.replace(second=0, microsecond=0) == a]
    dones = [t for t in events.get("done", []) if t.replace(second=0, microsecond=0) == b]
    if starts and dones and dones[-1] >= starts[0]:
        return int((dones[-1] - starts[0]).total_seconds())
    if dones and not events.get("start"):  # only `done` was run: it stamped both times
        return None if a == b else int((b - a).total_seconds())
    return int((b - a).total_seconds())


def task_durations(project: Project) -> dict[str, list[float]]:
    """Measure actual hours per size of finished tasks (see `task_seconds`).

    Also used by `lantern task estimate`. A length of 0 is left out: it only says "within the minute", and without a run log
    (which isn't shared) a task that was finished without being started looks the same.

    Args:
        project: The project.

    Returns:
        Size name (e.g. "4h"; a task written with an older name counts under the new one, "?" without a size)
        → hours of each finished task.

    Example:
        >>> task_durations(project)["4h"]  # doctest: +SKIP
        [1.5, 2.0]
    """
    out: dict[str, list[float]] = defaultdict(list)
    log = task_log(load_runs(project))
    for w in project.work_dirs(include_archive=True):
        tf = project.doc_path(w, "tasks")
        if not tf.exists():
            continue
        for t in parse_tasks(read(tf), project.names):
            seconds = task_seconds(t, log)
            if seconds:
                role = size_role(project.enums, t.size)
                out[project.enums.value("size", role) if role else t.size or "?"].append(seconds / 3600)
    return out


def summary(project: Project) -> dict[str, Any]:
    """Summarize the run log and task times.

    Args:
        project: The project.

    Returns:
        turns, skill_runs, by_skill and by_model (count, median minutes, average tool calls, average tokens: fresh input plus output),
        close_quality and by_config (count, percent closed without errors, average warnings),
        task_hours (size → count and median hours), components (what the sessions started with, see report/components.py)
        and integrations (works with outside systems beside works without, and each system, see report/integration.py).

    Example:
        >>> summary(project)["skill_runs"]  # doctest: +SKIP
        12
    """
    runs = load_runs(project)
    turns = [r for r in runs if r.get("kind") == "turn"]
    skills = [r for r in runs if r.get("kind") == "skill"]
    by_skill: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in turns:
        by_skill[str(r.get("skill") or msg("(no skill)"))].append(r)
    by_model: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in turns:
        by_model[str(r.get("model") or "?")].append(r)
    closes: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in skills:
        closes[str(r.get("skill"))].append(r)
    by_config: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in skills:
        if r.get("config"):
            by_config[json.dumps(r["config"], ensure_ascii=False, sort_keys=True)].append(r)

    def agg(items: list[dict[str, Any]]) -> dict[str, Any]:
        mins = [m for m in (_minutes(r) for r in items) if m is not None]
        calls = [int(r.get("tool_calls") or 0) for r in items]
        # turns written before tokens were logged have none: they stay out of the average instead of counting as zero
        spent = [
            int(r["tokens"].get("input") or 0) + int(r["tokens"].get("output") or 0) for r in items if isinstance(r.get("tokens"), dict)
        ]
        return {
            "n": len(items),
            "median_min": round(median(mins), 1) if mins else None,
            "avg_tools": round(float(mean(calls)), 1) if calls else None,
            "avg_tokens": round(mean(spent)) if spent else None,
        }

    def quality(items: list[dict[str, Any]]) -> dict[str, Any]:
        errs = [int((r.get("check") or {}).get("error", 0)) for r in items]
        warns = [int((r.get("check") or {}).get("warn", 0)) for r in items]
        clean = sum(1 for e in errs if e == 0)
        return {
            "n": len(items),
            "clean_rate": round(100 * clean / len(items)) if items else None,
            "avg_warn": round(float(mean(warns)), 1) if warns else None,
        }

    durations = task_durations(project)
    uses = integration.all_uses(runs)
    return {
        "turns": len(turns),
        "skill_runs": len(skills),
        "by_skill": {k: agg(v) for k, v in sorted(by_skill.items())},
        "by_model": {k: agg(v) for k, v in sorted(by_model.items())},
        "close_quality": {k: quality(v) for k, v in sorted(closes.items())},
        "by_config": {k: quality(v) for k, v in by_config.items()},
        "task_hours": {k: {"n": len(v), "median_h": round(median(v), 2)} for k, v in sorted(durations.items())},
        "components": components.usage(runs),
        "integrations": {"compare": integration.compare(uses), "systems": integration.by_system(uses)},
    }


def markdown(project: Project) -> str:
    """Write the evaluation as Markdown tables for the report.

    Args:
        project: The project.

    Returns:
        The tables; a short note when there is no run log yet.

    Example:
        >>> markdown(project).splitlines()[0]  # doctest: +SKIP
        '실행 기록: 대화 턴 40개 · 스킬 마무리 12개'
    """
    s = summary(project)
    if not s["turns"] and not s["skill_runs"]:
        return msg("_No run records yet (.lantern/runs.jsonl) — they build up as skills are used._")
    out = [msg("Run records: {turns} conversation turns · {skill_runs} skill wrap-ups", turns=s["turns"], skill_runs=s["skill_runs"]), ""]

    def table(title: str, head: tuple[str, ...], rows: list[tuple[Any, ...]]) -> None:
        if not rows:
            return
        out.extend([f"**{title}**", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)])
        out.extend("| " + " | ".join("—" if v is None else str(v) for v in r) + " |" for r in rows)
        out.append("")

    table(
        msg("Cost by skill"),
        (msg("Skill"), msg("Turns"), msg("Median time (min)"), msg("Avg tool calls"), msg("Avg tokens")),
        [(k, v["n"], v["median_min"], v["avg_tools"], v["avg_tokens"]) for k, v in s["by_skill"].items()],
    )
    table(
        msg("Cost by model"),
        (msg("Model"), msg("Turns"), msg("Median time (min)"), msg("Avg tool calls"), msg("Avg tokens")),
        [(k, v["n"], v["median_min"], v["avg_tools"], v["avg_tokens"]) for k, v in s["by_model"].items()],
    )
    table(
        msg("Wrap-up quality (format check at close)"),
        (msg("Skill"), msg("Runs"), msg("Finished without errors (%)"), msg("Avg warnings")),
        [(k, v["n"], v["clean_rate"], v["avg_warn"]) for k, v in s["close_quality"].items()],
    )
    if len(s["by_config"]) > 1:
        table(
            msg("Results by setup — which settings helped"),
            (msg("Setup"), msg("Runs"), msg("Finished without errors (%)"), msg("Avg warnings")),
            [
                (", ".join(f"{k}={v}" for k, v in json.loads(c).items() if v is not None), v["n"], v["clean_rate"], v["avg_warn"])
                for c, v in s["by_config"].items()
            ],
        )
    table(
        msg("Actual time by task size"),
        (msg("Size"), msg("Tasks done"), msg("Median time (h)")),
        [(k, v["n"], v["median_h"]) for k, v in s["task_hours"].items()],
    )
    _integration_tables(s["integrations"], table, out)
    found = s["components"]
    counted = [r for r in found["rows"] if r["kind"] in components.CALL_KINDS]
    table(
        msg("Components the AI tool started with — how often their MCP tools were called"),
        (msg("Kind"), msg("Name"), msg("Sessions"), msg("Sessions with calls"), msg("MCP tool calls"), msg("MCP tool failures")),
        [
            (components.kind_label(r["kind"], project.enums), r["name"], r["sessions"], r["sessions_with_calls"], r["calls"], r["failures"])
            for r in counted
        ],
    )
    if counted:
        out.extend(
            [
                msg(
                    "_Only MCP tools are counted: the calls that worked, and the calls that failed in their own column. "
                    "Skills, hooks and what else a plugin brings are not, "
                    "and 0 calls only says the tools were not used in the recorded sessions._"
                ),
                "",
            ]
        )
    others = components.other_counts(found["rows"])
    if others:
        listed = " · ".join(msg("{kind}: {count}", kind=components.kind_label(k, project.enums), count=n) for k, n in others.items())
        out.extend([msg("Also listed — {items} (the names are in `lantern eval --json`)", items=listed), ""])
    if found["unlisted"]["turns"] and found["rows"]:
        out.extend(
            [
                msg(
                    "_{turns} turns of {sessions} sessions have no component list, so their calls are not counted above "
                    "(a session from before the lists were kept, or one another version of lantern logged)._",
                    turns=found["unlisted"]["turns"],
                    sessions=found["unlisted"]["sessions"],
                ),
                "",
            ]
        )
    table(
        msg("Changes between sessions"),
        (msg("When"), msg("Change"), msg("Kind"), msg("Name")),
        [
            (
                c["at"],
                msg("Added") if c["change"] == "added" else msg("Removed"),
                components.kind_label(c["kind"], project.enums),
                c["name"],
            )
            for c in found["changes"]
        ],
    )
    return "\n".join(out).rstrip()


def _integration_tables(
    found: dict[str, Any], table: Callable[[str, tuple[str, ...], list[tuple[Any, ...]]], None], out: list[str]
) -> None:
    """Add the outside-systems tables: works with them beside works without, then each system."""
    if not found["systems"]:
        return
    label = {
        integration.WITH: msg("With outside systems"),
        integration.ONLY: msg("LanternSpec only"),
        integration.UNKNOWN: msg("Unknown (older log)"),
    }
    table(
        msg("Outside systems — works done with them beside works done without (medians per work)"),
        (
            msg("Works"),
            msg("Count"),
            msg("Wall time (min)"),
            msg("AI worked (min)"),
            msg("Outside calls (min)"),
            msg("Waited on outside (min)"),
            msg("Waited on a person (min)"),
            msg("Avg failed calls"),
            msg("First-try pass (%)"),
            msg("Avg review rounds"),
        ),
        [
            (
                label[g],
                v["works"],
                v["wall_min"],
                v["worked_min"],
                v["calls_min"],
                v["waited_min"],
                v["person_min"],
                v["failures"],
                v["first_try"],
                v["review_rounds"],
            )
            for g, v in found["compare"].items()
        ],
    )
    table(
        msg("Each outside system"),
        (msg("System"), msg("Works"), msg("Calls"), msg("Failed"), msg("Failed (%)"), msg("Avg call (s)"), msg("Waited on it (min)")),
        [
            (k, v["works"], v["calls"], v["failures"], v["failure_rate"], v["avg_call_s"], v["waited_min"])
            for k, v in found["systems"].items()
        ],
    )
    out.extend(
        [
            msg(
                "_A work counts every turn between its first task start and its last task finish, in every session and checkout; "
                "a gap before a turn an outside system opened is waiting on it (lantern.yaml `integrations`)._"
            ),
            "",
        ]
    )
