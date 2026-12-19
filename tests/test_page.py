"""The kanban and the timeline as HTML files: the Obsidian plugins' own drawing code, with a stand-in for Obsidian."""

import json
import re

import pytest

from conftest import init_project
from lanternspec import resources
from lanternspec.core.state import IGNORED

VIEWS = ("kanban", "timeline")


def _page(repo, view):
    return repo.root / f".lantern/{view}.html"


def _data(page):
    text = page.read_text(encoding="utf-8")
    return json.loads(text.split('<script type="application/json" id="data">')[1].split("</script>")[0])


def _tasks(repo, text):
    (repo.root / "docs/2. 작업/W-001 로그인/할 일.md").write_text(text, encoding="utf-8")


@pytest.mark.parametrize("view", VIEWS)
def test_the_report_writes_each_chart_as_a_page_even_without_obsidian(repo, view):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    _, out = repo("report", "--views", view)
    assert f".lantern/{view}.html" in out
    assert f"```lantern-{view}" not in (repo.root / "docs/4. 운영 기록/보고/현황.md").read_text(encoding="utf-8")  # no plugin here
    assert [w["id"] for w in _data(_page(repo, view))["works"]] == ["W-001"]
    assert f"{view}.html" in IGNORED  # redrawn on every change, so it stays out of git


def test_the_pages_follow_a_change_and_are_left_alone_when_their_view_is_not_asked_for(repo):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    repo("scaffold", "doc", "W-001", "설계")
    assert _data(_page(repo, "kanban"))["works"][0]["stage"] == "design"
    repo("scaffold", "doc", "W-001", "할 일")
    repo("task", "add", "W-001", "버튼", "--size", "S", "--ac", "AC-1")
    repo("task", "start", "W-001-T01", "--by", "claude-opus-5-5")
    assert _data(_page(repo, "timeline"))["works"][0]["tasks"][0]["state"] == "doing"
    for view in VIEWS:
        _page(repo, view).unlink()
    _, out = repo("report", "--views", "debt")
    assert not any(_page(repo, view).exists() for view in VIEWS) and ".html" not in out


@pytest.mark.parametrize("view", VIEWS)
def test_a_page_needs_nothing_from_outside_and_a_name_cannot_break_out_of_its_data(repo, view):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    _tasks(repo, "- [ ] W-001-T01 </script><script>alert(1)</script> `코드` [크기:: S]\n")
    repo("report", "--views", view)
    text = _page(repo, view).read_text(encoding="utf-8")
    assert "<script>alert" not in text
    assert "</script><script>alert(1)" in _data(_page(repo, view))["works"][0]["tasks"][0]["title"]
    assert not re.search(r"""(?:src|href)=|@import|url\(""", text)  # one file: opens offline, sends nothing


@pytest.mark.parametrize("view", VIEWS)
def test_a_page_runs_the_plugin_as_shipped_and_stands_in_for_all_it_uses(repo, view):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    repo("report", "--views", view)
    plugin = resources.read_text(f"obsidian/lantern-{view}/main.js")
    styles = resources.read_text(f"obsidian/lantern-{view}/styles.css")
    text = _page(repo, view).read_text(encoding="utf-8")
    assert plugin in text and styles in text
    stand_in, theme = resources.read_text("web/obsidian.js"), resources.read_text("web/theme.css")
    names = re.search(r"const \{([^}]*)\} = require\(\"obsidian\"\)", plugin)
    assert names
    writing = {"Notice", "TFile"}  # only for following and changing the tasks file, which a page never does
    for name in {n.strip() for n in names[1].split(",")} - writing:
        assert f"class {name} " in stand_in
    used = set(re.findall(r"\.(createEl|createDiv|createSpan|appendText|addClass|removeClass|toggleClass|empty|setText)\(", plugin))
    for groups in re.findall(r"app\?\.(\w+)\?\.\(|app\.workspace\.(\w+)\(|this\.(register)\(", plugin):
        used |= {name for name in groups if name}
    for helper in used:
        assert f"{helper}(" in stand_in, helper
    own = set(re.findall(r"(--[\w-]+)\s*:", styles)) | set(re.findall(r"setProperty\(\"(--[\w-]+)\"", plugin))
    for variable in set(re.findall(r"var\((--[\w-]+)\)", styles)) - own:
        assert f"{variable}:" in theme, variable
    assert "</script" not in plugin + stand_in and "</style" not in styles + theme


def test_the_timeline_page_is_for_looking_only(repo):
    init_project(repo)
    repo("scaffold", "work", "로그인")
    _tasks(repo, "- [ ] W-001-T01 버튼 [크기:: M] [시작 예정:: 2026-11-02] [마감 예정:: 2026-11-04]\n")
    repo("report", "--views", "timeline")
    assert "fields" not in _data(_page(repo, "timeline"))
    code = resources.read_text("obsidian/lantern-timeline/main.js")
    # without the fields the plugin neither follows the tasks file nor lets a task be dragged
    assert "if (!this.data.fields) return;" in code
    assert 'if (task.state !== "todo" || !this.data.fields) continue;' in code
    assert 'if (this.data.fields) chip.addEventListener("pointerdown"' in code
    assert code.count('addEventListener("pointerdown"') == 2
