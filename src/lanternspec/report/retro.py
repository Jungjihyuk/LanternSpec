"""The AI retro: an entry per criterion or check that failed its first try, per thing the AI got stuck on, per outside system used.

The facts of an entry (time · work · tries · result · run, plus a `detail` sub-bullet of what failed or was flagged) are
written by code from the run log when a loop or review ends. The judgment (`judgment` sub-bullet: weakness · remedy ·
hypothesis · suggestion) is filled by the AI through `lantern retro judge`, which only accepts the values in enums.yaml,
and a person confirms it. The file is one per month: `4. 운영 기록/AI 회고/YYYY-MM.md`.

    - **09:31 W-012** (로그인) · AC-2 [시도:: 3] [결과:: 통과] [실행:: a1b2c3d4]
      - **내용:** tests/test_login.py::test_expired: AssertionError: 500 != 401
      - **판단:** [약점:: 명세] [보완:: LanternSpec] 가설: … / 제안: … [확인:: ✅]

A stuck entry is the AI's own note (`lantern retro note`), in any way of building: nothing measured it, so it has no tries or result.

    - **18:59 W-005** (DB) · [막힘:: 자동 커밋 연결이 아니면 멈춘다] [할 일:: W-005-T02] [해결:: isolation_level=None] [실행:: n-1a2b3c4d]

A stuck entry an outside system caused names it (`lantern retro note … --integration hide`): `[연동:: hide]`.

An outside-system entry is written by code once a work's tasks are all done, one per system the work ran under,
called or was woken by (lantern.yaml `integrations`): its facts are summed from the run log (report/integration.py).

    - **00:19 W-032** (프로필) · [연동:: hide] [실행:: x-W-032-hide]
      - **내용:** 호출 14 · 실패 1 · 호출에 3분 · 기다림 52분 · AI가 일함 20분 · 전체 75분

Legacy single-line rows written by earlier versions are still parsed cleanly.

Responsibilities:
    - work out the rows of a finished loop or review from its run-log lines (pure functions)
    - read and write the monthly file: entries under a date heading, and the summary section
    - write an entry for what the AI got stuck on
    - write an entry per outside system once a work's tasks are all done
    - judge · confirm a row, list the unconfirmed rows
    - find the values and fields of a row that the lists and names do not know

Not here:
    - the loop's facts and the run-log format → work/loop.py · tools/runlog.py
    - turning the problems into check findings → check/check_docs.py
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..core import sections
from ..core.enums import Enums
from ..core.messages import msg
from ..core.names import Names
from ..core.project import Project, now_iso, read, write
from ..core.taskfile import ATTR, find_task, parse_tasks
from ..work.scaffold import create_from_template
from .integration import WorkUse

ROW = re.compile(r"^- (?:\*\*)?(\d{2}:\d{2}) (W-\d{3,})(?:\*\*)?(?:\s+\(([^)]+)\))?(?:\s+·)?\s+(.*)$")
SUB = re.compile(r"^\s{2,}-\s+(.*)$")
SUB_LABEL = re.compile(r"^(?:\*\*([^:*]+):\*\*|([^:\[\]]+):)\s*(.*)$")
DAY = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")
TARGET = re.compile(r"^(W-\d{3,})(-T\d{2,})?$")
MONTH_FILE = re.compile(r"^\d{4}-\d{2}\.md$")
CONFIRMED = "✅"
DETAIL_LIMIT = 160
NON_INLINE_ROLES = ("hypothesis", "suggestion", "detail", "judgment")


@dataclass
class Row:
    """One retro entry.

    Attributes:
        date: The day it is under, "2026-11-20".
        time: "09:31".
        work: "W-012".
        key: The criterion ("AC-2"), or for a check the name of the check as written (`[검증:: 전체 테스트]`);
            for a stuck line the name of its field ("막힘").
        is_check: Whether the key is a check rather than a criterion.
        tries: How many tries (rounds, for a check) it took or were made; 0 for a stuck line.
        result: The result as written ("통과" · "중단"); "" for a stuck line.
        run: The loop run it came from; an ID of its own for a stuck line.
        weakness: Judgment: why the first try was blocked; "" until judged.
        remedy: Judgment: where fixing it helps.
        hypothesis: Judgment: the guess, one line.
        suggestion: Judgment: what to change, one line.
        confirmed: Whether a person confirmed the judgment.
        other: Fields on the line that this module does not know, kept as written.
        line: The 0-based start line in the file; -1 for a row not in a file yet.
        stuck: What the AI got stuck on; "" when the line is not a stuck line.
        solved: How it got past it; "" when it did not, or not yet.
        task: The task it got stuck in ("W-005-T02"); "" when only the work is known.
        title: The work's short title (from its folder name), e.g. "로그인"; "" when unknown.
        detail: Fact summary of what failed or was flagged, one line; "" when none.
        integration: The outside system the row is about (an outside-system row, whose key is the system) or that
            caused what the AI got stuck on (a stuck row); "" when none.
        end_line: The 0-based exclusive end line in the file; -1 when not in a file yet.

    Example:
        >>> Row("2026-11-20", "09:31", "W-012", "AC-2", False, 3, "통과", "a1b2").confirmed
        False
    """

    date: str
    time: str
    work: str
    key: str
    is_check: bool
    tries: int
    result: str
    run: str
    weakness: str = ""
    remedy: str = ""
    hypothesis: str = ""
    suggestion: str = ""
    confirmed: bool = False
    other: list[str] = field(default_factory=list)
    line: int = -1
    stuck: str = ""
    solved: str = ""
    task: str = ""
    title: str = ""
    detail: str = ""
    end_line: int = -1
    integration: str = ""

    @property
    def judged(self) -> bool:
        """Whether the judgment fields are filled."""
        return bool(self.weakness and self.remedy and self.hypothesis)


def _clean(text: str, names: Names) -> str:
    """One line a row can hold: no line breaks, no brackets or ` / ` or label words (`가설:` · `제안:`) that would read back as a field."""
    text = text.replace("[", "(").replace("]", ")").replace(" / ", " · ")
    for label in (names.retro_attr("hypothesis"), names.retro_attr("suggestion")):
        text = text.replace(f"{label}:", f"{label} -")
    return re.sub(r"\s+", " ", text).strip()


def _clean_detail(text: str) -> str:
    """One short line for a factual detail sub-bullet."""
    one = re.sub(r"\s+", " ", text).strip()
    return one if len(one) <= DETAIL_LIMIT else one[: DETAIL_LIMIT - 1].rstrip() + "…"


def _work_title(project: Project, work_id: str) -> str:
    """Short title of a work from its folder name (`W-012 로그인` → `로그인`), safe inside parentheses."""
    folder = project.find_work(work_id)
    if folder is None:
        return ""
    title = folder.name.removeprefix(work_id).strip()
    return re.sub(r"\s+", " ", title.replace("(", " ").replace(")", " ")).strip()


def _suite_detail(start: dict[str, Any], end: dict[str, Any]) -> str:
    """One-line fact summary for a failed whole-suite round."""
    parts: list[str] = []
    cmd = str((start.get("settings") or {}).get("test") or "").strip()
    if cmd:
        parts.append(cmd)
    unpassed = [str(x) for x in (end.get("unpassed") or []) if x]
    if unpassed:
        parts.append(msg("unpassed {acs}", acs=", ".join(unpassed)))
    if code := end.get("exit"):
        parts.append(msg("exit code {code}", code=code))
    return _clean_detail(" · ".join(parts))


def _invalid_detail(end: dict[str, Any]) -> str:
    """One-line fact summary for an invalid-pass round."""
    parts: list[str] = []
    for v in end.get("violations") or []:
        kind, path = str(v.get("kind") or ""), str(v.get("path") or "")
        if kind == "test":
            parts.append(msg("test file changed: {path}", path=path))
        elif kind == "config":
            parts.append(msg("test config changed: {path}", path=path))
        elif kind == "count":
            parts.append(msg("test count dropped: {path}", path=path))
        elif path or kind:
            parts.append(f"{kind}: {path}".strip(": "))
    return _clean_detail(" · ".join(parts))


def rows_from_run(lines: list[dict[str, Any]], enums: Enums) -> list[Row]:
    """Work out the retro rows of a loop run from its run-log lines.

    A criterion that passed on its first try leaves no row; one that passed later leaves a row with the number of
    tries; one that never passed leaves a stopped row. A round that failed on the whole suite, or that was
    invalid, leaves one row per kind. Nothing is made while the loop is still going, and nothing for criteria
    judged by the whole suite (no `build.test_one`): their tries say nothing about one criterion.

    Args:
        lines: The start line and the attempt and round lines of one run, in order (`loop.last_run`).
        enums: The project's lists (the result and check names).

    Returns:
        The rows, criteria first; empty when the loop has not ended.

    Example:
        >>> from lanternspec.core.enums import load
        >>> tries = [{"kind": "attempt", "ac": "AC-1", "result": "fail", "scope": "one", "at": "2026-11-20T09:31:00+09:00"},
        ...          {"kind": "attempt", "ac": "AC-1", "result": "pass", "scope": "one", "at": "2026-11-20T09:40:00+09:00"},
        ...          {"kind": "loop", "event": "end", "result": "passed", "at": "2026-11-20T09:41:00+09:00"}]
        >>> [(r.key, r.tries, r.result) for r in rows_from_run(tries, load())]
        [('AC-1', 2, '통과')]
    """
    from ..work.loop import FAILED, INVALID, LIMIT, PASS, PASSED, stopped

    body = [r for r in lines if r.get("event") != "start"]
    ends = [r for r in body if r.get("event") == "end"]
    if not body or not (stopped(body) or (ends and ends[-1].get("result") == PASSED)):
        return []
    work, run = str(lines[0].get("work") or ""), str(lines[0].get("run") or "")
    date = str(body[-1].get("at") or "")[:10]
    passed, stopped_ = enums.value("retro_result", "passed"), enums.value("retro_result", "stopped")
    rows: list[Row] = []
    by_ac: dict[str, list[dict[str, Any]]] = {}
    for r in body:
        if r.get("kind") == "attempt" and r.get("scope", "one") == "one" and r.get("result") != LIMIT:
            by_ac.setdefault(str(r["ac"]), []).append(r)
    for ac, tries in by_ac.items():
        done = tries[-1]["result"] == PASS
        if tries[0]["result"] == PASS and done:
            continue  # passed at once and stayed passed: nothing to look back on
        failed = next((str(t.get("failed_check") or "") for t in reversed(tries) if t.get("failed_check")), "")
        rows.append(
            Row(
                date,
                str(tries[0].get("at") or "")[11:16],
                work,
                ac,
                False,
                len(tries),
                passed if done else stopped_,
                run,
                detail=_clean_detail(failed),
            )
        )
    for kind, result in (("suite", FAILED), ("invalid", INVALID)):
        bad = [i for i, e in enumerate(ends) if e.get("result") == result and (result == INVALID or e.get("exit"))]
        if not bad:
            continue
        later_pass = any(e.get("result") == PASSED for e in ends[bad[-1] + 1 :])  # the order of the rounds, not their clock
        tries = len(bad) + (1 if later_pass else 0)  # like a criterion: the try that passed is a try too
        last_bad = ends[bad[-1]]
        detail = _suite_detail(lines[0], last_bad) if kind == "suite" else _invalid_detail(last_bad)
        rows.append(
            Row(
                date,
                str(ends[bad[0]].get("at") or "")[11:16],
                work,
                enums.value("retro_check", kind),
                True,
                tries,
                passed if later_pass else stopped_,
                run,
                detail=detail,
            )
        )
    return rows


def rows_from_review(rounds: list[Any], work: str, ended: bool, enums: Enums) -> list[Row]:
    """Work out the retro row of a work's review: one `[검증:: 구현 검토]` row when a round found issues and the review is over.

    Args:
        rounds: The review rounds (`work.review.Round`), oldest first.
        work: The work, e.g. "W-012".
        ended: Whether the review is over (the last round found nothing, or no round remains).
        enums: The project's lists (the result and check names).

    Returns:
        The row, with the number of rounds as its tries, the last round with issues summarized in `detail`,
        and "통과" when the last round was clean, else "중단"; empty when the review is not over or no round found an issue.

    Example:
        >>> from lanternspec.core.enums import load
        >>> from lanternspec.work.review import Round
        >>> found = Round(1, "2026-11-20T09:00:00+09:00", "m", 5, 2, 0, ["x"], "r1", "hook")
        >>> clean = Round(2, "2026-11-20T09:30:00+09:00", "m", 5, 0, 0, [], "r1", "hook")
        >>> done = [found, clean]
        >>> [(r.key, r.tries, r.result, r.detail) for r in rows_from_review(done, "W-1", True, load())]
        [('구현 검토', 2, '통과', 'x')]
    """
    first = next((r for r in rounds if r.issues), None)
    if not ended or first is None:
        return []
    last_bad = next(r for r in reversed(rounds) if r.issues)
    issues = [str(x).strip() for x in (last_bad.issue_list or []) if str(x).strip()]
    detail = ""
    if issues:
        head = _clean_detail(issues[0])
        detail = msg("{first} (+{more} more)", first=head, more=len(issues) - 1) if len(issues) > 1 else head
    result = "passed" if not rounds[-1].issues else "stopped"
    return [
        Row(
            first.at[:10],
            first.at[11:16],
            work,
            enums.value("retro_check", "review"),
            True,
            len(rounds),
            enums.value("retro_result", result),
            first.run,
            detail=detail,
        )
    ]


# --------------------------------------------------------------------------- reading and writing a line


def rows_from_use(use: WorkUse, now: str) -> list[Row]:
    """Work out one row per outside system a work used, from its sums in the run log.

    Args:
        use: The work's sums (report/integration.py work_use).
        now: The time to write the rows at (ISO).

    Returns:
        One row per system, its facts in `detail`; empty when the work used none.

    Example:
        >>> import datetime as dt
        >>> use = WorkUse("W-1", dt.datetime(2026, 12, 9, 23), dt.datetime(2026, 12, 10, 0, 15), worked=1200,
        ...               systems={"hide": {"calls": 14, "failures": 1, "ms": 180000}}, waited={"hide": 3120})
        >>> row = rows_from_use(use, "2026-12-10T00:19:00")[0]
        >>> (row.key, row.integration, row.run, row.detail)
        ('hide', 'hide', 'x-W-1-hide', '호출 14 · 실패 1 · 호출에 3분 · 기다림 52분 · AI가 일함 20분 · 전체 75분')
    """
    out = []
    for system in use.involved:
        counts = use.systems.get(system) or {}
        detail = msg(
            "{calls} calls · {failed} failed · {call_min} min in calls · {wait_min} min waiting on it · "
            "{worked_min} min AI worked · {wall_min} min in all",
            calls=counts.get("calls", 0),
            failed=counts.get("failures", 0),
            call_min=round(counts.get("ms", 0) / 60000),
            wait_min=round(use.waited.get(system, 0) / 60),
            worked_min=round(use.worked / 60),
            wall_min=round(use.wall / 60),
        )
        out.append(
            Row(
                date=now[:10],
                time=now[11:16],
                work=use.work,
                key=system,
                is_check=False,
                tries=0,
                result="",
                run=re.sub(r"\s+", "_", f"x-{use.work}-{system}"),
                detail=detail,
                integration=system,
            )
        )
    return out


def parse_row(line: str, date: str, names: Names, line_no: int = -1) -> Row | None:
    """Read one retro entry (a single legacy line or a header line with indented sub-bullets).

    Args:
        line: One retro entry (single line or multi-line block joined by newlines).
        date: The day heading it is under.
        names: The project's names (the field names).
        line_no: Its 0-based start line in the file.

    Returns:
        The row; None when the header line is not a row.

    Example:
        >>> from lanternspec.core.names import load
        >>> line = "- 09:31 W-012 AC-2 [시도:: 3] [결과:: 통과] [실행:: a1b2] 가설: 문구가 없었다 / 제안: 칸을 더한다"
        >>> row = parse_row(line, "2026-11-20", load("ko"))
        >>> (row.key, row.tries, row.result, row.hypothesis, row.suggestion)
        ('AC-2', 3, '통과', '문구가 없었다', '칸을 더한다')
    """
    block = line.split("\n")
    m = ROW.match(block[0])
    if not m:
        return None
    title = (m.group(3) or "").strip()
    rest = m.group(4)
    key = ""
    if ac := re.match(r"(AC-\d+)(?:\s+·)?\s+(.*)$", rest):
        key, rest = ac.group(1), ac.group(2)
    fields: dict[str, str] = {}
    other: list[str] = []

    def _collect(chunk: str) -> str:
        for name, value in ATTR.findall(chunk):
            role = names.retro_attr_role(name.strip())
            if role in names.table["retro_attrs"] and role not in NON_INLINE_ROLES:
                fields[role] = value.strip()
            else:
                other.append(f"[{name.strip()}:: {value.strip()}]")
        return ATTR.sub("", chunk).strip()

    text_parts = [_collect(rest)]
    detail = ""
    for sub in block[1:]:
        sm = SUB.match(sub)
        if not sm:
            continue
        body = sm.group(1).strip()
        if lm := SUB_LABEL.match(body):
            label = (lm.group(1) or lm.group(2) or "").strip()
            sub_body = lm.group(3).strip()
            if names.retro_attr_role(label) == "detail":
                detail = sub_body
                continue
            if names.retro_attr_role(label) == "judgment":
                text_parts.append(_collect(sub_body))
                continue
        text_parts.append(_collect(body))

    text = " ".join(p for p in text_parts if p)
    hyp, sug = re.escape(names.retro_attr("hypothesis")), re.escape(names.retro_attr("suggestion"))
    h = re.search(rf"{hyp}:\s*(.*?)\s*(?:/\s*{sug}:|$)", text)
    s = re.search(rf"{sug}:\s*(.*)$", text)
    is_check = not key and "check" in fields
    stuck = "" if key or is_check else fields.get("stuck", "")
    integration = fields.get("integration", "")
    if not key and not is_check and not stuck:
        key = integration
    tries = fields.get("tries", "")
    return Row(
        date=date,
        time=m.group(1),
        work=m.group(2),
        key=key or fields.get("check", "") or (names.retro_attr("stuck") if stuck else ""),
        is_check=is_check,
        tries=int(tries) if tries.isdigit() else 0,
        result=fields.get("result", ""),
        run=fields.get("run", ""),
        stuck=stuck,
        solved=fields.get("solved", "") if stuck else "",
        task=fields.get("task", "") if stuck else "",
        weakness=fields.get("weakness", ""),
        remedy=fields.get("remedy", ""),
        hypothesis=h.group(1).strip() if h else "",
        suggestion=s.group(1).strip() if s else "",
        confirmed=fields.get("confirmed", "") == CONFIRMED,
        other=other,
        line=line_no,
        title=title,
        detail=detail,
        end_line=line_no + len(block) if line_no >= 0 else -1,
        integration=integration,
    )


def render_row(row: Row, names: Names) -> str:
    r"""Write one retro entry as a header line with optional `detail` and `judgment` sub-bullets.

    Args:
        row: The row.
        names: The project's names (the field names).

    Returns:
        The rendered entry (1 to 3 lines joined by newlines).

    Example:
        >>> from lanternspec.core.names import load
        >>> render_row(Row("2026-11-20", "09:31", "W-012", "AC-2", False, 3, "통과", "a1b2"), load("ko"))
        '- **09:31 W-012** · AC-2 [시도:: 3] [결과:: 통과] [실행:: a1b2]'
    """
    a = names.retro_attr
    head = f"- **{row.time} {row.work}**"
    if row.title:
        head += f" ({row.title})"
    if row.stuck:
        fields = (("stuck", row.stuck), ("task", row.task), ("solved", row.solved), ("integration", row.integration))
        body = [f"[{a(role)}:: {value}]" for role, value in fields if value]
    elif row.integration:
        body = [f"[{a('integration')}:: {row.integration}]"]
    else:
        body = [f"[{a('check')}:: {row.key}]" if row.is_check else row.key]
        body += [f"[{a('tries')}:: {row.tries}]", f"[{a('result')}:: {row.result}]"]
    body.append(f"[{a('run')}:: {row.run}]")
    body += row.other
    lines = [f"{head} · {' '.join(body)}"]
    if row.detail:
        lines.append(f"  - **{a('detail')}:** {row.detail}")
    j_parts: list[str] = []
    if row.weakness:
        j_parts.append(f"[{a('weakness')}:: {row.weakness}]")
    if row.remedy:
        j_parts.append(f"[{a('remedy')}:: {row.remedy}]")
    said = [f"{a(label)}: {value}" for label, value in (("hypothesis", row.hypothesis), ("suggestion", row.suggestion)) if value]
    if said:
        j_parts.append(" / ".join(said))
    if row.confirmed:
        j_parts.append(f"[{a('confirmed')}:: {CONFIRMED}]")
    if j_parts:
        lines.append(f"  - **{a('judgment')}:** {' '.join(j_parts)}")
    return "\n".join(lines)


def parse(text: str, names: Names) -> list[Row]:
    r"""Read every row of a monthly file, each with the day heading it is under and any indented sub-bullets.

    Args:
        text: The whole file.
        names: The project's names.

    Returns:
        The rows in file order.

    Example:
        >>> from lanternspec.core.names import load
        >>> parse("## 2026-11-20\n- 09:31 W-012 AC-2 [시도:: 3] [결과:: 통과] [실행:: a1b2]\n", load("ko"))[0].date
        '2026-11-20'
    """
    rows: list[Row] = []
    date = ""
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        if day := DAY.match(lines[i]):
            date = day.group(1)
            i += 1
            continue
        if ROW.match(lines[i]):
            j = i + 1
            while j < len(lines) and SUB.match(lines[j]):
                j += 1
            if row := parse_row("\n".join(lines[i:j]), date, names, i):
                rows.append(row)
            i = j
            continue
        i += 1
    return rows


# --------------------------------------------------------------------------- the files


def _folder(project: Project) -> Path:
    return project.folder("retro")


def _file(project: Project, date: str) -> Path:
    return _folder(project) / f"{date[:7]}.md"


def all_rows(project: Project) -> list[tuple[Path, Row]]:
    """Read the rows of every monthly file, oldest month first.

    Args:
        project: The project.

    Returns:
        (file, row) pairs.

    Example:
        >>> [row.key for _, row in all_rows(project)]  # doctest: +SKIP
        ['AC-2']
    """
    folder = _folder(project)
    files = sorted(p for p in folder.iterdir() if MONTH_FILE.match(p.name)) if folder.exists() else []
    return [(p, row) for p in files for row in parse(read(p), project.names)]


def summary_lines(rows: list[Row], enums: Enums) -> list[str]:
    """Write the summary of a month: how many rows, confirmed, and the weaknesses and remedies counted.

    Args:
        rows: The month's rows.
        enums: The project's lists (the order of the weaknesses and remedies).

    Returns:
        The lines, each a list item.

    Example:
        >>> from lanternspec.core.enums import load
        >>> rows = [Row("2026-11-20", "09:31", "W-1", "AC-1", False, 2, "통과", "r", "명세", "LanternSpec", "가설", confirmed=True)]
        >>> len(summary_lines(rows, load()))  # the counts, then the weakness, then the remedy
        3
    """
    confirmed = sum(r.confirmed for r in rows)
    out = [
        msg(
            "- {rows} rows · {confirmed} confirmed · {pending} unconfirmed",
            rows=len(rows),
            confirmed=confirmed,
            pending=len(rows) - confirmed,
        )
    ]
    if todo := sum(not r.judged for r in rows):
        out.append(msg("- {count} rows not judged yet", count=todo))
    for label, attr, name in ((msg("Weaknesses"), "weakness", "retro_weakness"), (msg("Remedies"), "remedy", "retro_remedy")):
        known = enums.values(name)
        counts = {v: sum(getattr(r, attr) == v for r in rows) for v in known}
        counts.update({v: sum(getattr(r, attr) == v for r in rows) for v in {getattr(r, attr) for r in rows} - set(known) - {""}})
        items = [f"{v} {n}" for v, n in counts.items() if n]
        if items:
            out.append(f"- {label}: " + " · ".join(items))
    return out


def _rewrite_summary(project: Project, path: Path) -> None:
    text = read(path)
    rows = parse(text, project.names)
    done = (
        None
        if project.names.is_unused("retro_summary")
        else sections.replace(text, project.names.titles("retro_summary"), "\n".join(summary_lines(rows, project.enums)))
    )
    if done is not None and done[0] != text:
        write(path, done[0])


def _add_line(text: str, date: str, line: str) -> str:
    """Put a line at the end of a day's block, making the day heading when the day is new."""
    lines = text.rstrip("\n").split("\n")
    heading = next((i for i, l in enumerate(lines) if (m := DAY.match(l)) and m.group(1) == date), None)
    if heading is None:
        return "\n".join([*lines, "", f"## {date}", line]) + "\n"
    end = next((i for i in range(heading + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    while end > heading + 1 and not lines[end - 1].strip():
        end -= 1
    lines.insert(end, line)
    return "\n".join(lines) + "\n"


def record(project: Project, work_id: str) -> list[Row]:
    """Add a work's retro rows: its latest loop's and review's once each ended, its outside systems' once its tasks are all done.

    Rows already there are left alone.

    Args:
        project: The project.
        work_id: E.g. "W-012".

    Returns:
        The rows added; empty when the loop has not ended or every row is there already.

    Raises:
        ValueError: The work has no loop record, no review and no outside-system rows.

    Example:
        >>> [r.key for r in record(project, "W-012")]  # doctest: +SKIP
        ['AC-2']
    """
    from ..work.loop import last_run
    from ..work.review import rounds, standing

    lines, reviewed, used = last_run(project, work_id), rounds(project, work_id), _integration_rows(project, work_id)
    if not lines and not reviewed and not used:
        raise ValueError(msg("The run log has no loop or review for {work_id}", work_id=work_id))
    over = standing(project, work_id) in ("clean", "limit")
    rows = (rows_from_run(lines, project.enums) if lines else []) + rows_from_review(reviewed, work_id, over, project.enums) + used
    return _add_new(project, work_id, rows)


def record_integrations(project: Project, work_id: str) -> list[Row]:
    """Add a work's outside-system rows once its tasks are all done; rows already there are left alone.

    Args:
        project: The project.
        work_id: E.g. "W-032".

    Returns:
        The rows added; empty when a task is open, the work used no outside system, or the rows are there already.

    Example:
        >>> [r.key for r in record_integrations(project, "W-032")]  # doctest: +SKIP
        ['hide']
    """
    return _add_new(project, work_id, _integration_rows(project, work_id))


def _integration_rows(project: Project, work_id: str) -> list[Row]:
    """The outside-system rows of a work whose tasks are all done; empty otherwise."""
    from ..tools.runlog import open_turns
    from .evaluate import load_runs
    from .integration import work_use

    folder = project.find_work(work_id)
    tasks_doc = project.doc_path(folder, "tasks") if folder else None
    tasks = parse_tasks(read(tasks_doc), project.names) if tasks_doc and tasks_doc.exists() else []
    if not tasks or not all(t.done for t in tasks):
        return []
    # `lantern close` runs inside the turn that built the work, and that turn is not in the log until it ends
    use = work_use(load_runs(project) + open_turns(project), work_id)
    return rows_from_use(use, now_iso()) if use else []


def _add_new(project: Project, work_id: str, rows: list[Row]) -> list[Row]:
    """Write the rows not in the retro yet (by run and key), each with the work's title."""
    title = _work_title(project, work_id)
    for row in rows:
        if not row.title:
            row.title = title
    have = {(r.run, r.key) for _, r in all_rows(project)}
    added = [r for r in rows if (r.run, r.key) not in have]
    for row in added:
        _append(project, row)
    return added


def note(project: Project, target: str, stuck: str, solved: str = "", integration: str = "") -> Row:
    """Write one line for what the AI got stuck on while building, in any way of building (with or without a loop).

    The time, the work and the line's ID are written by code; the two texts are the AI's, so a person confirms the line
    like any other.

    Args:
        project: The project.
        target: The task ("W-005-T02") or the work ("W-005").
        stuck: What it got stuck on, one line.
        solved: How it got past it, one line; empty when it did not.
        integration: The outside system that caused it (a name of lantern.yaml `integrations`); empty when none did.

    Returns:
        The row as saved.

    Raises:
        ValueError: There is no such work or task, or `stuck` is empty.

    Example:
        >>> note(project, "W-005-T02", "자동 커밋 연결이 아니면 멈춘다", "isolation_level=None").stuck  # doctest: +SKIP
        '자동 커밋 연결이 아니면 멈춘다'
    """
    m = TARGET.match(target.strip().upper())
    folder = project.find_work(m.group(1)) if m else None
    if m is None or folder is None:
        raise ValueError(msg("No such work or task: {target}", target=target))
    work, task = m.group(1), m.group(0) if m.group(2) else ""
    tasks = project.doc_path(folder, "tasks")
    if task and (not tasks.exists() or find_task(parse_tasks(read(tasks), project.names), task) is None):
        raise ValueError(msg("No such work or task: {target}", target=target))
    said = _clean(stuck, project.names)
    if not said:
        raise ValueError(msg("Write what it got stuck on in one line (--stuck)"))
    systems = list((project.profile.get("integrations") or {}).keys())
    if integration and integration not in systems:
        raise ValueError(
            msg(
                "'{name}' is not an outside system of lantern.yaml integrations ({items})",
                name=integration,
                items=" · ".join(systems) or "—",
            )
        )
    now = now_iso()
    row = Row(
        date=now[:10],
        time=now[11:16],
        work=work,
        key=project.names.retro_attr("stuck"),
        is_check=False,
        tries=0,
        result="",
        run=f"n-{uuid.uuid4().hex[:8]}",
        stuck=said,
        solved=_clean(solved, project.names),
        task=task,
        title=_work_title(project, work),
        integration=integration,
    )
    _append(project, row)
    return row


def _append(project: Project, row: Row) -> Path:
    """Put a row in the file of its month, making the file when it is new."""
    path = _file(project, row.date)
    if not path.exists():
        month = row.date[:7]
        create_from_template(project, project.names.doc("retro"), path, {"id": f"RETRO-{month}", "month": month})
    write(path, _add_line(read(path), row.date, render_row(row, project.names)))
    _rewrite_summary(project, path)
    return path


def _find(project: Project, run: str, key: str) -> tuple[Path, Row]:
    checks = project.enums["retro_check"]
    for path, row in all_rows(project):
        role = "stuck" if row.stuck else checks.role_of(row.key)
        if row.run == run and (key == row.key or key.upper() in (row.key, role.upper())):
            return path, row
    raise ValueError(msg("No retro row for run {run} · {key}", run=run, key=key))


def _save(project: Project, path: Path, row: Row) -> None:
    lines = read(path).split("\n")
    end = row.end_line if row.end_line > row.line else row.line + 1
    lines[row.line : end] = render_row(row, project.names).split("\n")
    write(path, "\n".join(lines))
    _rewrite_summary(project, path)


def check_judgment(project: Project, weakness: str, remedy: str, hypothesis: str) -> None:
    """Refuse a judgment whose values are not in the lists, or whose hypothesis is empty.

    Args:
        project: The project.
        weakness: A value of `retro_weakness`.
        remedy: A value of `retro_remedy`.
        hypothesis: The guess, one line.

    Raises:
        ValueError: A value is not in its list, or the hypothesis is empty.

    Example:
        >>> check_judgment(project, "명세", "LanternSpec", "문구가 설계에 없었다")  # doctest: +SKIP
    """
    for name, value in (("retro_weakness", weakness), ("retro_remedy", remedy)):
        if value not in project.enums.values(name):
            raise ValueError(msg("'{value}' is not one of: {items}", value=value, items=" · ".join(project.enums.values(name))))
    if not hypothesis.strip():
        raise ValueError(msg("The hypothesis can't be empty — write the guess in one line"))


def judge(project: Project, run: str, key: str, weakness: str, remedy: str, hypothesis: str, suggestion: str = "") -> Row:
    """Fill the judgment of a row; only the values of the lists are accepted.

    Args:
        project: The project.
        run: The loop run (`[실행:: …]`).
        key: The criterion ("AC-2") or the check (its name or role, e.g. "suite").
        weakness: A value of `retro_weakness`.
        remedy: A value of `retro_remedy`.
        hypothesis: The guess, one line.
        suggestion: What to change, one line; may be empty.

    Returns:
        The row as saved.

    Raises:
        ValueError: The row does not exist, or a value is not in its list.

    Example:
        >>> judge(project, "a1b2", "AC-2", "명세", "LanternSpec", "문구가 설계에 없었다").weakness  # doctest: +SKIP
        '명세'
    """
    check_judgment(project, weakness, remedy, hypothesis)
    path, row = _find(project, run, key)
    row.weakness, row.remedy = weakness, remedy
    row.hypothesis, row.suggestion = _clean(hypothesis, project.names), _clean(suggestion, project.names)
    row.confirmed = False  # a changed judgment is for a person to confirm again
    _save(project, path, row)
    return row


def confirm(project: Project, run: str, key: str) -> Row:
    """Mark a row confirmed: a person looked at the judgment and agrees.

    Args:
        project: The project.
        run: The loop run.
        key: The criterion or the check.

    Returns:
        The row as saved.

    Raises:
        ValueError: The row does not exist, or has no judgment yet.

    Example:
        >>> confirm(project, "a1b2", "AC-2").confirmed  # doctest: +SKIP
        True
    """
    path, row = _find(project, run, key)
    if not row.judged:
        raise ValueError(msg("Judge {key} first (lantern retro judge)", key=row.key))
    row.confirmed = True
    _save(project, path, row)
    return row


def review(project: Project) -> list[tuple[Path, Row]]:
    """List the rows nobody has confirmed, and rewrite every month's summary (a confirmation typed by hand counts).

    Args:
        project: The project.

    Returns:
        The unconfirmed (file, row) pairs, oldest first.

    Example:
        >>> len(review(project))  # doctest: +SKIP
        3
    """
    pairs = all_rows(project)
    for path in {p for p, _ in pairs}:
        _rewrite_summary(project, path)
    return [(p, r) for p, r in pairs if not r.confirmed]


def format_run(run: str, entries: list[dict[str, Any]], rows: list[Row], names: Names) -> str:
    """Format the retro entries and full run-log timeline of one run ID for terminal reading.

    Args:
        run: The run ID (e.g. "c3431108").
        entries: Run-log records whose `run` equals `run`, in order.
        rows: AI retro rows whose `run` equals `run`.
        names: The project's names.

    Returns:
        Multi-line human-readable summary of the retro rows and raw run-log events.

    Example:
        >>> from lanternspec.core.names import load
        >>> ev = [{"kind": "review", "at": "2026-12-02T00:13:00+09:00", "round": 1, "items": 3, "issues": 1, "issue_list": ["R2 — bad"]}]
        >>> "R2 — bad" in format_run("c3431108", ev, [], load("ko"))
        True
    """
    out: list[str] = []
    if rows:
        out.append(msg("AI retro:"))
        for row in rows:
            out.append(f"  {row.date} {render_row(row, names)}")
    if entries:
        if out:
            out.append("")
        out.append(msg("Run log ({count} entries):", count=len(entries)))
        start = next((e for e in entries if e.get("kind") == "loop" and e.get("event") == "start"), {})
        for e in entries:
            at = str(e.get("at") or "")[11:16] or "--:--"
            kind = e.get("kind")
            if kind == "loop" and e.get("event") == "start":
                cmd = str((e.get("settings") or {}).get("test") or "").strip()
                out.append(f"  · {at} {msg('loop start')}" + (f" ({cmd})" if cmd else ""))
            elif kind == "attempt":
                ac, n, res = e.get("ac", ""), e.get("attempt", 0), e.get("result", "")
                failed = str(e.get("failed_check") or "").strip()
                out.append(f"  · {at} {ac} #{n}: {res}" + (f" — {failed}" if failed else ""))
            elif kind == "loop" and e.get("event") == "end":
                n, res = e.get("round", 0), e.get("result", "")
                extra = _invalid_detail(e) if e.get("violations") else _suite_detail(start, e) if res != "passed" else ""
                out.append(f"  · {at} {msg('round {n}: {result}', n=n, result=res)}" + (f" — {extra}" if extra else ""))
            elif kind == "review":
                n, issues, items = e.get("round", 0), e.get("issues", 0), e.get("items", 0)
                who = " / ".join(x for x in (str(e.get("tool") or ""), str(e.get("model") or "")) if x)
                head = msg("review round {n}: {issues} issues / {items} items", n=n, issues=issues, items=items)
                out.append(f"  · {at} {head}" + (f" [{who}]" if who else ""))
                for item in e.get("issue_list") or []:
                    out.append(f"      - {item}")
    return "\n".join(out) if out else run


def show(project: Project, run: str) -> str:
    """Show the retro entries and full run-log details for one run ID.

    Args:
        project: The project.
        run: The run ID (e.g. "c3431108" or "n-1a2b3c4d").

    Returns:
        Formatted text with the retro entries and every matching run-log event.

    Raises:
        ValueError: No retro entry or run-log record matches `run`.

    Example:
        >>> show(project, "c3431108")  # doctest: +SKIP
        'AI 회고: ...'
    """
    from .evaluate import load_runs

    rows = [row for _, row in all_rows(project) if row.run == run]
    entries = [e for e in load_runs(project) if e.get("run") == run]
    if not rows and not entries:
        raise ValueError(msg("No retro or run-log entries for run {run}", run=run))
    return format_run(run, entries, rows, project.names)


def problems(project: Project, text: str) -> list[tuple[int, str, str]]:
    """Find what a monthly file holds that the names and lists do not know.

    Args:
        project: The project.
        text: The whole file.

    Returns:
        (1-based line, code, message) for each problem: a value outside its list, a field nobody knows, or half a judgment.

    Example:
        >>> problems(project, text)  # doctest: +SKIP
        [(7, 'retro-value', "'약함'은(는) 약점 목록에 없습니다 …")]
    """
    out: list[tuple[int, str, str]] = []
    n, e = project.names, project.enums
    for row in parse(text, n):
        at = row.line + 1
        for attr, name, label in (
            (row.weakness, "retro_weakness", n.retro_attr("weakness")),
            (row.remedy, "retro_remedy", n.retro_attr("remedy")),
            (row.result, "retro_result", n.retro_attr("result")),
            (row.key if row.is_check else "", "retro_check", n.retro_attr("check")),
        ):
            if attr and attr not in e.values(name):
                out.append(
                    (
                        at,
                        "retro-value",
                        msg("'{value}' is not in the {label} list ({items})", value=attr, label=label, items=" · ".join(e.values(name))),
                    )
                )
        for field_text in row.other:
            out.append((at, "retro-field", msg("{field} is not a field of an AI retro row", field=field_text)))
        if bool(row.weakness) != bool(row.remedy):
            out.append((at, "retro-half", msg("{key}: the weakness and the remedy are filled together", key=row.key)))
    return out
