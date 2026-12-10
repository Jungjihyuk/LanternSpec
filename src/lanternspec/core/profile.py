"""`lantern.yaml` — the project's answers to /l-init, plus what can be computed from them.

Only human answers live in the file. Everything derived (enabled docs, folder paths)
is computed here on demand (one fact, one place).

Responsibilities:
    - defaults, allowed values and validation of lantern.yaml
    - read, write (with explanatory comments) and update lantern.yaml
    - the document folders and which documents the answers turn on

Not here:
    - creating the folders and documents → work/scaffold.py
    - the principle and convention tables behind kind · languages · code_size → core/principles.py
"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import names as names_mod
from . import principles
from .messages import msg

PROFILE_FILE = "lantern.yaml"
PROFILE_VERSION = 1

DEFAULTS: dict[str, Any] = {
    "lantern": PROFILE_VERSION,
    "project": {
        "name": "",
        "origin": "greenfield",
        "team": "solo",
        "members": [],
        "clients": [],
        "server": "none",
        "language": "ko",
        "comment_language": None,
        "kind": None,
        "external": False,
        "languages": [],
        "code_size": None,
        "lifespan": "short",
    },
    # keep: items of the documents root that `lantern legacy adopt` leaves where they are (other files rely on their paths)
    "docs": {"root": "docs/", "remote": "shared", "commit": "auto", "extra": [], "keep": [], "sections": {}, "unused_sections": []},
    "knowledge": None,
    "design": {"tool": "none", "approval": "required"},
    "verify": {"browser": "auto"},
    "git": {"hooks": "warn", "base": "main", "branch": "work/{id}", "pr": "none", "deploy": "main"},
    "idea": {"capture": "manual"},
    "plan": {"max_questions": 3, "ac_format": "gwt", "ui_reference": "off"},
    "learn": {"detect": "manual", "max_candidates": 3, "verify": "self"},
    "build": {
        "report_cycle": "work",
        "merge_approval": "required",
        "loop": "off",
        "loop_limit": 3,
        "same_ac_limit": 3,
        "review": "off",
        "review_limit": 1,
    },
    "check": {"max_lines": 300},
    "report": {"views": ["kanban", "timeline", "debt"]},
    "code": {"parts": [], "ignored_parts": []},  # parts with their own toolchain and rules (lantern parts)
    # material people bring in (lantern ref · /l-ref); outside_rules says the project follows company rules kept outside it
    # terms_detect: what a question about a word the documents use does (manual · ask · auto = collect as a glossary candidate)
    "references": {"rules": [], "terms": [], "domain": [], "exclude": [], "outside_rules": False, "terms_detect": "auto"},
    # outside systems the agents work with (a workspace running agents, a tracker …): how to recognise them in the run log
    "integrations": {},
}

# what an `integrations` system may say (tools/integrations.py reads them; a known system's come from resources/integrations.yaml)
INTEGRATION_FIELDS = ("commands", "tools", "prompts", "env")

# allow · deny: folders of the store that are open · closed (learn/knowledge/access.py); deny wins, empty lists leave everything open
KNOWLEDGE_DEFAULTS: dict[str, Any] = {"type": "obsidian", "path": "", "areas_from": None, "write": "direct", "allow": [], "deny": []}

CHOICES: dict[str, tuple[str, ...]] = {
    "project.origin": ("greenfield", "brownfield"),
    "project.team": ("solo", "team"),
    "project.server": ("none", "external", "custom"),
    "project.lifespan": ("short", "long"),
    "project.kind": principles.kind_names(),
    "project.comment_language": tuple(principles.comment_languages()),
    "project.code_size": principles.SIZES,
    "docs.remote": ("shared", "local"),
    "docs.commit": ("auto", "manual"),
    "knowledge.type": ("obsidian", "folder", "notion"),
    "knowledge.write": ("direct", "propose_only"),
    "design.tool": ("claude-design", "figma", "canva", "none"),
    "design.approval": ("required", "auto", "off"),
    "git.hooks": ("warn", "block"),
    "git.pr": ("none", "deploy", "work"),
    "idea.capture": ("manual", "ask", "auto"),
    "plan.ac_format": ("gwt", "simple"),
    "plan.ui_reference": ("off", "required"),
    "learn.detect": ("manual", "ask", "auto"),
    "references.terms_detect": ("manual", "ask", "auto"),
    "learn.verify": ("self", "explain"),
    "build.report_cycle": ("work", "criterion", "task"),
    "build.merge_approval": ("required", "auto"),
    "build.loop": ("off", "on"),
    "build.review": ("off", "on"),
    "build.review_tool": ("claude", "codex", "antigravity"),
    "build.ci_lint": ("warn", "block"),
}
LIST_CHOICES: dict[str, tuple[str, ...]] = {
    "project.clients": ("web", "desktop", "mobile"),
    "project.languages": principles.language_names(),
    "report.views": ("kanban", "timeline", "domain", "trace", "debt", "sync", "eval"),
    "docs.extra": ("api",),
}
MIN_INTS: dict[str, int] = {
    "plan.max_questions": 1,
    "learn.max_candidates": 1,
    "check.max_lines": 20,
    "build.loop_limit": 1,
    "build.same_ac_limit": 1,
    "build.review_limit": 1,
}

# Code paths whose change means "the schema changed" (the schema-record check). Overridable via git.schema_paths.
DEFAULT_SCHEMA_PATHS = [
    "**/migrations/**",
    "**/migration/**",
    "**/*.sql",
    "**/schema.prisma",
    "**/alembic/versions/**",
    "**/drizzle/**",
    "**/*.dbml",
]


def _deep_merge(base: dict[str, Any], over: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def get_path(data: dict[str, Any], dotted: str, default: Any = None) -> Any:
    """Read a value from nested mappings by a dotted key.

    Args:
        data: Nested mappings, e.g. the parsed lantern.yaml.
        dotted: Key such as "project.team".
        default: Returned when any part of the key is missing.

    Returns:
        The value, or default.

    Example:
        >>> get_path({"project": {"team": "solo"}}, "project.team")
        'solo'
        >>> get_path({}, "project.team", "none")
        'none'
    """
    cur: Any = data
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def set_path(data: dict[str, Any], dotted: str, value: Any) -> None:
    """Set a value in nested mappings by a dotted key, creating the mappings on the way.

    Args:
        data: Nested mappings, changed in place.
        dotted: Key such as "build.test".
        value: The new value.

    Example:
        >>> data = {}
        >>> set_path(data, "build.test", "uv run pytest")
        >>> data
        {'build': {'test': 'uv run pytest'}}
    """
    parts = dotted.split(".")
    cur = data
    for part in parts[:-1]:
        if not isinstance(cur.get(part), dict):
            cur[part] = {}
        cur = cur[part]
    cur[parts[-1]] = value


@dataclass
class Profile:
    """The settings of one project: lantern.yaml merged over the defaults.

    Attributes:
        data: All settings, defaults filled in.
        path: Where lantern.yaml lives (or would live).
        exists: Whether lantern.yaml exists.

    Example:
        >>> profile = Profile(data={"project": {"team": "team", "clients": ["web"]}})
        >>> profile.team, profile.clients, profile.docs_root
        (True, ['web'], 'docs')
    """

    data: dict[str, Any]
    path: Path | None = None
    exists: bool = False

    def get(self, dotted: str, default: Any = None) -> Any:
        """Read a setting by a dotted key.

        Args:
            dotted: Key such as "plan.ac_format".
            default: Returned when the key is missing.

        Returns:
            The value, or default.

        Example:
            >>> Profile(data={"plan": {"ac_format": "simple"}}).get("plan.ac_format")
            'simple'
        """
        return get_path(self.data, dotted, default)

    # convenient accessors
    @property
    def docs_root(self) -> str:
        """The documents root without a trailing slash (`docs` by default)."""
        return str(self.get("docs.root", "docs/")).rstrip("/") or "docs"

    @property
    def remote(self) -> str:
        """How documents are stored: "shared" (pushed with the code) or "local"."""
        return self.get("docs.remote", "shared")

    @property
    def team(self) -> bool:
        """Whether two or more people work on the project."""
        return self.get("project.team") == "team"

    @property
    def clients(self) -> list[str]:
        """Screen types the project has (web · desktop · mobile)."""
        return list(self.get("project.clients") or [])

    @property
    def server(self) -> str:
        """Server kind: "none", "external" (a backend service) or "custom" (own server code)."""
        return self.get("project.server", "none")

    @property
    def knowledge(self) -> dict[str, Any] | None:
        """The knowledge store settings with defaults filled in; None when there is no store."""
        k = self.data.get("knowledge")
        if not k:
            return None
        return _deep_merge(KNOWLEDGE_DEFAULTS, k)

    @property
    def comment_language(self) -> str:
        """Language of code comments and docstrings — project.comment_language, else project.language."""
        return str(self.get("project.comment_language") or self.get("project.language") or "ko")

    @property
    def language(self) -> str:
        """Language of documents, skills and messages (project.language), fixed when the project is set up."""
        return str(self.get("project.language") or "ko")

    @property
    def names(self) -> names_mod.Names:
        """Every name the program uses for this project: the language's names plus renamed or unused protected sections."""
        return names_mod.load(self.language, self.get("docs.sections") or {}, self.get("docs.unused_sections") or [])

    @property
    def brownfield(self) -> bool:
        """Whether the project started from existing code."""
        return self.get("project.origin") == "brownfield"

    @property
    def ci_lint(self) -> str:
        """What a lint or type error does in CI (build.ci_lint): existing code starts at "warn", new code at "block"."""
        return str(self.get("build.ci_lint") or ("warn" if self.brownfield else "block"))

    @property
    def schema_paths(self) -> list[str]:
        """Glob patterns of schema files (git.schema_paths, else the defaults)."""
        return list(self.get("git.schema_paths") or DEFAULT_SCHEMA_PATHS)


def load(root: Path) -> Profile:
    """Read lantern.yaml from a project root.

    Args:
        root: Project root.

    Returns:
        The profile; the defaults (exists=False) when the file is missing.

    Raises:
        ValueError: The file is not a mapping.

    Example:
        >>> load(Path("my-app")).get("project.team")  # doctest: +SKIP
        'solo'
    """
    path = root / PROFILE_FILE
    if not path.exists():
        return Profile(data=copy.deepcopy(DEFAULTS), path=path, exists=False)
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ValueError(msg("{profile_file} is malformed (must be key: value)", profile_file=PROFILE_FILE))
    data = _deep_merge(DEFAULTS, raw)
    if "knowledge" in raw and not raw.get("knowledge"):
        data["knowledge"] = None
    _unbool(data)
    return Profile(data=data, path=path, exists=True)


def _unbool(data: dict[str, Any]) -> None:
    """YAML 1.1 reads a bare `off`/`on` as a boolean; the profile means the word (`ui_reference: off`)."""
    for key, allowed in CHOICES.items():
        val = get_path(data, key)
        if isinstance(val, bool):
            word = "on" if val else "off"
            if word in allowed:
                set_path(data, key, word)


def validate(data: dict[str, Any]) -> list[str]:
    """Check settings against the allowed values and limits.

    Args:
        data: All settings (usually merged over DEFAULTS).

    Returns:
        Human-readable problems; empty when the settings are valid.

    Example:
        >>> validate(DEFAULTS)
        []
        >>> validate({**DEFAULTS, "git": {"hooks": "loud"}})[0]
        "git.hooks: 'loud' 는 허용되지 않는 값입니다 (가능: warn | block)"
    """
    problems: list[str] = []
    for key, allowed in CHOICES.items():
        if key.startswith("knowledge.") and not data.get("knowledge"):
            continue
        val = get_path(data, key)
        if val is not None and not (key == "build.review_tool" and val == "") and val not in allowed:
            problems.append(msg("{key}: '{val}' is not allowed (available: {items})", key=key, val=val, items=" | ".join(allowed)))
    for key, allowed in LIST_CHOICES.items():
        val = get_path(data, key) or []
        if not isinstance(val, list):
            problems.append(msg("{key}: must be a list (e.g. [{allowed}])", key=key, allowed=allowed[0]))
            continue
        for item in val:
            if item not in allowed:
                problems.append(msg("{key}: '{item}' is not allowed (available: {items})", key=key, item=item, items=", ".join(allowed)))
    if re.search(r"[\s~^:?*\[\\]", str(get_path(data, "git.branch") or "")):
        problems.append(msg("git.branch: a branch name can't have spaces or any of ~ ^ : ? * [ \\"))
    if not isinstance(get_path(data, "project.external", False), bool):
        problems.append(msg("project.external must be true or false"))
    for key, minimum in MIN_INTS.items():
        val = get_path(data, key)
        if val is None:
            continue
        if not isinstance(val, int) or isinstance(val, bool):
            problems.append(msg("{key}: must be an integer", key=key))
        elif val < minimum:
            problems.append(msg("{key}: must be at least {minimum} (now {val})", key=key, minimum=minimum, val=val))
    if data.get("knowledge"):
        k = data["knowledge"]
        if not isinstance(k, dict) or not k.get("path"):
            problems.append(msg("knowledge.path: the knowledge store path is empty (delete the knowledge block if there is none)"))
        if isinstance(k, dict):
            problems += _access_problems(k)
    problems += _section_problems(data)
    problems += _part_problems(data)
    problems += _reference_problems(data)
    problems += _test_problems(data)
    problems += _integration_problems(data.get("integrations"))
    if get_path(data, "project.team") == "team" and not get_path(data, "project.members"):
        problems.append(msg("project.members: for a team (2 or more), list the owner candidates"))
    if get_path(data, "lantern") != PROFILE_VERSION:
        problems.append(msg("lantern: the file format version must be {profile_version}", profile_version=PROFILE_VERSION))
    return problems


def _integration_problems(raw: Any) -> list[str]:
    """What is wrong with the `integrations` block: each system a mapping of the known fields, each field a list."""
    if raw is None or raw == {}:
        return []
    if not isinstance(raw, dict):
        return [msg("integrations: must be a mapping of system name → rules")]
    out: list[str] = []
    fields = " · ".join(INTEGRATION_FIELDS)
    for name, body in raw.items():
        if not isinstance(body, dict):
            out.append(msg("integrations.{name}: must be a mapping ({fields})", name=name, fields=fields))
            continue
        for key, value in body.items():
            if key not in INTEGRATION_FIELDS:
                out.append(msg("integrations.{name}.{key}: unknown field ({fields})", name=name, key=key, fields=fields))
            elif not isinstance(value, list):
                out.append(msg("integrations.{name}.{key}: must be a list", name=name, key=key))
    return out


def _test_problems(data: dict[str, Any]) -> list[str]:
    """Check build.test_one (a command with a `{test}` place) and build.test_config (files, relative to the project)."""
    problems = []
    one = get_path(data, "build.test_one")
    if one and "{test}" not in str(one):
        problems.append(msg("build.test_one: the command needs a {{test}} place for the test to run (e.g. uv run pytest {{test}})"))
    files = get_path(data, "build.test_config") or []
    if not isinstance(files, list) or not all(isinstance(x, str) and x.strip() for x in files):
        problems.append(msg("build.test_config: must be a list of files or patterns (e.g. [pytest.ini, 'tests/**/conftest.py'])"))
    elif any(x.startswith(("/", "~")) or ".." in x.replace("\\", "/").split("/") for x in files):
        problems.append(msg("build.test_config: write paths relative to the project, without .. (e.g. [pytest.ini])"))
    return problems


def _access_problems(knowledge: dict[str, Any]) -> list[str]:
    """Check knowledge.allow · knowledge.deny: lists of folders inside the store, for stores that are folders."""
    problems = []
    for key in ("allow", "deny"):
        value = knowledge.get(key) or []
        if not isinstance(value, list) or not all(isinstance(x, str) and x.strip() for x in value):
            problems.append(msg("knowledge.{key}: must be a list of folders in the knowledge store (e.g. [2. Study])", key=key))
        elif any(x.startswith(("/", "~")) or ".." in x.replace("\\", "/").split("/") for x in value):
            problems.append(msg("knowledge.{key}: write folders relative to the knowledge store, without .. (e.g. [2. Study])", key=key))
        elif value and knowledge.get("type") == "notion":
            problems.append(msg("knowledge.{key}: works for obsidian · folder stores only (Notion: share only the open pages)", key=key))
    return problems


def _reference_problems(data: dict[str, Any]) -> list[str]:
    """Check that each list under references holds paths (or, for exclude, addresses)."""
    problems = []
    for key in ("rules", "terms", "domain", "exclude"):
        value = get_path(data, f"references.{key}") or []
        if not isinstance(value, list) or not all(isinstance(x, str) and x.strip() for x in value):
            problems.append(msg("references.{key}: must be a list of paths (e.g. [docs/glossary.md])", key=key))
    if not isinstance(get_path(data, "references.outside_rules", False), bool):
        problems.append(msg("references.outside_rules: must be true or false"))
    return problems


def _part_problems(data: dict[str, Any]) -> list[str]:
    """Check code.parts (folders with their own rules) and code.ignored_parts."""
    problems: list[str] = []
    parts = get_path(data, "code.parts") or []
    if not isinstance(parts, list):
        return [msg("code.parts: must be a list of parts (e.g. - path: backend)")]
    for part in parts:
        path = part.get("path") if isinstance(part, dict) else None
        if not isinstance(path, str) or not path or path.startswith(("/", ".")) or ".." in path.split("/"):
            problems.append(msg("code.parts: each part needs a folder path inside the project (e.g. path: backend)"))
            continue
        for lang in part.get("languages") or []:
            if lang not in principles.language_names():
                problems.append(
                    msg(
                        "code.parts {path}: '{lang}' is not a known language ({items})",
                        path=path,
                        lang=lang,
                        items=", ".join(principles.language_names()),
                    )
                )
        if not isinstance(part.get("ci", True), bool):
            problems.append(msg("code.parts {path}: ci must be true or false", path=path))
    if not isinstance(get_path(data, "code.ignored_parts") or [], list):
        problems.append(msg("code.ignored_parts: must be a list of folders"))
    return problems


def _section_problems(data: dict[str, Any]) -> list[str]:
    """Check project.language and the protected-section decisions (docs.sections · docs.unused_sections)."""
    language = str(get_path(data, "project.language") or "ko")
    if language not in names_mod.languages():
        return [
            msg(
                "project.language: no language pack '{language}' (available: {items})",
                language=language,
                items=", ".join(names_mod.languages()),
            )
        ]
    roles = [s.role for s in names_mod.load(language).sections()]
    problems: list[str] = []
    renamed = get_path(data, "docs.sections") or {}
    if not isinstance(renamed, dict):
        return [msg("docs.sections: must map section → new name (e.g. {{now: Today}})")]
    for role, titles in renamed.items():
        if role not in roles:
            problems.append(
                msg("docs.sections: '{role}' is not a protected section (available: {items})", role=role, items=", ".join(roles))
            )
        elif not (isinstance(titles, str) and titles.strip()) and not (
            isinstance(titles, list) and titles and all(isinstance(x, str) and x.strip() for x in titles)
        ):
            problems.append(msg("docs.sections.{role}: must be a new name (text) or a list of names", role=role))
    keep = get_path(data, "docs.keep") or []
    if not isinstance(keep, list) or not all(isinstance(x, str) and x.strip() for x in keep):
        problems.append(msg("docs.keep: must be a list of files · folders in the documents root (e.g. [updates/])"))
    unused = get_path(data, "docs.unused_sections") or []
    if not isinstance(unused, list):
        return problems + [msg("docs.unused_sections: must be a list (e.g. [schema])")]
    problems += [
        msg("docs.unused_sections: '{r}' is not a protected section (available: {items})", r=r, items=", ".join(roles))
        for r in unused
        if r not in roles
    ]
    return problems


# --------------------------------------------------------------------------- render


def _yaml_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        return "[" + ", ".join(_yaml_scalar(v) for v in value) + "]"
    s = str(value)
    dumped = yaml.safe_dump(s, allow_unicode=True, width=10_000).strip()
    if dumped.endswith("\n..."):
        dumped = dumped[:-4].strip()
    if dumped.endswith("..."):
        dumped = dumped[:-3].strip()
    return dumped


def render(data: dict[str, Any]) -> str:
    """Write settings as lantern.yaml text, with a comment explaining each key.

    Args:
        data: Settings (missing keys take the defaults).

    Returns:
        The whole file.

    Example:
        >>> render({"project": {"name": "my-app"}}).splitlines()[4]
        '  name: my-app'
    """
    d = _deep_merge(DEFAULTS, data)
    p, docs, k = d["project"], d["docs"], d.get("knowledge")
    s = _yaml_scalar
    lines = [
        msg("# lantern.yaml — what kind of project this is (the answers to /l-init). People may edit it by hand."),
        msg("lantern: {profile_version}                  # version of this file's format", profile_version=PROFILE_VERSION),
        "",
        "project:",
        f"  name: {s(p.get('name', ''))}",
        msg("  origin: {s}        # greenfield (new) | brownfield (existing code)", s=s(p["origin"])),
        msg("  team: {s}              # solo (one person) | team (2 or more)", s=s(p["team"])),
        msg("  members: {s}            # owner candidates for a team", s=s(p.get("members") or [])),
        msg("  clients: {s}          # web | desktop | mobile — several allowed", s=s(p.get("clients") or [])),
        msg(
            "  server: {s}            # none (no server) | external (a backend service like Supabase · "
            "Firebase) | custom (you write the server code — wherever it runs)",
            s=s(p["server"]),
        ),
        msg("  language: {s}              # language of documents · guidance", s=s(p.get("language", "ko"))),
        msg(
            "  comment_language: {s}    # language of code comments (docstrings · comments) — ko | en, empty follows language",
            s=s(p.get("comment_language")),
        ),
        msg(
            "  kind: {s}              # {items} — what the design principles are chosen by",
            s=s(p.get("kind")),
            items=" | ".join(principles.kind_names()),
        ),
        msg(
            "  external: {s}         # connects to outside tools · services (AI tools · payments · external APIs …)",
            s=s(bool(p.get("external"))),
        ),
        msg(
            "  languages: {s}        # languages to choose code conventions for ({items})",
            s=s(p.get("languages") or []),
            items=", ".join(principles.language_names()),
        ),
        msg(
            "  lifespan: {s}          # short (a quick try) | long (run for a long time: "
            "README · CHANGELOG · folder structure agreed with you)",
            s=s(p.get("lifespan", "short")),
        ),
        msg(
            "  code_size: {s}         # small | medium | large — measured (lantern principles detect). "
            "When it crosses a boundary, lantern doctor asks whether to raise it",
            s=s(p.get("code_size")),
        ),
        "",
        "docs:",
        f"  root: {s(docs['root'])}",
        msg(
            "  remote: {s}          # shared (pushed together) | local (documents not pushed) — change it with lantern docs-mode",
            s=s(docs["remote"]),
        ),
        msg(
            "  commit: {s}          # auto (a skill commits its work's documents when it closes) | manual (you commit them)",
            s=s(docs.get("commit", "auto")),
        ),
    ]
    if docs.get("extra"):
        lines.append(msg("  extra: {s}           # optional documents turned on (api)", s=s(docs["extra"])))
    if docs.get("keep"):
        lines.append(
            msg("  keep: {s}            # stays in the documents root when lantern legacy adopt moves the rest", s=s(docs["keep"]))
        )
    if docs.get("sections"):
        lines.append(
            msg(
                "  sections:                  # renamed protected sections (lantern sections rename) — in "
                "a list, the first is the current name"
            )
        )
        lines += [f"    {role}: {s(title)}" for role, title in docs["sections"].items()]
    if docs.get("unused_sections"):
        lines.append(msg("  unused_sections: {s}   # protected sections not used (lantern sections off)", s=s(docs["unused_sections"])))
    lines.append("")
    if k:
        k = _deep_merge(KNOWLEDGE_DEFAULTS, k)
        lines += [
            msg("knowledge:                  # the learning track. Delete this block if there is none"),
            msg("  type: {s}            # obsidian | folder (any Markdown folder) | notion", s=s(k["type"])),
            msg("  path: {s}   # Notion: the page or database new notes are made in (the 32 characters of its address)", s=s(k["path"]))
            if k["type"] == "notion"
            else f"  path: {s(k['path'])}",
        ]
        if k.get("token_env"):
            lines.append(msg("  token_env: {s}   # environment variable holding the Notion token", s=s(k["token_env"])))
        elif k["type"] == "notion":
            lines.append(
                msg(
                    "  # token_env: NOTION_TOKEN   # (Notion) the environment variable that holds the integration token; "
                    "the token itself never goes in this file"
                )
            )
        if k.get("areas_from"):
            lines.append(
                msg("  areas_from: {s}    # (optional) read this folder's categories to suggest debt-card topics", s=s(k["areas_from"]))
            )
        lines.append(
            msg("  write: {s}            # direct (write right after approval) | propose_only (draft files only)", s=s(k["write"]))
        )
        if k.get("allow"):
            lines.append(
                msg("  allow: {s}    # (optional) only these folders are open; without it, everything not in deny", s=s(k["allow"]))
            )
        if k.get("deny"):
            lines.append(msg("  deny: {s}    # (optional) folders never opened; wins over allow (lantern guard)", s=s(k["deny"])))
        lines.append("")
    else:
        lines += [msg("# knowledge: add this block once there is a knowledge store (type · path · write)"), ""]
    lines += [
        "design:",
        msg("  tool: {s}       # claude-design | figma | canva (each tool's MCP) | none", s=s(d["design"]["tool"])),
        msg("  approval: {s}  # required (always approve) | auto (skip small designs) | off", s=s(d["design"]["approval"])),
        "",
        "verify:",
        msg(
            "  browser: {s}    # auto (the AI tool's own browser control) | none (a person checks screens) | <skill or MCP name>",
            s=s(d.get("verify", {}).get("browser", "auto")),
        ),
        "",
        "git:",
        msg(
            "  hooks: {s}              # warn (warning only) | block — applies only to commit message "
            "· schema log · document format checks",
            s=s(d["git"]["hooks"]),
        ),
        msg("  base: {s}                 # the base branch work branches merge into (main | dev …)", s=s(d["git"]["base"])),
        msg("  # Work branch name. Default work/{{id}} makes work/W-012 by itself ({{id}} = the work's ID)"),
        msg("  # To use another rule, change it. For example:"),
        msg("  #   feature/{{id}}         → feature/W-012"),
        msg("  #   feature/{{id}}-{{slug}}  → feature/W-012-login  (a blank other than {{id}}, like {{slug}}, is named for each work)"),
        f"  branch: {s(d['git']['branch'])}",
        msg("  pr: {s}                   # none | deploy (base → deploy branch by PR) | work (each work by PR)", s=s(d["git"]["pr"])),
        msg("  deploy: {s}               # the branch that goes out, for pr: deploy", s=s(d["git"]["deploy"])),
    ]
    if d["git"].get("schema_paths"):
        lines.append(msg("  schema_paths: {s}  # where schema files are (schema log check)", s=s(d["git"]["schema_paths"])))
    lines += [
        "",
        "idea:",
        msg(
            "  capture: {s}           # manual (only when called) | ask (notice and ask) | auto (record on its own)",
            s=s(d["idea"]["capture"]),
        ),
        "plan:",
        msg("  max_questions: {s}         # questions asked at once (at least 1)", s=s(d["plan"]["max_questions"])),
        msg("  ac_format: {s}           # gwt (situation·action·result) | simple (when … then …)", s=s(d["plan"]["ac_format"])),
        msg("  ui_reference: {s}         # off | required (screen work needs a mockup to proceed)", s=s(d["plan"]["ui_reference"])),
        "learn:",
        msg(
            "  detect: {s}            # manual (only when called) | ask (ask on each question in "
            "conversation) | auto (suggest new tech, count right away if a card exists)",
            s=s(d["learn"]["detect"]),
        ),
        msg("  max_candidates: {s}        # debt candidates shown at once (at least 1)", s=s(d["learn"]["max_candidates"])),
        msg("  verify: {s}             # self (mark it yourself) | explain (try explaining it in one line)", s=s(d["learn"]["verify"])),
        "build:",
        msg(
            "  report_cycle: {s}        # work (each work) | criterion (each acceptance criterion) | "
            "task (each task) — problems are reported right away anytime",
            s=s(d["build"]["report_cycle"]),
        ),
        msg(
            "  merge_approval: {s}  # required (approve before merging) | auto (summary report after merging)",
            s=s(d["build"]["merge_approval"]),
        ),
        msg(
            "  loop: {s}                # off (check each task) | on (loop automatically until the "
            "acceptance tests pass) — lantern build-mode suggest",
            s=s(d["build"]["loop"]),
        ),
        msg("  loop_limit: {s}           # max rounds of the big loop", s=s(d["build"]["loop_limit"])),
        msg(
            "  same_ac_limit: {s}        # stop the loop when one acceptance criterion fails this many times in a row",
            s=s(d["build"]["same_ac_limit"]),
        ),
    ]
    if d["build"].get("test"):
        lines.append(msg("  test: {s}   # test command (work finish · scan --tests)", s=s(d["build"]["test"])))
    lines.append(
        msg(
            "  review: {s}              # off | on (after the build, a reviewer in a fresh context checks it against the plan "
            "and the rules)",
            s=s(d["build"]["review"]),
        )
    )
    lines.append(
        msg(
            "  review_limit: {s}        # how many times the build is fixed and reviewed again after the first review",
            s=s(d["build"]["review_limit"]),
        )
    )
    if d["build"].get("review_tool"):
        lines.append(
            msg("  review_tool: {s}    # the tool of the reviewer (empty: the same tool as the build)", s=s(d["build"]["review_tool"]))
        )
    if d["build"].get("review_model"):
        lines.append(msg("  review_model: {s}   # the model of the reviewer (empty: the tool's own)", s=s(d["build"]["review_model"])))
    if d["build"].get("test_one"):
        lines.append(
            msg("  test_one: {s}   # runs one acceptance criterion's test; {{test}} is where the test goes", s=s(d["build"]["test_one"]))
        )
    if d["build"].get("test_config"):
        lines.append(
            msg("  test_config: {s}   # test settings files (or patterns) the loop must not change", s=s(d["build"]["test_config"]))
        )
    for role in principles.COMMAND_ROLES:
        if d["build"].get(role):
            where = msg("run after editing") if role == "format" else "lantern lint · /l-build · CI"
            lines.append(
                msg(
                    "  {role}: {s}   # {role_label} command ({where})",
                    role=role,
                    s=s(d["build"][role]),
                    role_label=principles.role_label(role),
                    where=where,
                )
            )
    if d["build"].get("ci_lint"):
        lines.append(
            msg("  ci_lint: {s}   # lint and type errors in CI: warn (shown, CI passes) | block (CI fails)", s=s(d["build"]["ci_lint"]))
        )
    lines += [
        "check:",
        msg("  max_lines: {s}            # warn to split when longer (doesn't block)", s=s(d["check"]["max_lines"])),
        "report:",
        f"  views: {s(d['report']['views'])}",
    ]
    code = d.get("code") or {}
    if code.get("parts") or code.get("ignored_parts"):
        lines += [
            "code:",
            msg(
                "  # parts = sub-projects with their own package file (pyproject.toml · package.json …) — "
                "lantern parts (each gets its own AGENTS.md; ci: false leaves one out of CI)"
            ),
        ]
        body = yaml.safe_dump(
            {"parts": code.get("parts") or [], "ignored_parts": code.get("ignored_parts") or []}, allow_unicode=True, sort_keys=False
        )
        lines += ["  " + line for line in body.rstrip("\n").split("\n")]
    refs = d.get("references") or {}
    if any(refs.get(k) for k in ("rules", "terms", "domain", "exclude", "outside_rules")) or refs.get("terms_detect", "auto") != "auto":
        lines += [
            "references:",
            msg("  # material people bring in, inside the project — outside paths stay in .lantern/references.yaml (/l-ref)"),
            *(
                f"  {k}: " + yaml.safe_dump(list(refs.get(k) or []), allow_unicode=True, default_flow_style=True, width=10_000).strip()
                for k in ("rules", "terms", "domain", "exclude")
            ),
            f"  outside_rules: {'true' if refs.get('outside_rules') else 'false'}"
            + msg("    # follows company rules kept outside the project (no path or title here) — false to stop"),
            msg(
                "  terms_detect: {s}       # asked about a word the documents use: manual (nothing) | ask (ask in one line) | "
                "auto (collect as a glossary candidate, approved at wrap-up)",
                s=s(refs.get("terms_detect", "auto")),
            ),
        ]
    if d.get("integrations"):
        lines += [
            "integrations:",
            msg(
                "  # outside systems the agents work with — lantern integrations add <name>: a known one needs only its name, "
                "others say how to recognise them (commands · tools · prompts · env)"
            ),
        ]
        body = yaml.safe_dump(d["integrations"], allow_unicode=True, sort_keys=False, default_flow_style=None, width=10_000)
        lines += ["  " + line for line in body.rstrip("\n").split("\n")]
    lines.append("")
    return "\n".join(lines)


def save(root: Path, data: dict[str, Any]) -> Path:
    """Validate settings and write lantern.yaml.

    Args:
        root: Project root.
        data: Settings (missing keys take the defaults).

    Returns:
        The written file.

    Raises:
        ValueError: The settings are not valid; the message lists every problem.

    Example:
        >>> save(Path("my-app"), {"project": {"name": "my-app"}})  # doctest: +SKIP
        PosixPath('my-app/lantern.yaml')
    """
    problems = validate(_deep_merge(DEFAULTS, data))
    if problems:
        raise ValueError(msg("Invalid lantern.yaml values:\n- ") + "\n- ".join(problems))
    path = root / PROFILE_FILE
    path.write_text(render(data), encoding="utf-8")
    return path


def update(root: Path, updates: dict[str, Any]) -> None:
    """Change some values in lantern.yaml.

    When every key is already written in the file (and no value is a mapping), only those values change
    and the comments stay; otherwise the whole file is written again.

    Args:
        root: Project root.
        updates: Dotted key → new value.

    Raises:
        ValueError: The result would not be valid.

    Example:
        >>> update(Path("my-app"), {"project.code_size": "medium"})  # doctest: +SKIP
    """
    path = root / PROFILE_FILE
    data = load(root).data
    for k, v in updates.items():
        set_path(data, k, v)
    _unbool(data)
    updates = {k: get_path(data, k) for k in updates}  # a bare `on` the person typed was read as true: write the word
    problems = validate(data)
    if problems:
        raise ValueError("\n".join(problems))
    text: str | None = path.read_text(encoding="utf-8")
    for k, v in updates.items():
        # a mapping (or a list of them) spans several lines: render the whole file again instead of editing one line
        flat = not isinstance(v, dict) and not (isinstance(v, list) and any(isinstance(x, dict) for x in v))
        text = set_in_text(text, k, v) if text is not None and flat else None
    if text is None:  # a key not written in the file yet: render the whole file again
        save(root, data)
    else:
        path.write_text(text, encoding="utf-8")


def parse_value(raw: str) -> Any:
    """Parse a CLI value (`key=value`) with YAML rules.

    Args:
        raw: The text after "=".

    Returns:
        The parsed value; the text itself when it is not valid YAML.

    Example:
        >>> parse_value("[web, mobile]"), parse_value("3"), parse_value("true"), parse_value("a: [")
        (['web', 'mobile'], 3, True, 'a: [')
    """
    try:
        return yaml.safe_load(raw)
    except yaml.YAMLError:
        return raw


# --------------------------------------------------------------------------- enabled docs


@dataclass
class DocSpec:
    """One document or folder the answers turn on.

    Attributes:
        key: Stable key, e.g. "screens".
        path: Path from the documents root; folders end with "/".
        template: The template to fill; None for folders and generated files.
        reason: Why it is on, shown to the user.
        sections: Client sections to keep in the document (web · desktop · mobile).
        variant: Which variant of the template to use, e.g. the data document for a server DB.

    Example:
        >>> spec = enabled_docs(Profile(data={"project": {"clients": ["web"]}}))[-2]
        >>> spec.key, spec.sections
        ('platform', ['web'])
    """

    key: str
    path: str  # relative to docs root; folders end with "/"
    template: str | None
    reason: str
    sections: list[str] = field(default_factory=list)  # client sections to keep
    variant: str | None = None


DATA_VARIANT = {"none": "on-device storage", "external": "external DB", "custom": "server DB"}
CLIENT_LABEL = {"web": "web", "desktop": "desktop", "mobile": "mobile"}


def data_variant(server: str) -> str:
    """Name where the data lives for a server answer, in the project's language.

    Args:
        server: project.server (none · external · custom).

    Returns:
        The name, e.g. "서버 DB"; an unknown answer as it is.

    Example:
        >>> data_variant("custom"), data_variant("other")
        ('서버 DB', 'other')
    """
    return msg(DATA_VARIANT[server]) if server in DATA_VARIANT else server


def client_label(client: str) -> str:
    """Name a client kind in the project's language.

    Args:
        client: One of project.clients (web · desktop · mobile).

    Returns:
        The name, e.g. "모바일"; an unknown kind as it is.

    Example:
        >>> client_label("mobile")
        '모바일'
    """
    return msg(CLIENT_LABEL[client]) if client in CLIENT_LABEL else client


# Where each single document lives: doc key → the names.yaml folders it sits in, outermost first (() = the documents root).
# The document's name is names.yaml docs[<key with - as _>]. enabled_docs and the layout check both read this table.
DOC_FOLDERS: dict[str, tuple[str, ...]] = {
    "moc": (),
    "project-definition": ("current",),
    "features": ("current",),
    "architecture": ("current",),
    "data": ("current", "data"),
    "screens": ("current", "screens"),
    "platform": ("current",),
    "api": ("current",),
    "deploy": ("deploy_ops",),
    "server-ops": ("deploy_ops",),
    "unit-log": ("rules",),
    "task-rules": ("rules",),
    "glossary": ("rules",),
    "tech-criteria": ("rules",),
    "repo-files": ("rules",),
    "design-system": ("rules",),
    "collab": ("rules",),
    "principles": ("rules",),
    "known-tech": ("debt",),
    "debt-status": ("debt",),
    "legacy-map": ("legacy",),
    "domain-moc": ("domain",),
}


def doc_place(names: names_mod.Names, key: str) -> str:
    """Return where a single document lives, from the documents root.

    Args:
        names: The project's names.
        key: Doc key, e.g. "deploy" (a key of DOC_FOLDERS).

    Returns:
        The path with the `.md` file name.

    Example:
        >>> from .names import load
        >>> doc_place(load("ko"), "deploy"), doc_place(load("ko"), "data")
        ('3. 현재 상태/배포 · 운영/배포.md', '3. 현재 상태/데이터/데이터.md')
    """
    return "/".join([*(names.folder(f) for f in DOC_FOLDERS[key]), names.file(key.replace("-", "_"))])


def enabled_docs(profile: Profile) -> list[DocSpec]:
    """List the documents and folders the answers turn on.

    Args:
        profile: The project's settings.

    Returns:
        The documents, always-on ones first.

    Example:
        >>> keys = [d.key for d in enabled_docs(Profile(data={"project": {"server": "custom"}}))]
        >>> "api" in keys, "screens" in keys
        (True, False)
    """
    clients = profile.clients
    server = profile.server
    extra = set(profile.get("docs.extra") or [])
    n = profile.names
    f = n.folder

    def doc(key: str, reason: str, **kw: Any) -> DocSpec:
        """A document named by its role, created from the template of the same name, where DOC_FOLDERS puts it."""
        return DocSpec(key, doc_place(n, key), n.doc(key.replace("-", "_")), reason, **kw)

    def generated(key: str, reason: str) -> DocSpec:
        """A document lantern writes itself (no template)."""
        return DocSpec(key, doc_place(n, key), None, reason)

    def folder(key: str, reason: str, folder_key: str = "") -> DocSpec:
        """A folder; folder_key names it in names.yaml when it differs from the key."""
        return DocSpec(key, f(folder_key or key) + "/", None, reason)

    data_dir = f"{f('current')}/{f('data')}"
    out: list[DocSpec] = [
        doc("moc", msg("always")),
        folder("templates", msg("always")),
        folder("ideas", msg("always")),
        folder("works", msg("always")),
        folder("archive", msg("always")),
        doc("project-definition", msg("always")),
        doc("features", msg("always")),
        doc("architecture", msg("always")),
        doc("data", msg("always ({get})", get=data_variant(server)), variant=data_variant(server) if server in DATA_VARIANT else None),
        DocSpec("schema", f"{data_dir}/schema.dbml", None, msg("data source (DBML)")),
        folder("rules", msg("always")),
        folder("decisions", msg("always")),
        doc("unit-log", msg("always")),
        doc("task-rules", msg("always")),
        doc("glossary", msg("always")),
        doc("tech-criteria", msg("always")),
        doc("repo-files", msg("always")),
        folder("domain", msg("always")),
        generated("domain-moc", msg("always (generated)")),
        folder("reports", msg("always"), "past_reports"),
    ]
    if clients:
        labels = ", ".join(client_label(c) for c in clients if c in CLIENT_LABEL)
        out += [
            doc("screens", msg("clients: {labels}", labels=labels)),
            doc("design-system", msg("clients: {labels}", labels=labels)),
            doc("platform", msg("clients: {labels}", labels=labels), sections=list(clients)),
            doc("deploy", msg("clients: {labels}", labels=labels), sections=list(clients)),
        ]
    if server == "custom" or (server == "external" and "api" in extra):
        out.append(doc("api", msg("custom server") if server == "custom" else msg("external service + API on")))
    if server in ("custom", "external"):  # an outside service still has keys, permissions, backups and limits to keep track of
        out.append(doc("server-ops", msg("custom server") if server == "custom" else msg("external service")))
    if profile.team:
        out += [doc("collab", msg("2 or more people")), folder("meetings", msg("2 or more people"))]
    if profile.knowledge:
        out += [
            folder("debt-cards", msg("knowledge store (the learning track)"), "debt_cards"),
            generated("debt-status", msg("knowledge store (generated)")),
            doc("known-tech", msg("knowledge store")),
        ]
    if profile.get("project.kind"):
        out.append(generated("principles", msg("project kind set (generated)")))
    if profile.brownfield:
        out += [folder("legacy", msg("brownfield")), doc("legacy-map", msg("brownfield"))]
    return out


# Doc keys that may become "사용 안 함" (inactive) when answers change. Folders are never removed.
OPTIONAL_DOC_KEYS = {"screens", "design-system", "platform", "deploy", "api", "server-ops", "collab", "known-tech", "legacy-map"}

# Which /l-init follow-up questions a newly enabled doc needs (English; msg() translates them).
FOLLOW_UP_QUESTIONS = {
    "deploy": "How it's deployed (hosting · stores · signing …)",
    "platform": "Platform integration (push · deep links · URL schemes …)",
    "api": "API style (REST · GraphQL …) and authentication",
    "server-ops": "Where the server or outside service runs and how it's run",
    "collab": "Team member names (project.members) and review · branch rules",
    "known-tech": "Technologies you already know well (left out of debt candidates)",
}


_KEY_LINE = re.compile(r"^(\s*)([A-Za-z_]+):(\s*)([^#\n]*?)(\s*#.*)?$")


def set_in_text(text: str, dotted: str, value: Any) -> str | None:
    r"""Replace one scalar value in lantern.yaml text, keeping comments.

    Args:
        text: The lantern.yaml text.
        dotted: Key such as "git.hooks".
        value: The new value.

    Returns:
        The changed text; None when the key is not written in the text.

    Example:
        >>> set_in_text("git:\n  hooks: warn   # warn | block\n", "git.hooks", "block")
        'git:\n  hooks: block  # warn | block\n'
        >>> set_in_text("git:\n", "git.base", "dev") is None
        True
    """
    parts = dotted.split(".")
    lines = text.split("\n")
    depth = 0
    start, end = 0, len(lines)
    for depth, part in enumerate(parts):
        indent = "  " * depth
        found = None
        for i in range(start, end):
            m = _KEY_LINE.match(lines[i])
            if m and m.group(1) == indent and m.group(2) == part:
                found = i
                break
        if found is None:
            return None
        if depth == len(parts) - 1:
            m = _KEY_LINE.match(lines[found])
            assert m
            comment = (m.group(5) or "").strip()
            new_line = f"{indent}{part}: {_yaml_scalar(value)}"
            if comment:
                new_line += "  " + comment
            lines[found] = new_line
            return "\n".join(lines)
        # narrow the block to the children of this key
        start = found + 1
        new_end = len(lines)
        for j in range(start, end):
            stripped = lines[j]
            if stripped.strip() and not stripped.startswith("  " * (depth + 1)) and not stripped.lstrip().startswith("#"):
                new_end = j
                break
        end = new_end
    return None
