"""Outside systems (lantern.yaml `integrations`): what the run log keeps about them, and what the retro and `lantern eval` make of it.

The question these answer: did a work done together with an outside system (a workspace that runs agents, say)
take longer than one done with LanternSpec alone, and where did the time go — calls, waiting on the system, or
waiting on a person?
"""

import json

import pytest

from conftest import docs, sh
from lanternspec.core import profile
from lanternspec.core.names import load as load_names
from lanternspec.core.project import Project, today
from lanternspec.report import evaluate, integration, retro
from lanternspec.tools import agent_hooks, get, integrations, runlog

HIDE = {"hide": {"commands": ["hide "], "prompts": ["🦉 "], "env": ["HIDE_PANE_ID"]}}


def _hook(project, event, payload):
    return agent_hooks.run(project, event, get("claude"), json.dumps(payload))


def _lines(project):
    return [json.loads(line) for line in (project.log_state / "runs.jsonl").read_text(encoding="utf-8").splitlines()]


def _with_hide(repo):
    from conftest import init_project

    init_project(repo)
    profile.update(repo.root, {"integrations": HIDE})
    return Project.load(repo.root)


# --------------------------------------------------------------------------- lantern.yaml


def test_the_block_survives_a_rewrite_of_lantern_yaml(repo):
    project = _with_hide(repo)
    profile.update(repo.root, {"project.code_size": "small"})  # any change that rewrites the file
    assert Project.load(repo.root).profile.get("integrations") == HIDE
    assert project.profile.get("integrations") == HIDE


def test_a_wrong_block_is_named(repo):
    bad = {**profile.DEFAULTS, "integrations": {"hide": {"commands": "hide ", "prompt": ["🦉"]}}}
    problems = profile.validate(bad)
    assert any("integrations.hide.commands" in p for p in problems)
    assert any("integrations.hide.prompt" in p for p in problems)


# --------------------------------------------------------------------------- the run log


def test_a_turn_keeps_the_calls_to_an_outside_system_and_who_opened_it(repo):
    project = _with_hide(repo)
    _hook(project, "prompt", {"session_id": "c1", "prompt": "🦉 w032-profile 요청: 화면 확인 부탁"})
    call = {"session_id": "c1", "tool_name": "Bash", "tool_input": {"command": "hide mission show --json"}, "duration_ms": 1500}
    _hook(project, "post-tool", call)
    _hook(project, "post-tool", {**call, "duration_ms": 500})
    _hook(project, "tool-failure", {**call, "tool_input": {"command": "cd app && hide letter send x"}, "duration_ms": 1000})
    _hook(project, "post-tool", {"session_id": "c1", "tool_name": "Bash", "tool_input": {"command": "make test"}, "duration_ms": 9000})
    _hook(project, "stop", {"session_id": "c1"})
    _hook(project, "prompt", {"session_id": "c1", "prompt": "응 계속 진행해줘"})
    _hook(project, "stop", {"session_id": "c1"})
    first, second = [r for r in _lines(project) if r["kind"] == "turn"]
    assert first["trigger"] == "hide"
    assert first["integrations"] == {"hide": {"calls": 2, "failures": 1, "ms": 3000}}  # `make test` is not hide's
    assert first["tools"] == {"Bash": 3} and first["checkout"] == ""
    assert "trigger" not in second and "integrations" not in second  # a person opened it, and it called nothing outside


def test_a_project_without_the_block_logs_as_before(repo):
    from conftest import init_project

    init_project(repo)
    project = Project.load(repo.root)
    _hook(project, "prompt", {"session_id": "c1", "prompt": "🦉 hello"})
    _hook(project, "post-tool", {"session_id": "c1", "tool_name": "Bash", "tool_input": {"command": "hide mission show"}})
    _hook(project, "stop", {"session_id": "c1"})
    (turn,) = [r for r in _lines(project) if r["kind"] == "turn"]
    assert "trigger" not in turn and "integrations" not in turn


def test_a_session_and_a_task_say_which_systems_they_ran_under(repo, monkeypatch):
    project = _with_hide(repo)
    monkeypatch.setenv("HIDE_PANE_ID", "pane-7")
    _hook(project, "session-start", {"session_id": "w1", "source": "startup"})
    runlog.task_time(project, "W-001-T01", "W-001", "start")
    monkeypatch.delenv("HIDE_PANE_ID")
    runlog.task_time(project, "W-001-T01", "W-001", "done")
    session, started, done = [r for r in _lines(project) if r["kind"] in ("session", "task")]
    assert session["under"] == ["hide"] and started["under"] == ["hide"]
    assert "under" not in done


def test_an_agent_in_another_worktree_logs_to_the_main_checkout(repo, tmp_path):
    project = _with_hide(repo)
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "setup")
    side = tmp_path / "proj-W-001-profile"
    sh(repo.root, "git", "worktree", "add", "-q", "--detach", str(side))
    worker = Project.load(side)
    assert worker.main_root == repo.root and worker.checkout == "proj-W-001-profile"
    _hook(worker, "prompt", {"session_id": "w1", "prompt": "/l-build W-001"})
    _hook(worker, "stop", {"session_id": "w1"})
    (turn,) = [r for r in _lines(project) if r["kind"] == "turn"]
    assert turn["checkout"] == "proj-W-001-profile"
    assert not (side / ".lantern" / "runs.jsonl").exists()
    assert project.checkout == "" and project.log_state == project.state


# --------------------------------------------------------------------------- per work


def _turn(session, start, end, **extra):
    return {"kind": "turn", "session": session, "start": f"2026-12-09T{start}", "end": f"2026-12-09T{end}", "checkout": "", **extra}


def _task(event, at, work="W-1", **extra):
    return {"kind": "task", "event": event, "work": work, "task": f"{work}-T01", "at": f"2026-12-09T{at}", "checkout": "", **extra}


def test_the_gaps_go_to_the_system_or_the_person_that_opened_the_next_turn():
    runs = [
        _task("start", "23:00:00"),
        _turn("c", "23:00:00", "23:05:00"),
        _turn("c", "23:10:00", "23:11:00"),  # a person answered after 5 minutes
        _turn("c", "23:52:00", "23:53:00", trigger="hide", integrations={"hide": {"calls": 3, "failures": 1, "ms": 4000}}),
        _turn("w", "23:01:00", "23:31:00"),  # a worker in another session
        _turn("c", "23:59:00", "23:59:30"),  # outside the span: not counted
        _task("done", "23:55:00"),
    ]
    use = integration.work_use(runs, "W-1")
    assert (use.worked, use.waited_person, use.waited) == (5 * 60 + 60 + 60 + 30 * 60, 5 * 60, {"hide": 41 * 60})
    assert use.group == integration.WITH and use.wall == 55 * 60


def test_a_turn_that_wraps_the_whole_work_counts_for_the_part_inside_it():
    calls = {"hide": {"calls": 2, "failures": 1, "ms": 3000}}
    runs = [
        _turn("c", "17:30:57", "18:45:00", integrations=calls, failures={"Bash": 1}),  # one /l-build: opens before, ends after
        _task("start", "17:31:11"),
        _task("done", "17:39:09"),
    ]
    use = integration.work_use(runs, "W-1")
    assert use.worked == use.wall == 7 * 60 + 58
    assert (use.systems, use.failures, use.waited_person) == (calls, 1, 0)


def test_a_turn_over_one_edge_counts_up_to_the_edge_and_a_turn_outside_does_not():
    runs = [
        _turn("c", "09:00:00", "09:30:00"),  # before the work
        _turn("c", "09:50:00", "10:05:00"),  # 5 minutes inside
        _task("start", "10:00:00"),
        _turn("c", "10:15:00", "10:45:00", trigger="hide"),  # 5 minutes inside, after a 10-minute wait
        _task("done", "10:20:00"),
        _turn("c", "11:00:00", "11:30:00"),  # after the work
    ]
    use = integration.work_use(runs, "W-1")
    assert (use.worked, use.waited, use.waited_person) == (10 * 60, {"hide": 10 * 60}, 0)


def test_old_logs_are_unknown_not_lanternspec_only():
    plain = [_task("start", "10:00:00"), _turn("c", "10:00:00", "10:10:00"), _task("done", "10:20:00")]
    old = [{k: v for k, v in r.items() if k != "checkout"} for r in plain]
    assert integration.work_use(plain, "W-1").group == integration.ONLY
    assert integration.work_use(old, "W-1").group == integration.UNKNOWN


def test_works_are_compared_by_group_and_each_system_is_summed():
    hide_work = [
        _task("start", "10:00:00", "W-1", under=["hide"]),
        _turn("c", "10:00:00", "10:10:00", integrations={"hide": {"calls": 4, "failures": 0, "ms": 8000}}),
        _task("done", "11:00:00", "W-1"),
    ]
    plain = [_task("start", "12:00:00", "W-2"), _turn("d", "12:00:00", "12:20:00"), _task("done", "12:30:00", "W-2")]
    uses = integration.all_uses(hide_work + plain)
    groups = integration.compare(uses)
    assert groups[integration.WITH]["wall_min"] == 60.0 and groups[integration.ONLY]["wall_min"] == 30.0
    assert integration.by_system(uses)["hide"] == {
        "works": 1,
        "calls": 4,
        "failures": 0,
        "failure_rate": 0,
        "avg_call_s": 2.0,
        "waited_min": 0.0,
    }


# --------------------------------------------------------------------------- the retro and eval


@pytest.fixture
def hide_work(repo, work):
    """W-001 with one task, built under hide: a call to it, then a turn it opened after a wait."""
    profile.update(repo.root, {"integrations": HIDE})
    project = Project.load(repo.root)
    repo("scaffold", "doc", "W-001", "할 일")
    repo("task", "add", "W-001", "로그인 버튼", "--size", "S")
    repo("task", "start", "W-001-T01")
    _hook(project, "prompt", {"session_id": "c1", "prompt": "/l-build W-001"})
    _hook(
        project, "post-tool", {"session_id": "c1", "tool_name": "Bash", "tool_input": {"command": "hide mission show"}, "duration_ms": 2000}
    )
    _hook(project, "stop", {"session_id": "c1"})
    _hook(project, "prompt", {"session_id": "c1", "prompt": "🦉 Hide 진행: Node profile is ready"})
    _hook(project, "stop", {"session_id": "c1"})
    return project


def _retro_rows(repo):
    path = docs(repo) / "4. 운영 기록" / "AI 회고" / f"{today()[:7]}.md"
    return retro.parse(path.read_text(encoding="utf-8"), load_names("ko")) if path.exists() else []


def test_closing_a_finished_build_writes_one_retro_row_per_system(repo, hide_work):
    _, out = repo("close", "l-build", "--work", "W-001", "--no-check")
    assert "외부 연동" not in out and not _retro_rows(repo)  # a task is still open: the numbers would be partial
    repo("task", "done", "W-001-T01")
    _, out = repo("close", "l-build", "--work", "W-001", "--no-check")
    (row,) = _retro_rows(repo)
    assert (row.key, row.integration, row.run, row.stuck) == ("hide", "hide", "x-W-001-hide", "")
    assert row.detail.startswith("호출 1 · 실패 0") and "x-W-001-hide" in out
    assert "[연동:: hide]" in retro.render_row(row, load_names("ko"))
    repo("close", "l-build", "--work", "W-001", "--no-check")
    assert len(_retro_rows(repo)) == 1  # written once
    repo("retro", "judge", row.run, "hide", "--weakness", "환경", "--remedy", "연결 도구", "--hypothesis", "기다림이 길었다")
    assert _retro_rows(repo)[0].judged
    assert not retro.problems(hide_work, (docs(repo) / "4. 운영 기록" / "AI 회고" / f"{today()[:7]}.md").read_text(encoding="utf-8"))


def test_the_retro_counts_the_turn_that_is_still_running(repo, hide_work):
    # /l-build closes the work inside its own turn, before the stop hook writes that turn to the run log
    _hook(hide_work, "prompt", {"session_id": "c2", "prompt": "/l-build W-001"})
    command = {"command": "hide letter send w1 done"}
    _hook(hide_work, "post-tool", {"session_id": "c2", "tool_name": "Bash", "tool_input": command, "duration_ms": 1000})
    repo("task", "done", "W-001-T01")
    repo("close", "l-build", "--work", "W-001", "--no-check")
    assert _retro_rows(repo)[0].detail.startswith("호출 2 · 실패 0")
    _hook(hide_work, "stop", {"session_id": "c2"})
    assert runlog.open_turns(hide_work) == []  # in the log now: never counted twice


def test_a_stuck_note_can_name_the_system_that_caused_it(repo, hide_work):
    repo("retro", "note", "W-001-T01", "--stuck", "미션 지도가 기록을 반영하지 않음", "--integration", "hide")
    (row,) = _retro_rows(repo)
    assert (row.stuck, row.integration, row.key) == ("미션 지도가 기록을 반영하지 않음", "hide", "막힘")
    code, out = repo("retro", "note", "W-001-T01", "--stuck", "x", "--integration", "jira", ok=False)
    assert code != 0 and "jira" in out and len(_retro_rows(repo)) == 1


def test_eval_shows_the_outside_systems(repo, hide_work):
    repo("task", "done", "W-001-T01")
    text = evaluate.markdown(hide_work)
    assert "외부 연동 — 외부 시스템과 함께 한 작업과 아닌 작업" in text
    assert "| hide | 1 | 1 | 0 | 0 | 2.0 |" in text


# --------------------------------------------------------------------------- naming a system: the list, the command, the question


def test_a_known_system_is_named_by_name_alone(repo):
    from conftest import init_project

    init_project(repo)
    _, out = repo("integrations", "add", "hide")
    assert "🦉" in out
    project = Project.load(repo.root)
    assert project.profile.get("integrations") == {"hide": {}}
    assert "hide: {}" in (repo.root / "lantern.yaml").read_text(encoding="utf-8")
    _hook(project, "prompt", {"session_id": "c1", "prompt": "🦉 Hide 진행: ready"})
    _hook(project, "post-tool", {"session_id": "c1", "tool_name": "Bash", "tool_input": {"command": "hide letter send a"}})
    _hook(project, "stop", {"session_id": "c1"})
    (turn,) = [r for r in _lines(project) if r["kind"] == "turn"]
    assert turn["trigger"] == "hide" and turn["integrations"]["hide"]["calls"] == 1  # the rules came from the list


@pytest.mark.parametrize(
    ("system", "env", "calls", "woken"),
    [
        (
            "orca",
            ["ORCA_PANE_KEY"],
            ["orca orchestration check", "cd app && orca worktree list"],
            [
                "You are working inside Orca, a multi-agent IDE. You are a dispatched worker. Your task ID is: t1",
                "\nYou have 1 orchestration message. Run `orca orchestration check`.\n",
                "──── From: CLAUDE (term-1) (worker_done) ────\nSubject: done",
            ],
        ),
        (
            "t3code",
            ["T3CODE_THREAD_ID"],
            ["t3 thread list"],
            [
                "Delegated task k1 reached a terminal state. Use task_status with taskId k1 to read the result.",
                "Delegated tasks k1, k2 reached terminal states. Use task_status with each taskId to read the results.",
            ],
        ),
        (
            "herdr",
            ["HC_TERMINAL_ID", "HERDR_ENV"],  # the desktop app's core, and the older terminal multiplexer
            ["hc send t3 done", "herdr agent list"],
            ['<hc from="t7 review">Two bugs in x.rs</hc>', "<hc>t1 reviewer exited (exit 3). Read: hc read t1</hc>"],
        ),
    ],
)
def test_the_list_recognises_each_known_workspace_and_nothing_else(system, env, calls, woken):
    known = integrations.known()
    assert [integrations.under({name: "1"}, known) for name in env] == [[system]] * len(env)
    assert [integrations.classify_call("Bash", {"command": c}, known) for c in calls] == [system] * len(calls)
    assert [integrations.classify_prompt(p, known) for p in woken] == [system] * len(woken)


def test_the_list_takes_a_persons_words_and_other_commands_for_neither():
    known = integrations.known()
    assert integrations.classify_call("mcp__t3-code__delegate_task", {}, known) == "t3code"
    for command in ("echo orca t3 hc herdr", "hcloud server list", "t3x build", "git status"):
        assert integrations.classify_call("Bash", {"command": command}, known) == ""
    for words in ("계속 진행해줘", "You have a bug in the login form", "orca로 나눠서 해줘"):
        assert integrations.classify_prompt(words, known) == ""


def test_an_unknown_system_needs_its_rules_and_a_field_can_be_replaced(repo):
    from conftest import init_project

    init_project(repo)
    code, out = repo("integrations", "add", "jira", ok=False)
    assert code != 0 and "hide" in out  # names the known ones
    repo("integrations", "add", "jira", "--command", "jira ", "--env", "JIRA_SESSION")
    repo("integrations", "add", "hide", "--prompt", "[hide] ")
    block = Project.load(repo.root).profile.get("integrations")
    assert block == {"jira": {"commands": ["jira "], "env": ["JIRA_SESSION"]}, "hide": {"prompts": ["[hide] "]}}
    _, out = repo("integrations")
    assert "jira" in out and "[hide] " in out and "hide " in out  # hide keeps the list's command
    repo("integrations", "remove", "jira")
    assert list(Project.load(repo.root).profile.get("integrations")) == ["hide"]


def test_adding_warns_when_worktrees_would_start_without_hooks(repo):
    from conftest import init_project

    init_project(repo)
    repo("install", "--tools", "claude")
    _, out = repo("integrations", "add", "hide")
    assert ".claude/settings.json" in out and "worktree" in out
    repo.git("add", ".claude/settings.json")
    repo.git("commit", "-q", "-m", "hooks")
    repo("integrations", "remove", "hide")
    _, out = repo("integrations", "add", "hide")
    assert ".claude/settings.json" not in out


def test_a_session_inside_a_known_system_asks_once_to_name_it(repo, monkeypatch):
    from conftest import init_project

    init_project(repo)
    project = Project.load(repo.root)
    monkeypatch.delenv("HIDE_PANE_ID", raising=False)  # these tests may themselves run inside hide
    start = {"session_id": "c1", "source": "startup"}
    assert "integrations add hide" not in _hook(project, "session-start", start).stdout  # not inside hide
    monkeypatch.setenv("HIDE_PANE_ID", "pane-1")
    assert "lantern integrations add hide" in _hook(project, "session-start", start).stdout
    assert "integrations add hide" not in _hook(project, "session-start", {**start, "session_id": "c2"}).stdout  # once
    assert agent_hooks.integration_ask(project, {}) == []
