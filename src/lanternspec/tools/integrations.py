r"""Tell which outside system a tool call, a turn or a session belongs to, from the `integrations` rules in lantern.yaml.

An outside system is anything the agent works with that is not the AI tool itself — a workspace that runs several
agents, a ticket tracker, a knowledge store. The person names each one in lantern.yaml and says how to recognise it:

    integrations:
      hide:
        commands: ["hide "]       # a shell command (or a part of one after && ; |) that starts like this
        tools: ["mcp__hide__"]    # a tool whose name starts like this
        prompts: ["🦉 "]          # a message that opens a turn and starts like this: the system woke the agent
        env: ["HIDE_PANE_ID"]     # an environment variable that is set when the session runs under the system

Every function here is pure: the rules and the inputs come in, a name comes out ("" when nothing matched).

Not here:
    - counting the calls and writing them to the run log → tools/runlog.py
    - adding them up per work → report/integration.py
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from ..core.profile import INTEGRATION_FIELDS as FIELDS


def rules_of(raw: Any) -> dict[str, dict[str, list[str]]]:
    """Read the `integrations` block into clean rules: every system with its four lists of strings.

    Args:
        raw: The block as lantern.yaml holds it (anything; a block that is not a mapping is read as none).

    Returns:
        System name → field → strings; fields left out are empty lists.

    Example:
        >>> rules_of({"hide": {"commands": ["hide "]}})["hide"]["prompts"]
        []
        >>> rules_of(None)
        {}
    """
    if not isinstance(raw, dict):
        return {}
    out: dict[str, dict[str, list[str]]] = {}
    for name, body in raw.items():
        body = body if isinstance(body, dict) else {}
        out[str(name)] = {f: [str(x) for x in body.get(f) or [] if str(x)] for f in FIELDS}
    return out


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
