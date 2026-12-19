"""The kanban as one HTML file: the Obsidian plugin's own drawing code, with a stand-in for Obsidian."""

import json
import re

from conftest import init_project
from lanternspec import resources
from lanternspec.core.state import IGNORED


def _page(repo):
    return repo.root / ".lantern/kanban.html"


def _data(page):
    text = page.read_text(encoding="utf-8")
    return json.loads(text.split('<script type="application/json" id="data">')[1].split("</script>")[0])


def test_the_report_writes_the_kanban_as_a_page_even_without_obsidian(repo):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    _, out = repo("report", "--views", "kanban")
    assert ".lantern/kanban.html" in out
    assert "```lantern-kanban" not in (repo.root / "docs/4. 운영 기록/보고/현황.md").read_text(encoding="utf-8")  # no plugin here
    assert [(w["id"], w["stage"]) for w in _data(_page(repo))["works"]] == [("W-001", "plan")]
    assert "kanban.html" in IGNORED  # redrawn on every change, so it stays out of git


def test_the_page_follows_a_stage_change_and_is_left_alone_without_the_kanban_view(repo):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    repo("scaffold", "doc", "W-001", "설계")
    assert _data(_page(repo))["works"][0]["stage"] == "design"
    _page(repo).unlink()
    _, out = repo("report", "--views", "debt")
    assert not _page(repo).exists() and "kanban.html" not in out


def test_the_page_needs_nothing_from_outside_and_a_name_cannot_break_out_of_its_data(repo):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    tasks = repo.root / "docs/2. 작업/W-001 로그인/할 일.md"
    title = "</script><script>alert(1)</script> `코드`"
    tasks.write_text(f"- [ ] W-001-T01 {title} [크기:: S]\n", encoding="utf-8")
    repo("report", "--views", "kanban")
    text = _page(repo).read_text(encoding="utf-8")
    assert "<script>alert" not in text
    assert "</script><script>alert(1)" in _data(_page(repo))["works"][0]["tasks"][0]["title"]
    assert not re.search(r"""(?:src|href)=|@import|url\(""", text)  # one file: opens offline, sends nothing


def test_the_page_runs_the_plugin_as_shipped_and_stands_in_for_all_it_uses(repo):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    repo("report", "--views", "kanban")
    plugin = resources.read_text("obsidian/lantern-kanban/main.js")
    styles = resources.read_text("obsidian/lantern-kanban/styles.css")
    text = _page(repo).read_text(encoding="utf-8")
    assert plugin in text and styles in text
    stand_in, theme = resources.read_text("web/obsidian.js"), resources.read_text("web/theme.css")
    names = re.search(r"const \{([^}]*)\} = require\(\"obsidian\"\)", plugin)
    assert names
    for name in names[1].split(","):
        assert f"class {name.strip()} " in stand_in
    for helper in set(re.findall(r"\.(createEl|createDiv|createSpan|appendText|addClass|removeClass|toggleClass|empty|setText)\(", plugin)):
        assert f"{helper}(" in stand_in, helper
    for helper in set(re.findall(r"app\?\.(\w+)\?\.\(", plugin)):
        assert f"{helper}(" in stand_in, helper
    for variable in set(re.findall(r"var\((--(?!lk-)\w[\w-]*)\)", styles)) - {"--c", "--f", "--v"}:
        assert f"{variable}:" in theme, variable
    assert "</script" not in plugin + stand_in and "</style" not in styles + theme
