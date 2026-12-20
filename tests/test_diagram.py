"""Diagrams: drawings edited by command keep their layout, the pictures follow them, and works hand them to the current state."""

import json
import shlex
import subprocess
import xml.etree.ElementTree as ET

import pytest

from conftest import init_project, work_dir
from lanternspec.core.enums import load as load_enums
from lanternspec.core.names import load as load_names
from lanternspec.work import diagram_svg
from lanternspec.work.diagram_scene import SHAPES, Scene
from lanternspec.work.scaffold import base_drawings

KINDS = ("decision", "structure", "concept")


def template(kind, language="ko"):
    rel = f"{load_names(language).folder('drawings')}/{load_enums(language=language).value('diagram_kind', kind)}.excalidraw"
    return Scene.parse(base_drawings(language)[rel])


def problems(scene):
    """Overlapping boxes, texts outside their box, arrows that don't touch, and references to nothing."""
    out = []
    ids = {e["id"] for e in scene.elements}
    out += ["duplicate id"] if len(ids) != len(scene.elements) else []
    boxes = [e for e in scene.elements if e["type"] in SHAPES and scene.label(e)]
    for i, a in enumerate(boxes):
        for b in boxes[i + 1 :]:
            if (
                a["x"] < b["x"] + b["width"]
                and b["x"] < a["x"] + a["width"]
                and a["y"] < b["y"] + b["height"]
                and b["y"] < a["y"] + a["height"]
            ):
                out.append(f"{a['id']} overlaps {b['id']}")
        text = scene.label(a)
        if not (a["y"] <= text["y"] and text["y"] + text["height"] <= a["y"] + a["height"]):
            out.append(f"text of {a['id']} sticks out")
    for e in scene.elements:
        out += [f"{e['id']} → {b['id']}?" for b in e.get("boundElements") or [] if b["id"] not in ids]
        for side, at in (("startBinding", 0), ("endBinding", -1)):
            if e.get(side):
                box = scene.by_id(e[side]["elementId"])
                x, y = e["x"] + e["points"][at][0], e["y"] + e["points"][at][1]
                if not (box["x"] - 6 <= x <= box["x"] + box["width"] + 6 and box["y"] - 6 <= y <= box["y"] + box["height"] + 6):
                    out.append(f"{e['id']} does not touch {box['id']}")
    return out


def where(scene):
    return {scene.name(b): (b["x"], b["y"]) for b in scene.boxes()}


@pytest.mark.parametrize("language", ["ko", "en"])
@pytest.mark.parametrize("kind", KINDS)
def test_template_drawings_are_sound_and_say_their_kind(language, kind):
    scene = template(kind, language)
    assert problems(scene) == [] and scene.notes() == {"kind": kind}
    assert scene.blanks() and len(scene.numbers()) == len(set(scene.numbers()))
    svg, missing = diagram_svg.draw(scene)
    assert missing == [] and ET.fromstring(svg).tag.endswith("svg")
    assert Scene.parse(scene.dump()).dump() == scene.dump()


@pytest.mark.parametrize("kind", KINDS)
def test_both_languages_draw_the_same_boxes_and_arrows(kind):
    ko, en = template(kind, "ko"), template(kind, "en")
    assert [(e["id"], e["type"]) for e in ko.elements] == [(e["id"], e["type"]) for e in en.elements]


def test_a_question_goes_in_between_and_everything_below_moves_down_together():
    scene = template("decision")
    before = where(scene)
    assert scene.add("D1", "한 문장으로는 다 못 쓰는 아주 긴 질문을 넣어도 상자가 알아서 커지고 아래가 밀려나나?", next_label="예") == "D3"
    assert problems(scene) == []
    joined = [(scene.name(a), scene.name(b), scene.words(arrow)) for arrow, a, b in scene.arrows()]
    assert ("D1", "D3", "아니요") in joined and ("D3", "D2", "예") in joined and not any(j[:2] == ("D1", "D2") for j in joined)
    after = where(scene)
    moved = {round(after[n][1] - before[n][1], 3) for n in ("D2", "R2", "R3", "L1", "L2")}
    assert len(moved) == 1 and moved.pop() > 0
    assert all(after[n] == before[n] for n in ("P1", "D1", "R1"))
    heading, rule = scene.by_id("limits"), scene.by_id("limits-rule")
    assert rule["y"] - heading["y"] == 38


def test_boxes_a_person_moved_stay_where_they_are():
    scene = template("decision")
    box = scene.get("R2")
    box["x"] += 77
    scene.label(box)["x"] += 77
    scene.set_text("D1", "짧은 질문?")
    scene.add("R3", "그다음 일", role="do")
    assert scene.get("R2")["x"] == 620 + 77 and scene.numbers().count("P2") == 1


def test_removing_a_question_joins_its_neighbours_and_closes_the_gap():
    scene = template("decision")
    before = where(scene)
    scene.add("D1", "잠깐 넣은 질문?", label="아니요", next_label="아니요")
    scene.remove(["D3"])
    assert problems(scene) == [] and where(scene)["D2"] == before["D2"]
    scene.remove(["D1", "R1"])
    assert problems(scene) == []
    assert ("P1", "D2") in [(scene.name(a), scene.name(b)) for _, a, b in scene.arrows()]
    assert "D1" not in scene.numbers() and where(scene)["D2"][1] < before["D2"][1]


def test_a_new_part_goes_above_the_limits():
    scene = template("decision")
    first = scene.add_section("2. 다음 단계", "다음 일이 생김")
    assert scene.add(first, "다음 질문?") == "D3"
    assert scene.add("D3", "옆 결과", role="warn", side="right", label="아니요") == "R4"
    assert problems(scene) == []
    assert scene.get("R3")["y"] < scene.get(first)["y"] < scene.by_id("limits")["y"]


def test_the_frame_of_our_system_grows_with_its_parts():
    scene = template("structure")
    frame = scene.by_id("system")
    for after, role, number in (("M1", "main", "M3"), ("DB1", "start", "DB2")):
        assert scene.add(after, "새 부품", role=role) == number
        box = scene.get(number)
        assert problems(scene) == [] and box["y"] + box["height"] < frame["y"] + frame["height"]


def test_what_cannot_be_done_is_said_and_changes_nothing():
    scene = template("decision")
    text = scene.dump()
    with pytest.raises(LookupError, match="D9"):
        scene.remove(["D1", "D9"])
    with pytest.raises(LookupError, match="blue"):
        scene.add("D1", "질문?", role="blue")
    with pytest.raises(ValueError, match="R1"):
        scene.add("D1", "옆 결과", role="stop", side="right")
    with pytest.raises(ValueError):
        scene.connect("D1", "D2")
    assert scene.dump() == text


def test_a_picture_shows_what_people_draw_by_hand_and_names_what_it_cannot():
    common = {"x": 0, "y": 0, "width": 40, "height": 20, "strokeColor": "#000000"}
    shapes = [{"id": t, "type": t, **common} for t in ("rectangle", "diamond", "ellipse")]
    lines = [
        {"id": t, "type": t, **common, "points": [[0, 0], [20, 5], [40, 20]], "roundness": {"type": 2}}
        for t in ("arrow", "line", "freedraw")
    ]
    words = {"id": "t", "type": "text", **common, "text": "<a> & b", "angle": 1}
    svg, missing = diagram_svg.draw(Scene({"elements": [*shapes, *lines, words, {"id": "v", "type": "embeddable", **common}]}))
    assert missing == ["embeddable"] and "&lt;a&gt; &amp; b" in svg and "rotate(" in svg
    assert len(list(ET.fromstring(svg))) == 1 + 7  # white, then one per element


# --------------------------------------------------------------------------- the command


@pytest.fixture
def work(repo):
    init_project(repo)
    repo("scaffold", "work", "환불")
    repo("scaffold", "doc", "W-001", "설계")
    return repo


def current(repo, name):
    return repo.root / "docs" / "3. 현재 상태" / "다이어그램" / name


def test_a_work_makes_a_diagram_and_hands_it_to_the_current_state(work):
    _, out = work("diagram", "new", "환불 판단", "--kind", "decision", "--work", "W-001")
    line = next(l for l in out.split("\n") if "![" in l).split(": ", 1)[1]
    design = work_dir(work, "W-001") / "설계.md"
    text = design.read_text(encoding="utf-8").replace("{{그림}}", line)
    design.write_text(text, encoding="utf-8")
    _, out = work("diagram", "render", "환불 판단", "--work", "W-001")
    assert "표에는 없음 — D2" in out and "빈칸" in out
    work("diagram", "set", "환불 판단", "title=환불해 줄까?", "D1:R1=그렇다", "--work", "W-001")
    _, out = work("diagram", "show", "환불 판단", "--work", "W-001")
    assert "title  환불해 줄까?" in out and "D1:R1  그렇다" in out

    work("diagram", "keep", "환불 판단", "--work", "W-001")
    doc = current(work, "환불 판단.md").read_text(encoding="utf-8")
    assert "## 판단표" in doc and "## 부품표" not in doc and "lantern:if" not in doc and "diagram: 판단 흐름" in doc
    assert "환불해 줄까?" in current(work, "그림/환불 판단.svg").read_text(encoding="utf-8")
    _, out = work("check", str(current(work, "환불 판단.md")), ok=False)
    assert "broken-link" not in out and "깨진 링크" not in out and "diagram:" not in out


def test_changing_existing_logic_never_overwrites_someone_elses_change(work):
    work("diagram", "new", "환불 판단", "--kind", "decision")
    _, out = work("diagram", "new", "환불 판단", "--work", "W-001")
    assert "복사" in out
    work("diagram", "set", "환불 판단", "D1=산 지 14일이 안 됐나?", "--work", "W-001")
    work("diagram", "keep", "환불 판단", "--work", "W-001")
    work("diagram", "set", "환불 판단", "D1=산 지 30일이 안 됐나?", "--work", "W-001")
    work("diagram", "keep", "환불 판단", "--work", "W-001")  # the same work again
    drawing = current(work, "그림/환불 판단.excalidraw")
    assert "30일" in drawing.read_text(encoding="utf-8") and '"base"' not in drawing.read_text(encoding="utf-8")

    work("diagram", "set", "환불 판단", "D2=다른 작업이 고침")
    code, out = work("diagram", "keep", "환불 판단", "--work", "W-001", ok=False)
    assert code == 1 and "바뀌었습니다" in out and "다른 작업이 고침" in drawing.read_text(encoding="utf-8")


def test_close_redraws_what_a_person_changed_and_commits_it_with_the_work(work):
    work("diagram", "new", "환불 판단", "--kind", "decision")
    drawing = current(work, "그림/환불 판단.excalidraw")
    assert "최신" in work("diagram", "render")[1]
    data = json.loads(drawing.read_text(encoding="utf-8"))
    title = next(e for e in data["elements"] if e["id"] == "title")
    title["text"] = title["originalText"] = "사람이 고친 질문?"
    drawing.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    doc = current(work, "환불 판단.md")
    link = "[W-001](../../2.%20작업/W-001%20환불/기획.md)"
    doc.write_text(doc.read_text(encoding="utf-8").replace("{{작업 링크}}", link), encoding="utf-8")
    _, out = work("close", "l-build", "--work", "W-001", "--commit")
    assert "환불 판단.svg" in out
    assert "사람이 고친 질문?" in drawing.with_suffix(".svg").read_text(encoding="utf-8")
    committed = work.git("-c", "core.quotepath=off", "show", "--name-only", "--format=", "HEAD").stdout
    assert "그림/환불 판단.excalidraw" in committed and "그림/환불 판단.svg" in committed


def test_a_drawing_lantern_cannot_draw_keeps_the_picture_a_person_exported(work):
    work("diagram", "new", "환불 판단", "--kind", "decision")
    drawing = current(work, "그림/환불 판단.excalidraw")
    data = json.loads(drawing.read_text(encoding="utf-8"))
    data["elements"].append({"id": "v", "type": "embeddable", "x": 0, "y": 0, "width": 10, "height": 10})
    drawing.write_text(json.dumps(data), encoding="utf-8")
    picture = drawing.with_suffix(".svg")
    picture.write_text("<svg>exported</svg>", encoding="utf-8")
    assert "embeddable" in work("diagram", "render", "환불 판단")[1]
    work("diagram", "render")
    assert picture.read_text(encoding="utf-8") == "<svg>exported</svg>"


def test_a_project_can_change_the_template_drawing_and_upgrade_keeps_it(work):
    mine = work.root / "docs" / "0. 템플릿" / "그림" / "개념.excalidraw"
    mine.write_text(mine.read_text(encoding="utf-8").replace("1. 문제", "1. 우리 방식"), encoding="utf-8")
    work("install", "--tools", "claude")
    work("upgrade")
    work("diagram", "new", "캐시", "--kind", "concept", "--domain")
    made = work.root / "docs" / "📚 도메인 지식" / "그림" / "캐시.excalidraw"
    assert "1. 우리 방식" in made.read_text(encoding="utf-8") and (made.parent.parent / "캐시.md").exists()


def test_asking_the_wrong_way_explains(work):
    for args in (
        ("new", "이름"),
        ("show", "없는 것"),
        ("keep", "이름"),
        ("add", "이름", "글"),
        ("new", "이름", "--kind", "decision", "--work", "W-099"),
    ):
        code, out = work("diagram", *args, ok=False)
        assert code == 1 and out.startswith("✖"), args


def test_a_project_from_before_diagrams_is_told_to_upgrade(work):
    enums = work.root / "docs" / "0. 템플릿" / "_meta" / "enums.yaml"
    before, after = enums.read_text(encoding="utf-8").split("\ndiagram_kind:\n")
    enums.write_text(before + "\n" + after[after.index("debt_kind:") :], encoding="utf-8")
    work("install", "--tools", "claude")
    code, out = work("diagram", "new", "환불 판단", "--kind", "decision", ok=False)
    assert code == 1 and "lantern upgrade" in out
    work("upgrade")
    work("diagram", "new", "환불 판단", "--kind", "decision")


def test_migrating_a_diagram_document_keeps_only_its_own_table(work):
    work("diagram", "new", "구조 그림", "--kind", "structure")
    doc = current(work, "구조 그림.md")
    work("template", "migrate", "3. 현재 상태/다이어그램/구조 그림.md", ok=False)
    text = doc.read_text(encoding="utf-8")
    assert text.count("## 부품표") == 1 and "## 판단표" not in text and "옮기지 못한" not in text


def test_obsidian_lists_the_drawings_unless_the_person_turned_that_off(work):
    app = work.root / "docs" / ".obsidian" / "app.json"
    assert json.loads(app.read_text(encoding="utf-8"))["showUnsupportedFiles"] is True
    app.write_text('{"showUnsupportedFiles": false}', encoding="utf-8")
    work("install", "--tools", "claude")
    assert json.loads(app.read_text(encoding="utf-8"))["showUnsupportedFiles"] is False


def test_an_emptied_drawing_is_reported_and_never_committed_over_the_good_one(work):
    work("diagram", "new", "환불 판단", "--kind", "decision", "--work", "W-001")
    drawing = work_dir(work, "W-001") / "다이어그램" / "환불 판단.excalidraw"
    good, picture = drawing.read_text(encoding="utf-8"), drawing.with_suffix(".svg").read_text(encoding="utf-8")
    drawing.write_text("", encoding="utf-8")
    assert "git에 온전한 그림이 없습니다" in work("check", ok=False)[1]  # never committed: nothing to bring back
    drawing.write_text(good, encoding="utf-8")
    work("close", "l-design", "--work", "W-001", "--commit")

    drawing.write_text("", encoding="utf-8")
    (work_dir(work, "W-001") / "메모.md").write_text("메모\n", encoding="utf-8")
    for args in (("check",), ("check", "--changed"), ("check", str(drawing.parent)), ("check", str(drawing))):
        code, out = work(*args, ok=False)
        assert code == 1 and "그림 파일이 비어 있습니다" in out and "git -C" in out, args
    _, out = work("close", "l-design", "--work", "W-001", "--commit")
    assert out.count("그림 파일이 비어 있습니다") == 1 and "커밋에서 뺐습니다" in out
    files = work.git("-c", "core.quotepath=off", "show", "--name-only", "--format=", "HEAD").stdout
    assert "메모.md" in files and ".excalidraw" not in files  # the rest of the work still goes in
    assert drawing.with_suffix(".svg").read_text(encoding="utf-8") == picture
    code, out = work("work", "archive", "W-001", ok=False)
    assert code == 1 and "보관하지 않았습니다" in out and drawing.exists()

    # the good copy is found even after a person committed the emptied one
    work.git("add", "-A")
    work.git("commit", "--no-verify", "-m", "x")
    out = work("check", ok=False)[1]
    command = shlex.split(next(l for l in out.split("\n") if "git -C" in l).split("돌아옵니다: ")[1])
    subprocess.run(command, check=True)
    assert drawing.read_text(encoding="utf-8") == good
    assert "그림 파일이 비어 있습니다" not in work("check", ok=False)[1]


def test_the_git_hook_names_an_emptied_drawing(work):
    work("diagram", "new", "환불 판단", "--kind", "decision")
    current(work, "그림/환불 판단.excalidraw").write_text("{", encoding="utf-8")
    work.git("add", "-A")
    out = work("hook", "git-pre-commit", ok=False)[1]
    assert "환불 판단.excalidraw: Excalidraw 그림 파일이 아닙니다" in out
