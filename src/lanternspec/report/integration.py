"""Add up, per work, what the agents did with outside systems — so a work done with them can be compared with one done without.

A work's span runs from its first task start to its last task finish (the `task` lines of the run log). Every turn
of every session and checkout that overlaps that span counts for the work: the time the AI worked, the calls to each
outside system (lantern.yaml `integrations`) with their time, and the gaps between turns — a gap before a turn an
outside system opened is time spent waiting on that system, any other gap is time spent waiting on a person.

One `/l-build` is often a single turn that opens before the first task starts and ends after the last one is done, so
a turn over an edge of the span counts for the part inside it. The log keeps calls and failures per turn, not per
moment, so those count whole: they can include a few made just before or after the span.

Two works built at the same time share their turns; the numbers are for comparing ways of working, not for billing.

Responsibilities:
    - one work's summary from the run-log lines (a pure function)
    - every work's summary, and the groups `lantern eval` compares: with outside systems · LanternSpec only · unknown

Not here:
    - recognising an outside system → tools/integrations.py
    - writing the lines → tools/runlog.py
    - the AI retro line for it → report/retro.py
"""

from __future__ import annotations

import datetime as _dt
from collections import defaultdict
from dataclasses import dataclass, field
from statistics import mean, median
from typing import Any

WITH, ONLY, UNKNOWN = "with", "only", "unknown"


@dataclass
class WorkUse:
    """What one work's span holds.

    Attributes:
        work: "W-032".
        start: The first task start.
        end: The last task finish.
        known: Whether the run log was written by a version that records outside systems (its task lines say
            which checkout wrote them); an older log can't tell "none" from "not recorded".
        worked: Seconds the AI worked inside the span (the turns added up, over every session).
        waited_person: Seconds between turns a person opened.
        waited: Outside system → seconds between turns that system opened.
        systems: Outside system → {"calls", "failures", "ms"}.
        under: The outside systems a session or a task command of the work ran under.
        failures: Every failed tool call, outside or not.
        first_tries: (passed on the first try, tried) over the acceptance criteria of its loops.
        review_rounds: How many review rounds it had.
        checkouts: The checkouts that wrote its turns ("" is the main checkout).
    """

    work: str
    start: _dt.datetime
    end: _dt.datetime
    known: bool = False
    worked: int = 0
    waited_person: int = 0
    waited: dict[str, int] = field(default_factory=dict)
    systems: dict[str, dict[str, int]] = field(default_factory=dict)
    under: list[str] = field(default_factory=list)
    failures: int = 0
    first_tries: tuple[int, int] = (0, 0)
    review_rounds: int = 0
    checkouts: list[str] = field(default_factory=list)

    @property
    def involved(self) -> list[str]:
        """Every outside system the work touched: ran under, called, or was woken by."""
        return sorted(set(self.under) | set(self.systems) | set(self.waited))

    @property
    def group(self) -> str:
        """The comparison group: WITH (outside systems), ONLY (LanternSpec only) or UNKNOWN (an older log)."""
        if self.involved:
            return WITH
        return ONLY if self.known else UNKNOWN

    @property
    def wall(self) -> int:
        """Seconds from the first task start to the last task finish."""
        return int((self.end - self.start).total_seconds())


def _at(text: Any) -> _dt.datetime | None:
    """A run-log time as a naive local datetime; None when missing or unreadable."""
    if not text:
        return None
    try:
        return _dt.datetime.fromisoformat(str(text)).replace(tzinfo=None)
    except ValueError:
        return None


def _gap(a: _dt.datetime, b: _dt.datetime) -> int:
    return max(0, int((b - a).total_seconds()))


def work_use(runs: list[dict[str, Any]], work: str) -> WorkUse | None:
    """Add up what one work's span holds.

    Args:
        runs: The run-log lines (report/evaluate.py load_runs), with the turns still running when they should count
            (tools/runlog.py open_turns).
        work: The work, e.g. "W-032".

    Returns:
        The summary; None when the work has no finished task in the log.

    Example:
        >>> runs = [
        ...     {"kind": "task", "event": "start", "work": "W-1", "at": "2026-12-09T23:00:00", "checkout": ""},
        ...     {"kind": "turn", "session": "s", "start": "2026-12-09T23:00:10", "end": "2026-12-09T23:01:10"},
        ...     {"kind": "turn", "session": "s", "start": "2026-12-09T23:41:10", "end": "2026-12-09T23:42:10",
        ...      "trigger": "hide", "integrations": {"hide": {"calls": 2, "failures": 0, "ms": 3000}}},
        ...     {"kind": "task", "event": "done", "work": "W-1", "at": "2026-12-09T23:45:00", "checkout": ""},
        ... ]
        >>> use = work_use(runs, "W-1")
        >>> (use.group, use.worked, use.waited, use.systems["hide"]["calls"])
        ('with', 120, {'hide': 2400}, 2)
    """
    tasks = [r for r in runs if r.get("kind") == "task" and r.get("work") == work]
    starts = [t for r in tasks if r.get("event") == "start" and (t := _at(r.get("at")))]
    ends = [t for r in tasks if r.get("event") == "done" and (t := _at(r.get("at")))]
    if not starts or not ends:
        return None
    use = WorkUse(work, min(starts), max(ends), known=any("checkout" in r for r in tasks))
    under = {s for r in tasks for s in r.get("under") or []}
    by_session: dict[str, list[tuple[_dt.datetime, _dt.datetime, dict[str, Any]]]] = defaultdict(list)
    for r in runs:
        if r.get("kind") != "turn":
            continue
        a, b = _at(r.get("start")), _at(r.get("end"))
        if a and b and a <= use.end and b >= use.start:
            by_session[str(r.get("session") or "")].append((max(a, use.start), min(b, use.end), r))
    checkouts: set[str] = set()
    for turns in by_session.values():
        turns.sort(key=lambda t: t[0])
        for i, (a, b, r) in enumerate(turns):
            use.worked += _gap(a, b)
            use.failures += sum(int(n) for n in (r.get("failures") or {}).values())
            checkouts.add(str(r.get("checkout") or ""))
            for system, counts in (r.get("integrations") or {}).items():
                total = use.systems.setdefault(system, {"calls": 0, "failures": 0, "ms": 0})
                for key in total:
                    total[key] += int(counts.get(key) or 0)
            if i:
                gap = _gap(turns[i - 1][1], a)
                if r.get("trigger"):
                    use.waited[r["trigger"]] = use.waited.get(r["trigger"], 0) + gap
                else:
                    use.waited_person += gap
    sessions = set(by_session)
    under |= {s for r in runs if r.get("kind") == "session" and r.get("session") in sessions for s in r.get("under") or []}
    use.under = sorted(under)
    use.checkouts = sorted(checkouts)
    first: dict[tuple[str, str], bool] = {}
    for r in runs:
        if r.get("kind") == "attempt" and r.get("work") == work and int(r.get("attempt") or 0) == 1:
            first[(str(r.get("run")), str(r.get("ac")))] = r.get("result") == "pass"
    use.first_tries = (sum(first.values()), len(first))
    use.review_rounds = sum(1 for r in runs if r.get("kind") == "review" and r.get("work") == work)
    return use


def all_uses(runs: list[dict[str, Any]]) -> list[WorkUse]:
    """Add up every work that has a finished task in the log.

    Args:
        runs: The run-log lines.

    Returns:
        One summary per work, by work ID.

    Example:
        >>> all_uses([])
        []
    """
    works = sorted({str(r["work"]) for r in runs if r.get("kind") == "task" and r.get("work")})
    return [u for w in works if (u := work_use(runs, w))]


def _minutes(values: list[int]) -> float | None:
    return round(median(values) / 60, 1) if values else None


def compare(uses: list[WorkUse]) -> dict[str, dict[str, Any]]:
    """Put works with outside systems beside works without, by the medians `lantern eval` shows.

    Args:
        uses: The works (all_uses).

    Returns:
        Group ("with" · "only" · "unknown") → works, median minutes (wall · worked · outside calls · outside wait ·
        person wait), average failed calls, first-try pass percent and average review rounds; groups with no work
        are left out.

    Example:
        >>> use = WorkUse("W-1", _dt.datetime(2026, 12, 9, 23), _dt.datetime(2026, 12, 10), known=True, worked=600)
        >>> compare([use])["only"]["worked_min"]
        10.0
    """
    groups: dict[str, list[WorkUse]] = defaultdict(list)
    for u in uses:
        groups[u.group].append(u)
    out: dict[str, dict[str, Any]] = {}
    for name in (WITH, ONLY, UNKNOWN):
        items = groups.get(name) or []
        if not items:
            continue
        passed, tried = sum(u.first_tries[0] for u in items), sum(u.first_tries[1] for u in items)
        out[name] = {
            "works": len(items),
            "wall_min": _minutes([u.wall for u in items]),
            "worked_min": _minutes([u.worked for u in items]),
            "calls_min": _minutes([sum(c["ms"] for c in u.systems.values()) // 1000 for u in items]),
            "waited_min": _minutes([sum(u.waited.values()) for u in items]),
            "person_min": _minutes([u.waited_person for u in items]),
            "failures": round(float(mean(u.failures for u in items)), 1),
            "first_try": round(100 * passed / tried) if tried else None,
            "review_rounds": round(float(mean(u.review_rounds for u in items)), 1),
        }
    return out


def by_system(uses: list[WorkUse]) -> dict[str, dict[str, Any]]:
    """Sum each outside system over the works.

    Args:
        uses: The works (all_uses).

    Returns:
        System → works, calls, failures, failure percent, average seconds per call (None when no time was given),
        total minutes waited on it.

    Example:
        >>> day = _dt.datetime(2026, 12, 9)
        >>> use = WorkUse("W-1", day, day, systems={"hide": {"calls": 3, "failures": 1, "ms": 6000}})
        >>> by_system([use])["hide"]["failure_rate"]
        25
    """
    out: dict[str, dict[str, Any]] = {}
    for u in uses:
        for system in u.involved:
            s = out.setdefault(system, {"works": 0, "calls": 0, "failures": 0, "ms": 0, "waited": 0})
            s["works"] += 1
            counts = u.systems.get(system) or {}
            for key in ("calls", "failures", "ms"):
                s[key] += int(counts.get(key) or 0)
            s["waited"] += u.waited.get(system, 0)
    for s in out.values():
        made = s["calls"] + s["failures"]
        s["failure_rate"] = round(100 * s["failures"] / made) if made else None
        s["avg_call_s"] = round(s["ms"] / made / 1000, 1) if made and s["ms"] else None
        s["waited_min"] = round(s.pop("waited") / 60, 1)
        s.pop("ms")
    return dict(sorted(out.items()))
