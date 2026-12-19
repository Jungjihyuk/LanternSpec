"""The kanban as one HTML file, for looking at it outside Obsidian (any browser, or the browser pane of an AI app).

Responsibilities:
    - put the Lantern Kanban plugin's own code and styles, a stand-in for Obsidian and the board's data into one file

Not here:
    - what the board shows → report/views.py (kanban_data)
    - how it is drawn → resources/obsidian/lantern-kanban/ (the same code Obsidian runs)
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

KANBAN_PAGE = "kanban.html"  # in .lantern/, out of git: it is redrawn on every stage and task change


def kanban_path(project: Project) -> Path:
    """Return where the kanban page is written.

    Args:
        project: The project.

    Returns:
        The page's path (it may not exist).

    Example:
        >>> kanban_path(project).name  # doctest: +SKIP
        'kanban.html'
    """
    return project.state / KANBAN_PAGE


def kanban_html(data: dict[str, Any], title: str, note: str, language: str) -> str:
    r"""Build the page: one file that opens offline and loads nothing from outside.

    Args:
        data: The board's data (views.kanban_data).
        title: The page's heading.
        note: One line beside the heading.
        language: The page's language code, e.g. "ko".

    Returns:
        The whole HTML document.

    Example:
        >>> page = kanban_html({"works": [{"name": "</script>"}]}, "Kanban · a<b", "as of now", "en")
        >>> "<h1>Kanban · a&lt;b</h1>" in page, '"name":"\\u003c/script>"' in page
        (True, True)
    """
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")  # a "</script>" in a name ends the block
    theme, styles = resources.read_text("web/theme.css"), resources.read_text("obsidian/lantern-kanban/styles.css")
    stand_in, plugin = resources.read_text("web/obsidian.js"), resources.read_text("obsidian/lantern-kanban/main.js")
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
{plugin}
}});
</script>
</body>
</html>
"""


def write_kanban(project: Project, data: dict[str, Any]) -> Path:
    """Write the kanban page into the project's state folder.

    Args:
        project: The project.
        data: The board's data (views.kanban_data).

    Returns:
        The page's path.

    Example:
        >>> write_kanban(project, kanban_data(project)).name  # doctest: +SKIP
        'kanban.html'
    """
    ensure_state_dir(project)
    title = f"{msg('🗂 Kanban')} · {project.root.name}"
    note = msg("As of {now_minute} — reload after a stage or task changes", now_minute=now_minute())
    write(kanban_path(project), kanban_html(data, title, note, project.language))
    return kanban_path(project)
