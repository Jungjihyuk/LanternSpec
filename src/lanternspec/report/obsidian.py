"""Build the settings for opening docs/ as an Obsidian vault (.obsidian) and per-type Metadata Menu fields, from enums.yaml.

Responsibilities:
    - a Metadata Menu fileClass file per document type — status · kind · topic choices come from enums.yaml
    - merge LanternSpec's share of docs/.obsidian settings (other user settings stay)
    - CSS snippet: folder colors per document stage · folder and file icons · the mode button · callout · quote styles (any theme)
    - download the recommended plugins' official releases (Dataview · Metadata Menu · Excalidraw) (install_plugins)
    - copy the plugins bundled with the package (Lantern Timeline · Lantern Kanban), for projects that use Obsidian plugins;
      a bundled plugin is turned on when it first arrives, and a person who turns it off later keeps it off

Not here:
    - renaming choices → core/meta.py (rename_enum_value) — write_vault runs again afterwards
    - deciding when to download plugins → /l-init asks and calls lantern obsidian plugins
"""

from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

from .. import resources
from ..core.enums import Enums
from ..core.messages import msg
from ..core.names import Names
from ..core.project import Project, read, write

PLUGINS = {  # recommended plugin id → GitHub repo. [key:: value] display (tasks) · field choices (status · kind · topic) · diagrams
    "dataview": "blacksmithgu/obsidian-dataview",
    "metadata-menu": "mdelobelle/metadatamenu",
    "obsidian-excalidraw-plugin": "zsviczian/obsidian-excalidraw-plugin",
}
# Bundled in resources/obsidian/<id>/, so they need no download and follow this package's version.
# Each draws the code block of its own name, which report/views.py writes.
TIMELINE_PLUGIN = "lantern-timeline"
KANBAN_PLUGIN = "lantern-kanban"
BUNDLED_PLUGINS = (TIMELINE_PLUGIN, KANBAN_PLUGIN)
PLUGIN_FILES = ("main.js", "manifest.json", "styles.css")  # official release files of a community plugin (styles.css may be missing)
RELEASE_URL = "https://github.com/{repo}/releases/latest/download/{file}"
VAULT_GITIGNORE = """# {note}
workspace*.json
plugins/*/main.js
plugins/*/manifest.json
plugins/*/styles.css
"""
TYPE_FIELD = "type"  # the document-type field = the key Metadata Menu picks the fileClass by
PROPERTY_TYPES = {  # Obsidian Properties field types (types.json)
    "created": "date",
    "updated": "date",
    "resolved": "date",
    "last_asked": "date",
    "links": "multitext",
    "code": "multitext",
    "attendees": "multitext",
    "aliases": "aliases",
    "ask_count": "number",
    "generated": "checkbox",
    "ui": "checkbox",
}
APP_DEFAULTS = {
    "alwaysUpdateLinks": True,  # renaming a file updates its [[links]]
    "showInlineTitle": True,
    "showUnsupportedFiles": True,  # .excalidraw · .dbml files are in the file list too, not only what Obsidian opens itself
}
SNIPPET = "lanternspec"  # .obsidian/snippets/lanternspec.css — folder colors · file icons · callout · quote styles · line width
# The widest a note gets with "readable line length" on (Obsidian's own is 700px): wide enough for the kanban's five columns.
LINE_WIDTH = "960px"
FOLDER_COLORS = {  # top-level folder → (light color, dark color). A rainbow in the file list's order, pink last
    "debt": ("#d64545", "#f07171"),
    "domain": ("#d9730d", "#f59a4b"),
    "templates": ("#c79100", "#e8c14a"),
    "ideas": ("#2f9e44", "#5fcf75"),
    "works": ("#0b8a83", "#3fc4bc"),
    "current": ("#1c6fd1", "#5b9ef0"),
    "ops": ("#7c4dcc", "#a685e8"),
    "legacy": ("#c2255c", "#f06595"),
}


def field_id(doc_type: str, name: str) -> str:
    """Make the id of a Metadata Menu fileClass field — stable across rebuilds (field order and views are keyed by id).

    Args:
        doc_type: Document type, e.g. "debt".
        name: Field name, e.g. "status".

    Returns:
        A 6-character id.

    Example:
        >>> field_id("debt", "status") == field_id("debt", "status"), len(field_id("debt", "status"))
        (True, 6)
    """
    return hashlib.sha1(f"{doc_type}.{name}".encode()).hexdigest()[:6]


def file_class(enums: Enums, doc_type: str) -> str:
    r"""Build the Metadata Menu fileClass file for one document type.

    One select field per enums.yaml list that applies to the type. The type field is left out — it selects the fileClass.

    Args:
        enums: The project's choice lists.
        doc_type: Document type, e.g. "debt".

    Returns:
        Markdown with `fields` in its frontmatter.

    Example:
        >>> from lanternspec.core.enums import load
        >>> text = file_class(load(), "debt")
        >>> meta = yaml.safe_load(text.split("---")[1])
        >>> [f["name"] for f in meta["fields"]], meta["fields"][0]["options"]["valuesList"]["1"]
        (['kind', 'status', 'area'], '이해')
    """
    fields = []
    for name, enum in enums.rules_for(doc_type).items():
        if name == TYPE_FIELD:
            continue
        fields.append(
            {
                "name": name,
                "type": "Select",
                "options": {"sourceType": "ValuesList", "valuesList": {str(i): v for i, v in enumerate(enum.values, 1)}},
                "path": "",
                "id": field_id(doc_type, name),
            }
        )
    meta = {
        "fields": fields,
        "limit": 20,
        "mapWithTag": False,
        "tagNames": None,
        "filesPaths": None,
        "bookmarksGroups": None,
        "excludes": None,
        "extends": None,
        "savedViews": [],
        "favoriteView": None,
        "fieldsOrder": [f["id"] for f in fields],
    }
    head = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False).rstrip()
    return msg(
        "---\n{head}\n---\n> ⚙️ Generated — from enums.yaml (`lantern upgrade` · `lantern enums rename`). Don't edit by hand.\n", head=head
    )


def _icon(paths: str) -> str:
    """Make a CSS url() of a 24px stroke icon (Lucide shapes, as Obsidian's own icons) for use as a mask."""
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' "
        f"stroke-linecap='round' stroke-linejoin='round'>{paths}</svg>"
    )
    return f'url("data:image/svg+xml,{svg}")'


ICONS = {
    "folder": _icon(
        "<path d='M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z'/>"
    ),
    "folder-open": _icon(
        "<path d='m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9"
        "a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2'/>"
    ),
    "file": _icon(
        "<path d='M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z'/><path d='M14 2v4a2 2 0 0 0 2 2h4'/>"
        "<path d='M16 13H8'/><path d='M16 17H8'/><path d='M10 9H8'/>"
    ),
    "book-open": _icon(
        "<path d='M12 7v14'/><path d='M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13"
        "a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z'/>"
    ),
    "square-pen": _icon(
        "<path d='M12 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7'/>"
        "<path d='M18.375 2.625a1 1 0 0 1 3 3l-9.013 9.014a2 2 0 0 1-.853.505l-2.873.84a.5.5 0 0 1-.62-.62l.84-2.873"
        "a2 2 0 0 1 .506-.852z'/>"
    ),
}

FILE_ICONS = """
/* ICON_NOTE */
.nav-files-container .nav-folder-title .collapse-icon { display: none; }
.nav-folder:not(.mod-root) .nav-folder > .nav-folder-title {
  color: var(--ls-folder, var(--nav-item-color));
  font-weight: 600;
}
.nav-file-title-content::before,
.nav-folder:not(.mod-root) .nav-folder > .nav-folder-title .nav-folder-title-content::before {
  content: "";
  display: inline-block;
  width: 14px;
  height: 14px;
  margin-inline-end: 6px;
  vertical-align: -2px;
  background-color: var(--ls-folder, var(--text-muted));
  opacity: 0.75;
  -webkit-mask: var(--ls-icon) no-repeat center / contain;
  mask: var(--ls-icon) no-repeat center / contain;
}
.nav-file-title-content::before { --ls-icon: ICON_FILE; }
.nav-folder-title-content::before { --ls-icon: ICON_FOLDER; }
.nav-folder:not(.is-collapsed) > .nav-folder-title .nav-folder-title-content::before { --ls-icon: ICON_FOLDER_OPEN; }
"""

# Obsidian's mode button shows what a click does (a pencil while reading). These rules make it show the mode the note
# is in instead — a book while reading, a pen in the accent color while editing — by the icon the button carries.
VIEW_MODE = """
/* VIEW_NOTE */
.workspace-leaf-content[data-type="markdown"] .view-action
  :is(svg.lucide-edit-3, svg.lucide-pencil, svg.lucide-book-open) > * {
  display: none;
}
.workspace-leaf-content[data-type="markdown"] .view-action
  :is(svg.lucide-edit-3, svg.lucide-pencil, svg.lucide-book-open) {
  background-color: currentColor;
  -webkit-mask: var(--ls-view-icon) no-repeat center / contain;
  mask: var(--ls-view-icon) no-repeat center / contain;
}
.workspace-leaf-content[data-type="markdown"] .view-action :is(svg.lucide-edit-3, svg.lucide-pencil) {
  --ls-view-icon: ICON_READING;
}
.workspace-leaf-content[data-type="markdown"] .view-action svg.lucide-book-open { --ls-view-icon: ICON_EDITING; }
.workspace-leaf-content[data-type="markdown"] .view-action:has(svg.lucide-book-open) {
  color: var(--interactive-accent);
  background-color: color-mix(in srgb, var(--interactive-accent) 15%, transparent);
}
"""

CALLOUT_AND_QUOTE = """
/* CALLOUT_NOTE */
body {
  --callout-radius: 6px;
  --callout-border-width: 0px;
  --callout-padding: 10px 14px;
  --callout-title-weight: 600;
  --blockquote-border-thickness: 4px;
  --blockquote-border-color: var(--interactive-accent);
  --blockquote-background-color: var(--background-secondary);
}

/* GUIDE_NOTE */
.callout[data-callout="guide"] {
  background: transparent;
  opacity: 0.7;
  font-size: var(--font-smaller);
  --callout-padding: 4px 10px;
}

/* QUOTE_NOTE */
.markdown-rendered blockquote {
  margin-inline: 0;
  margin-left: 0;
  margin-right: 0;
  padding: 6px 14px;
  border-radius: 0 6px 6px 0;
}

/* TABLE_NOTE */
.markdown-rendered table th {
  background: var(--background-secondary);
  font-weight: 600;
}
.markdown-rendered table :is(td[align="center"], td[style*="text-align:center"], td[style*="text-align: center"]):has(> strong) {
  background: color-mix(in srgb, var(--interactive-accent) 7%, transparent);
}
.markdown-rendered table :is(td[align="center"], td[style*="text-align:center"], td[style*="text-align: center"]) > strong {
  color: var(--text-accent);
  font-variant-numeric: tabular-nums;
}
"""


# A task line drawn as a table row: its name on the left, wrapping, and these fields in fixed columns on the right.
# role → (width in em, gap from the right edge in em). The names show once, over the first task of a list, like a header.
TASK_COLUMNS = {
    "size": (2.5, 21.5),
    "after": (6, 15),
    "criteria": (14.5, 0),
}
# Shown small after the task's name, when a task has them: rarer fields, and the start of a task still in progress.
TASK_NOTES = ("screen", "owner", "worked_by")
# Left out of the list: the timeline shows when tasks ran and were planned.
TASK_HIDDEN = ("finish", "start_plan", "due_plan")
FIELD_FONT = 0.85


def task_fields_css(names: Names) -> str:
    """Build the CSS that draws LanternSpec task lines as table rows, in reading and live preview alike.

    The name wraps on the left; size, what must finish first and acceptance criteria sit in fixed columns on the right,
    named once over the first task of each list. Only lines with a size field change; the file keeps one line per task.
    Dataview draws each `[name:: value]` as a box whose key carries `data-dv-key`, which places it.

    Args:
        names: The project's names (task field names).

    Returns:
        CSS text.

    Example:
        >>> from lanternspec.core.names import load
        >>> css = task_fields_css(load("ko"))
        >>> 'data-dv-key="크기"' in css and 'data-dv-key="기준"' in css
        True
    """

    def key(role: str) -> str:
        return f'.inline-field-key[data-dv-key="{names.attr(role)}"]'

    def field(role: str) -> str:
        return f".dataview.inline-field:has({key(role)})"

    rows = [
        f".markdown-rendered li.task-list-item:has({key('size')})",
        f".HyperMD-task-line:has({key('size')})",
    ]
    firsts = [
        f".markdown-rendered li.task-list-item:first-child:has({key('size')})",
        f".HyperMD-task-line:has({key('size')}):not(.HyperMD-task-line + .HyperMD-task-line)",
    ]

    def each(selectors: list[str], inner: str = "") -> str:
        return ",\n".join(f"{s} {inner}".rstrip() for s in selectors)

    right = max(width + gap for width, gap in TASK_COLUMNS.values()) + 1

    def em(n: float) -> str:
        # the task line's em, fixed where the line sets it, so smaller field and label fonts (and a theme's) can't move a column
        return f"calc({n} * var(--ls-em))"

    out = [
        "",
        "@property --ls-em { syntax: '<length>'; inherits: true; initial-value: 16px; }",
        "/* "
        + msg("tasks — each line as a table row: the name wraps on the left, size · after · criteria in columns on the right")
        + " */",
        each(rows) + " {",
        "  --ls-em: 1em;",
        "  position: relative;",
        f"  padding-right: {right}em;",
        "  padding-block: 0.3em;",
        "  min-height: 2.2em;",
        "  border-bottom: 1px solid var(--background-modifier-border);",
        "}",
        "/* " + msg("the first task of a list leaves a line above it for the column names") + " */",
        each(firsts) + " {",
        "  padding-top: 1.6em;",
        "}",
        each(rows, ".dataview.inline-field") + " {",
        f"  font-size: {FIELD_FONT}em;",
        "  background: none;",
        "  padding: 0;",
        "}",
        each(rows, ".dataview.inline-field-key") + ",",
        each(rows, ".dataview.inline-field-value") + " {",
        "  font-family: var(--font-text);",
        "  background: none;",
        "  padding: 0;",
        "}",
        each(rows, ".dataview.inline-field-key") + " {",
        "  color: var(--text-faint);",
        "  padding-right: 4px;",
        "}",
        each(rows, ".dataview.inline-field-value") + " {",
        "  color: var(--text-muted);",
        "}",
    ]
    columns = ",\n".join(f"{s} {field(r)}" for s in rows for r in TASK_COLUMNS)
    out += [
        columns + " {",
        "  position: absolute;",
        f"  top: {em(0.45)};",
        "  white-space: normal;",
        "  word-break: keep-all;",
        "  line-break: strict;",
        "  overflow: hidden;",
        "  display: -webkit-box;",
        "  -webkit-box-orient: vertical;",
        "  -webkit-line-clamp: 2;",
        "}",
        "/* " + msg("column names: written once over the first task of a list, whichever fields it has") + " */",
        ",\n".join(f"{s} {field(r)} .dataview.inline-field-key" for s in rows for r in TASK_COLUMNS) + " {",
        "  display: none;",
        "}",
        ",\n".join(f"{s} {field(r)}" for s in firsts for r in TASK_COLUMNS) + " {",
        f"  top: {em(1.75)};",
        "}",
        each(firsts, f"{field('size')}") + " {",
        "  overflow: visible;",
        "}",
    ]
    labels = [(f" {field('size')}::before", "size"), ("::before", "after"), ("::after", "criteria")]
    for where, role in labels:
        width, gap = TASK_COLUMNS[role]
        inside = where.startswith(" ")  # a field's own label is placed within the field, already in the field's font
        out += [
            ",\n".join(f"{s}{where}" for s in firsts) + " {",
            f'  content: "{names.attr(role)}";',
            "  position: absolute;",
            # both land at the same height over the first task
            f"  top: {em(0.5 - 1.75)};" if inside else f"  top: {em(0.5)};",
            *(["  left: 0;"] if inside else [f"  right: {em(gap)};", f"  width: {em(width)};"]),
            f"  font-size: {em(FIELD_FONT)};",
            "  font-weight: 600;",
            "  color: var(--text-faint);",
            "}",
        ]
    for role, (width, gap) in TASK_COLUMNS.items():
        out += [
            ",\n".join(f"{s} {field(role)}" for s in rows) + " {",
            f"  right: {em(gap)};",
            f"  width: {em(width)};",
            "}",
        ]
    out += [
        "/* " + msg("rarer fields and the start of a task in progress stay small after its name") + " */",
        ",\n".join(f"{s} {field(r)}" for s in rows for r in (*TASK_NOTES, "start")) + " {",
        "  margin-left: 0.6em;",
        "}",
        "/* " + msg("when tasks ran and were planned is left to the timeline") + " */",
        ",\n".join(f"{s} {field(r)}" for s in rows for r in TASK_HIDDEN) + ",",
        ",\n".join(f"{s.replace(':has(', f':has({key("finish")}):has(', 1)} {field('start')}" for s in rows) + " {",
        "  display: none;",
        "}",
    ]
    return "\n".join(out)


def class_dir(names: Names) -> str:
    """Return the fileClass folder inside the vault (docs/), with a trailing slash — Metadata Menu uses it as a prefix as is.

    Args:
        names: The project's names (the template folder's name).

    Returns:
        e.g. "0. 템플릿/_meta/fileClass/".

    Example:
        >>> from lanternspec.core.names import load
        >>> class_dir(load("ko"))
        '0. 템플릿/_meta/fileClass/'
    """
    return f"{names.folder('templates')}/_meta/fileClass/"


def snippet_css(names: Names) -> str:
    """Build the LanternSpec CSS snippet — folder colors · file icons · mode button · callouts · quotes · line width (on any theme).

    Args:
        names: The project's names (folder names).

    Returns:
        CSS text.

    Example:
        >>> from lanternspec.core.names import load
        >>> css = snippet_css(load("ko"))
        >>> '.nav-folder-title[data-path="1. 아이디어"]' in css, ".nav-file-title-content::before" in css, "--callout-radius" in css
        (True, True, True)
        >>> "--file-line-width: 960px" in css
        True
        >>> ".view-action:has(svg.lucide-book-open)" in css  # editing: the button is lit
        True
    """
    lines = [
        msg("/* LanternSpec — folder colors · file icons · callouts · quote style. Generated (lantern upgrade) — don't edit by hand. */"),
        "",
        msg("/* folder colors by document stage — the box holds the folder and everything in it */"),
    ]
    for key, (light, dark) in FOLDER_COLORS.items():
        sel = f'.nav-folder:has(> .nav-folder-title[data-path="{names.folder(key)}"])'
        lines += [f"body {sel} {{ --ls-folder: {light}; }}", f".theme-dark {sel} {{ --ls-folder: {dark}; }}"]
    boxes = ",\n".join(f'.nav-folder:has(> .nav-folder-title[data-path="{names.folder(k)}"])' for k in FOLDER_COLORS)
    titles = ",\n".join(f'.nav-folder-title[data-path="{names.folder(k)}"]' for k in FOLDER_COLORS)
    lines += [
        "",
        boxes + " {",
        "  margin: 3px 0;",
        "  border: 1px solid var(--background-modifier-border);",
        "  border-left: 3px solid var(--ls-folder);",
        "  border-radius: 4px;",
        "  --nav-indentation-guide-color: transparent;",
        "}",
        titles + " {",
        "  color: var(--ls-folder);",
        "  font-weight: 600;",
        "}",
        FILE_ICONS.replace(
            "ICON_NOTE",
            msg("folder and file icons — the stage color, no collapse arrow (an open folder shows an open icon). Only CSS, no plugin"),
        )
        .replace("ICON_FOLDER_OPEN", ICONS["folder-open"])
        .replace("ICON_FOLDER", ICONS["folder"])
        .replace("ICON_FILE", ICONS["file"]),
        VIEW_MODE.replace(
            "VIEW_NOTE",
            msg("the mode button shows the mode the note is in — a book while reading, a pen in the accent color while editing"),
        )
        .replace("ICON_READING", ICONS["book-open"])
        .replace("ICON_EDITING", ICONS["square-pen"]),
        CALLOUT_AND_QUOTE.replace(
            "CALLOUT_NOTE",
            msg(
                "callouts (> [!abstract] and every other kind) — pale background · colored title · "
                "no border. Only variables Obsidian exposes"
            ),
        )
        .replace("GUIDE_NOTE", msg("writing notes (> [!guide]-) — folded, small and faint, so the document's own content stands out"))
        .replace("QUOTE_NOTE", msg("quotes (>) — flush left in reading mode too, the same width as callouts (no indent)"))
        .replace("TABLE_NOTE", msg("tables — tinted header and accent highlight on centered bold counts (e.g. open debt)")),
        task_fields_css(names),
        "",
        "/* " + msg("line width — how wide a note gets with readable line length on (Obsidian's default is 700px)") + " */",
        f"body {{ --file-line-width: {LINE_WIDTH}; }}",
    ]
    return "\n".join(lines)


def write_vault(project: Project) -> list[Path]:
    """(Re)write docs/ Obsidian settings and fileClass files. Unchanged files are left alone.

    Args:
        project: The project. Nothing is written without docs/.

    Returns:
        Files created or changed.

    Example:
        >>> [project.rel(p) for p in write_vault(project)][:2]  # doctest: +SKIP
        ['docs/.obsidian/app.json', 'docs/.obsidian/community-plugins.json']
    """
    if not project.docs.exists():
        return []
    enums = project.enums
    obs = project.docs / ".obsidian"
    out: list[Path] = []

    def save(path: Path, text: str) -> None:
        if not path.exists() or read(path) != text:
            write(path, text)
            out.append(path)

    save(obs / "app.json", _dump({**APP_DEFAULTS, **_load(obs / "app.json")}))
    save(obs / "snippets" / f"{SNIPPET}.css", snippet_css(project.names))
    look = _load(obs / "appearance.json")
    snippets = look.get("enabledCssSnippets") or []
    save(obs / "appearance.json", _dump({**look, "enabledCssSnippets": snippets + [SNIPPET] * (SNIPPET not in snippets)}))
    plugins = _load(obs / "community-plugins.json", [])
    uses = _uses_plugins(obs)
    # a bundled plugin is turned on only as it first arrives: one a person turned off stays off
    arriving = [p for p in BUNDLED_PLUGINS if uses and not (obs / "plugins" / p / "main.js").exists()]
    save(obs / "community-plugins.json", _dump(plugins + [p for p in [*PLUGINS, *arriving] if p not in plugins]))
    if uses:  # a newer package redraws with its own copies
        for plugin in BUNDLED_PLUGINS:
            for name, source in resources.iter_files(f"obsidian/{plugin}"):
                save(obs / "plugins" / plugin / name, source.read_text(encoding="utf-8"))
    save(
        obs / ".gitignore",
        VAULT_GITIGNORE.format(
            note=msg(
                "Generated by LanternSpec — window layout · plugin code are not committed (get the plugins with lantern obsidian plugins)"
            )
        ),
    )
    types = _load(obs / "types.json")
    save(obs / "types.json", _dump({**types, "types": {**PROPERTY_TYPES, **(types.get("types") or {})}}))
    mm = _load(obs / "plugins" / "metadata-menu" / "data.json")
    # the fileClasses only use fixed choice lists, so Metadata Menu's startup notice asking for DataviewJS doesn't apply
    mm.update({"fileClassAlias": TYPE_FIELD, "classFilesPath": class_dir(project.names), "disableDataviewPrompt": True})
    mm["presetFields"] = [f for f in mm.get("presetFields") or [] if f.get("name") not in _managed_fields(enums)]
    save(obs / "plugins" / "metadata-menu" / "data.json", _dump(mm))
    classes = project.docs / class_dir(project.names)
    wanted = {f"{t}.md": file_class(enums, t) for t in enums.values("doc_type")}
    for name, text in wanted.items():
        save(classes / name, text)
    for stale in classes.glob("*.md"):  # document types that no longer exist after a rename
        if stale.name not in wanted:
            stale.unlink()
            out.append(stale)
    return out


def _uses_plugins(obs: Path) -> bool:
    """Tell whether plugins were installed in this vault: downloaded ones, or bundled ones copied earlier."""
    return any((obs / "plugins" / p / "main.js").exists() for p in [*PLUGINS, *BUNDLED_PLUGINS])


def plugin_on(project: Project, plugin: str) -> bool:
    """Tell whether reports can draw for a bundled plugin: its code is in the vault and it is turned on.

    A plugin turned off in Obsidian would leave its code block as raw text, so reports draw without it then.

    Args:
        project: The project.
        plugin: A bundled plugin's id, e.g. "lantern-kanban".

    Returns:
        True when the plugin is there and turned on.

    Example:
        >>> plugin_on(project, KANBAN_PLUGIN)  # doctest: +SKIP
        True
    """
    obs = project.docs / ".obsidian"
    return (obs / "plugins" / plugin / "main.js").exists() and plugin in _load(obs / "community-plugins.json", [])


def install_plugins(project: Project, fetch: Callable[[str], bytes | None] | None = None) -> list[tuple[str, str]]:
    """Download the latest official releases of the recommended Obsidian plugins (PLUGINS) into docs/.obsidian/plugins/.

    Plugin settings (data.json) are not touched. Downloaded files stay out of git via .obsidian/.gitignore.

    Args:
        project: The project. docs/ must exist.
        fetch: URL → content (None if missing). Downloads from the internet by default (replaced in tests).

    Returns:
        List of (plugin id, downloaded version).

    Raises:
        RuntimeError: docs/ is missing, or main.js · manifest.json could not be downloaded.

    Example:
        >>> install_plugins(project)  # doctest: +SKIP
        [('dataview', '0.5.68'), ('metadata-menu', '0.8.12'), ('obsidian-excalidraw-plugin', '2.30.1')]
    """
    if not project.docs.exists():
        raise RuntimeError(msg("No docs/ — run lantern scaffold init first"))
    get = fetch or _download
    done: list[tuple[str, str]] = []
    for plugin_id, repo in PLUGINS.items():
        files = {f: get(RELEASE_URL.format(repo=repo, file=f)) for f in PLUGIN_FILES}
        if files["main.js"] is None or files["manifest.json"] is None:
            raise RuntimeError(
                msg("Couldn't download {plugin_id} — install it yourself from Obsidian's community plugins", plugin_id=plugin_id)
            )
        folder = project.docs / ".obsidian" / "plugins" / plugin_id
        folder.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            if data is not None:
                (folder / name).write_bytes(data)
        done.append((plugin_id, str(json.loads(files["manifest.json"]).get("version", "?"))))
    return done


def _download(url: str) -> bytes | None:
    """Download a URL; None on 404."""
    try:
        with urllib.request.urlopen(url, timeout=30) as r:  # GitHub redirects to the latest release file
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise RuntimeError(msg("Download failed ({code}): {url}", code=e.code, url=url)) from e
    except urllib.error.URLError as e:
        raise RuntimeError(msg("Can't connect to the internet: {reason}", reason=e.reason)) from e


def _managed_fields(enums: Enums) -> set[str]:
    """Field names enums.yaml defines — removed from Preset Fields since they would clash with the fileClasses."""
    return {name for e in enums.enums.values() for name in e.applies.values()}


def _load(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return {} if default is None else default
    try:
        return json.loads(read(path))
    except json.JSONDecodeError:
        return {} if default is None else default


def _dump(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
