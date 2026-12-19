"""The kanban and the timeline as HTML files, for looking at them outside Obsidian (any browser, or the browser pane of an AI app).

Responsibilities:
    - put a Lantern plugin's own code and styles, a stand-in for Obsidian and the chart's data into one file

Not here:
    - what a chart shows → report/views.py (kanban_data · timeline_data)
    - how it is drawn → resources/obsidian/lantern-*/ (the same code Obsidian runs)
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from .. import resources
from ..core.messages import msg
from ..core.project import Project, now_minute, write
from ..core.state import ensure_state_dir
from . import obsidian

PLUGIN_OF = {"kanban": obsidian.KANBAN_PLUGIN, "timeline": obsidian.TIMELINE_PLUGIN}  # the views that have a page


def path_of(project: Project, view: str) -> Path:
    """Return where a view's page is written: in `.lantern/`, out of git, as it is redrawn on every stage and task change.

    Args:
        project: The project.
        view: A view of PLUGIN_OF.

    Returns:
        The page's path (it may not exist).

    Example:
        >>> path_of(project, "kanban").name  # doctest: +SKIP
        'kanban.html'
    """
    return project.state / f"{view}.html"


def render(plugin: str, data: dict[str, Any], title: str, note: str, language: str) -> str:
    r"""Build a page: one file that opens offline and loads nothing from outside.

    Args:
        plugin: The bundled plugin that draws it, e.g. "lantern-kanban".
        data: What the plugin draws.
        title: The page's heading.
        note: One line beside the heading.
        language: The page's language code, e.g. "ko".

    Returns:
        The whole HTML document.

    Example:
        >>> page = render("lantern-kanban", {"works": [{"name": "</script>"}]}, "Kanban · a<b", "as of now", "en")
        >>> "<h1>Kanban · a&lt;b</h1>" in page, '"name":"\\u003c/script>"' in page
        (True, True)
    """
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")  # a "</script>" in a name ends the block
    theme, styles = resources.read_text("web/theme.css"), resources.read_text(f"obsidian/{plugin}/styles.css")
    stand_in, code = resources.read_text("web/obsidian.js"), resources.read_text(f"obsidian/{plugin}/main.js")
    return f"""<!doctype html>
<html lang="{html.escape(language)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
{theme}
{styles}
</style>
</head>
<body>
<header><h1>{html.escape(title)}</h1><p>{html.escape(note)}</p></header>
<main id="view"></main>
<script type="application/json" id="data">{text}</script>
<script>
{stand_in}
runPlugin((module, require) => {{
{code}
}});
</script>
</body>
</html>
"""


def write_page(project: Project, view: str, title: str, data: dict[str, Any]) -> Path:
    """Write a view's page into the project's state folder, for looking only.

    The timeline plugin edits the tasks file when its data says how to read one (`fields`); a page can't, so that is left out
    and the plugin draws without dragging.

    Args:
        project: The project.
        view: A view of PLUGIN_OF.
        title: The view's name.
        data: What the view's plugin draws.

    Returns:
        The page's path.

    Example:
        >>> write_page(project, "kanban", "Kanban", kanban_data(project)).name  # doctest: +SKIP
        'kanban.html'
    """
    ensure_state_dir(project)
    shown = {key: value for key, value in data.items() if key != "fields"}
    note = msg("As of {now_minute} — reload after a stage or task changes", now_minute=now_minute())
    write(path_of(project, view), render(PLUGIN_OF[view], shown, f"{title} · {project.root.name}", note, project.language))
    return path_of(project, view)
