r"""Tell which outside system a tool call, a turn or a session belongs to, from the `integrations` rules.

An outside system is anything the agent works with that is not the AI tool itself — a workspace that runs several
agents, a ticket tracker, a knowledge store. How to recognise a known one ships with LanternSpec
(resources/integrations.yaml); a project names the ones it uses in lantern.yaml, and writes rules only for a system
the list doesn't know, or a field it wants different:

    integrations:
      hide: {}                    # a known system: its rules come from the list
      jira:
        commands: ["jira "]       # a shell command (or a part of one after && ; |) that starts like this
        tools: ["mcp__jira__"]    # a tool whose name starts like this
        prompts: ["[jira] "]      # a message that opens a turn and starts like this: the system woke the agent
        env: ["JIRA_SESSION"]     # an environment variable that is set when the session runs under the system

Responsibilities:
    - read the list of known systems, and the rules a project's block adds up to
    - find the system of a tool call, of the message that opened a turn, of the environment (pure functions)
    - find the known systems the environment shows that the project has not named yet
    - name a system in lantern.yaml or drop it, and tell when worktrees would start without our hooks

Not here:
    - asking to name one → tools/agent_hooks.py; printing it → cli/tools.py
    - counting the calls and writing them to the run log → tools/runlog.py
    - adding them up per work → report/integration.py
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from functools import cache
from typing import Any

import yaml

from .. import resources
from ..core import profile
from ..core.messages import msg
from ..core.profile import INTEGRATION_FIELDS as FIELDS
from ..core.project import Project, git

Rules = dict[str, dict[str, list[str]]]


def _clean(body: Any) -> dict[str, list[str]]:
    """One system's rules: the four fields, each a list of non-empty strings (missing fields are empty)."""
    body = body if isinstance(body, dict) else {}
    return {f: [str(x) for x in body.get(f) or [] if str(x)] for f in FIELDS}


@cache
def known() -> Rules:
    """Read the list of known outside systems that ships with LanternSpec (resources/integrations.yaml).

    Returns:
        System name → its rules.

    Example:
        >>> known()["hide"]["env"]
        ['HIDE_PANE_ID']
    """
    raw = yaml.safe_load(resources.read_text("integrations.yaml")) or {}
    return {str(name): _clean(body) for name, body in raw.items()}


def rules_of(raw: Any, catalog: Rules | None = None) -> Rules:
    """Read a project's `integrations` block into the rules it adds up to.

    A system the list knows takes its rules from the list; a field the project writes replaces that field.

    Args:
        raw: The block as lantern.yaml holds it (anything; a block that is not a mapping is read as none).
        catalog: The known systems; none when None (pass known() for the list that ships with LanternSpec).

    Returns:
        System name → field → strings; fields neither side gives are empty lists.

    Example:
        >>> catalog = {"hide": {"commands": ["hide "], "tools": [], "prompts": ["🦉 "], "env": []}}
        >>> rules = rules_of({"hide": {}, "jira": {"commands": ["jira "]}}, catalog)
        >>> rules["hide"]["prompts"], rules["jira"]["commands"], rules["jira"]["prompts"]
        (['🦉 '], ['jira '], [])
        >>> rules_of({"hide": {"prompts": ["[hide] "]}}, catalog)["hide"]["prompts"]
        ['[hide] ']
        >>> rules_of(None)
        {}
    """
    if not isinstance(raw, dict):
        return {}
    out: Rules = {}
    for name, body in raw.items():
        base = (catalog or {}).get(str(name)) or _clean(None)
        own = body if isinstance(body, dict) else {}
        out[str(name)] = {f: _clean({f: own[f]})[f] if f in own else list(base[f]) for f in FIELDS}
    return out


def unnamed(environ: Mapping[str, str], raw: Any, catalog: Rules) -> list[str]:
    """List the known systems the environment shows that the project has not named in its `integrations` block.

    Args:
        environ: The environment, e.g. os.environ.
        raw: The project's block as written.
        catalog: The known systems (known()).

    Returns:
        Their names, in the list's order; empty when none.

    Example:
        >>> catalog = {"hide": {"commands": [], "tools": [], "prompts": [], "env": ["HIDE_PANE_ID"]}}
        >>> unnamed({"HIDE_PANE_ID": "p-1"}, {}, catalog), unnamed({"HIDE_PANE_ID": "p-1"}, {"hide": {}}, catalog)
        (['hide'], [])
    """
    named = set(raw) if isinstance(raw, dict) else set()
    return [n for n in under(environ, catalog) if n not in named]


def _texts(tool_input: Mapping[str, Any] | None) -> list[str]:
    """The strings in a tool's input, whatever the tool calls its fields (a list such as Codex's argv is joined)."""
    out = []
    for v in (tool_input or {}).values():
        if isinstance(v, list):
            out.append(" ".join(map(str, v)))
        elif isinstance(v, str):
            out.append(v)
    return out


def _runs_command(text: str, prefix: str) -> bool:
    """Whether a command line runs a command that starts with the prefix, at its start or after && ; | ( or a new line."""
    return re.search(r"(?:^|[;&|(\n])\s*" + re.escape(prefix.lstrip()), text) is not None


def classify_call(tool_name: str, tool_input: Mapping[str, Any] | None, rules: Mapping[str, Mapping[str, list[str]]]) -> str:
    """Find the outside system a tool call talks to.

    Args:
        tool_name: The tool, e.g. "Bash" or "mcp__hide__letter".
        tool_input: Its input.
        rules: The rules (rules_of).

    Returns:
        The system's name; "" when no rule matched.

    Example:
        >>> rules = rules_of({"hide": {"commands": ["hide "], "tools": ["mcp__hide__"]}})
        >>> classify_call("Bash", {"command": "cd app && hide mission show --json"}, rules)
        'hide'
        >>> classify_call("Bash", {"command": "echo hide me"}, rules)
        ''
        >>> classify_call("mcp__hide__letter", {}, rules)
        'hide'
    """
    texts: list[str] | None = None
    for name, rule in rules.items():
        if any(tool_name.startswith(p) for p in rule.get("tools") or []):
            return name
        if rule.get("commands"):
            texts = _texts(tool_input) if texts is None else texts
            if any(_runs_command(t, p) for t in texts for p in rule["commands"]):
                return name
    return ""


def classify_prompt(text: str, rules: Mapping[str, Mapping[str, list[str]]]) -> str:
    """Find the outside system that wrote the message opening a turn (it woke the agent, not a person).

    Args:
        text: The message.
        rules: The rules (rules_of).

    Returns:
        The system's name; "" when a person wrote it, as far as the rules tell.

    Example:
        >>> classify_prompt("🦉 w032-profile 요청: 화면 확인 부탁", rules_of({"hide": {"prompts": ["🦉 "]}}))
        'hide'
        >>> classify_prompt("응 계속 진행해줘", rules_of({"hide": {"prompts": ["🦉 "]}}))
        ''
    """
    head = (text or "").lstrip()
    for name, rule in rules.items():
        if any(head.startswith(p.lstrip()) for p in rule.get("prompts") or []):
            return name
    return ""


def under(environ: Mapping[str, str], rules: Mapping[str, Mapping[str, list[str]]]) -> list[str]:
    """List the outside systems the current process runs under, from its environment variables.

    Args:
        environ: The environment, e.g. os.environ.
        rules: The rules (rules_of).

    Returns:
        The systems' names, in the order the rules list them; empty when none.

    Example:
        >>> under({"HIDE_PANE_ID": "p-1"}, rules_of({"hide": {"env": ["HIDE_PANE_ID"]}}))
        ['hide']
        >>> under({}, rules_of({"hide": {"env": ["HIDE_PANE_ID"]}}))
        []
    """
    return [name for name, rule in rules.items() if any(environ.get(v) for v in rule.get("env") or [])]


def add(project: Project, name: str, own: Mapping[str, list[str]] | None = None) -> dict[str, list[str]]:
    """Name an outside system in lantern.yaml, so its calls and waits are recorded from now on.

    Args:
        project: The project.
        name: The system, e.g. "hide".
        own: Rules the project writes itself (field → strings); a known system needs none, and a field given
            replaces the list's.

    Returns:
        The rules the system now adds up to.

    Raises:
        ValueError: The list doesn't know the system and no rule was given, or the name is empty.

    Example:
        >>> add(project, "hide")["prompts"]  # doctest: +SKIP
        ['🦉 ']
    """
    name = name.strip()
    own = {f: list(v) for f, v in (own or {}).items() if v}
    if not name:
        raise ValueError(msg("Name the outside system, e.g. lantern integrations add hide"))
    if name not in known() and not own:
        raise ValueError(
            msg(
                "LanternSpec doesn't know '{name}' — say how to recognise it (--command · --tool · --prompt · --env), "
                "or pick a known one: {items}",
                name=name,
                items=" · ".join(known()) or "—",
            )
        )
    block = dict(project.profile.get("integrations") or {})
    block[name] = own
    profile.update(project.root, {"integrations": block})
    return rules_of({name: own}, known())[name]


def remove(project: Project, name: str) -> None:
    """Stop recording an outside system: take its name out of lantern.yaml (the lines already logged stay).

    Args:
        project: The project.
        name: The system.

    Raises:
        ValueError: lantern.yaml doesn't name it.

    Example:
        >>> remove(project, "hide")  # doctest: +SKIP
    """
    block = dict(project.profile.get("integrations") or {})
    if name not in block:
        raise ValueError(msg("lantern.yaml doesn't name '{name}'", name=name))
    del block[name]
    profile.update(project.root, {"integrations": block})


def worktree_gaps(project: Project) -> list[str]:
    """List the hook settings files of the installed AI tools that git doesn't track.

    A git worktree holds only what git tracks, so the agents of a new worktree (a mission's workers,
    /l-parallel) start without LanternSpec's hooks and leave no turns in the run log.

    Args:
        project: The project.

    Returns:
        The files, relative to the project root; empty when every one is tracked or no tool has hooks.

    Example:
        >>> worktree_gaps(project)  # doctest: +SKIP
        ['.claude/settings.json']
    """
    from ..core import state
    from . import resolve

    files = [t.hook_file for t in resolve(state.load(project).get("tools") or []) if t.hook_file]
    return [f for f in files if git(["ls-files", "--error-unmatch", f], project.root).returncode != 0]
