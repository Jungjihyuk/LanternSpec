"""Keep diagrams: a drawing (`.excalidraw`), the picture documents show (`.svg`) and the document with its exact conditions.

Responsibilities:
    - where drawings live: beside a work's documents while it is being made, in the current state once the code follows it
    - start one from a template drawing, or from the one in the current state
    - write the picture again when the drawing changed, and say what the drawing and its document disagree on
    - notice a drawing that was emptied or damaged, and find the last good copy in git

Not here:
    - adding, joining and removing boxes → work/diagram_scene.py
    - how the picture is drawn → work/diagram_svg.py
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path
from urllib.parse import quote, unquote

from ..core import state, templating
from ..core.enums import Enum
from ..core.messages import msg
from ..core.project import Project, git, git_out, nfc, read, safe_name, write
from . import diagram_svg
from .diagram_scene import NUMBER, Scene

SUFFIX = ".excalidraw"
MARK = "lantern diagram"  # the comment in a picture that says which drawing it was made from
ROW_NUMBER = re.compile(r"^\|\s*([A-Z]{1,3}\d+)\s*\|", re.M)


def folder(project: Project, work: str | None = None, domain: bool = False) -> Path:
    """Find the folder drawings are kept in.

    Args:
        project: The project.
        work: A work ("W-012"), for the drawings it is still making.
        domain: The background-knowledge folder instead of the current state.

    Returns:
        The folder (it may not exist yet).

    Raises:
        LookupError: The work does not exist.

    Example:
        >>> project.docs_rel(folder(project))  # doctest: +SKIP
        '3. 현재 상태/다이어그램/그림'
    """
    if work:
        found = project.find_work(work)
        if found is None:
            raise LookupError(msg("Work {work_id} not found", work_id=work.upper()))
        return found / project.names.folder("diagrams")
    base = project.folder("domain") if domain else project.folder("current") / project.names.folder("diagrams")
    return base / project.names.folder("drawings")


def find(project: Project, name: str, work: str | None = None) -> Path:
    """Find a drawing by its name.

    Args:
        project: The project.
        name: The drawing's name, e.g. "환불 판단".
        work: Look in this work instead of the current state and the background knowledge.

    Returns:
        The `.excalidraw` file.

    Raises:
        LookupError: There is no such drawing.

    Example:
        >>> find(project, "환불 판단").name  # doctest: +SKIP
        '환불 판단.excalidraw'
    """
    folders = [folder(project, work)] if work else [folder(project), folder(project, domain=True)]
    wanted = safe_name(name.removesuffix(SUFFIX))
    there = [p for f in folders if f.exists() for p in sorted(f.glob(f"*{SUFFIX}"))]
    for p in there:
        if nfc(p.stem) == wanted:
            return p
    items = ", ".join(nfc(p.stem) for p in there) or "—"
    raise LookupError(msg("No diagram '{name}' in {rel} (there: {items})", name=wanted, rel=project.rel(folders[0]), items=items))


def all_drawings(project: Project, include_archive: bool = False) -> list[Path]:
    """List every drawing lantern looks after: the current state's, the background knowledge's and the works'.

    Args:
        project: The project.
        include_archive: The finished works' too.

    Returns:
        The `.excalidraw` files; drawings people keep in other folders are not among them.

    Example:
        >>> [p.stem for p in all_drawings(project)]  # doctest: +SKIP
        ['환불 판단']
    """
    folders = [folder(project), folder(project, domain=True)]
    folders += [w / project.names.folder("diagrams") for w in project.work_dirs(include_archive=include_archive)]
    return [p for f in folders if f.exists() for p in sorted(f.glob(f"*{SUFFIX}"))]


def document(project: Project, drawing: Path) -> Path:
    """Find the document that explains a drawing: the one of the same name, or the design of the work it is in.

    Args:
        project: The project.
        drawing: The `.excalidraw` file.

    Returns:
        The document (it may not exist yet).

    Example:
        >>> document(project, find(project, "환불 판단")).name  # doctest: +SKIP
        '환불 판단.md'
    """
    if _in_work(project, drawing):
        return project.doc_path(drawing.parent.parent, "design")
    return drawing.parent.parent / f"{drawing.stem}.md"


def new(project: Project, name: str, kind: str | None = None, work: str | None = None, domain: bool = False) -> list[str]:
    """Start a diagram. In a work, one the current state already has is copied there to be changed.

    Args:
        project: The project.
        name: Its name — the question it answers, in a few words.
        kind: "decision", "structure" or "concept"; not needed when the current state has it already.
        work: The work that makes or changes it.
        domain: Keep it with the background knowledge instead of the current state.

    Returns:
        What was made, one line each, and the line to put in the design document.

    Raises:
        FileExistsError: It is there already.
        LookupError: The work does not exist.
        ValueError: The kind is missing or unknown.

    Example:
        >>> new(project, "환불 판단", "decision")[0]  # doctest: +SKIP
        '✔ docs/3. 현재 상태/다이어그램/그림/환불 판단.excalidraw'
    """
    name = safe_name(name)
    drawing = folder(project, work, domain) / f"{name}{SUFFIX}"
    if drawing.exists():
        raise FileExistsError(msg("Already exists: {rel}", rel=project.rel(drawing)))
    current = folder(project) / drawing.name
    if work and current.exists():
        scene = load(current)
        scene.notes()["base"] = state.sha256_file(current)
        return [*save(project, drawing, scene), msg("· Copied from {rel}", rel=project.rel(current)), *_embed_lines(project, drawing)]
    kinds = _kinds(project)
    if kind not in kinds.roles:
        raise ValueError(
            msg("Say which kind of diagram it is: --kind {kinds}", kinds=" | ".join(f"{r} ({v})" for r, v in kinds.roles.items()))
        )
    scene = Scene.parse(_template(project, kind))
    lines = save(project, drawing, scene)
    if work:
        return [*lines, *_embed_lines(project, drawing)]
    return [*lines, *_new_document(project, drawing, kind)]


def keep(project: Project, name: str, work: str) -> list[str]:
    """Put a work's drawing into the current state, now that the code follows it.

    Args:
        project: The project.
        name: The drawing's name.
        work: The work that made it.

    Returns:
        What was written, and what is left to write by hand.

    Raises:
        LookupError: The work has no such drawing.
        ValueError: The current state's drawing changed after the work copied it.

    Example:
        >>> keep(project, "환불 판단", "W-012")[0]  # doctest: +SKIP
        '✔ docs/3. 현재 상태/다이어그램/그림/환불 판단.excalidraw'
    """
    source = find(project, name, work)
    scene = load(source)
    notes = scene.notes()
    base = notes.pop("base", None)
    dest = folder(project) / source.name
    existed = dest.exists()
    if existed:
        load(dest)  # an emptied drawing is to be restored first, not taken for someone's change
    if existed and state.sha256_file(dest) not in (base, state.sha256_text(scene.dump())):
        raise ValueError(
            msg(
                "{rel} changed after {work_id} copied it — put both changes into one drawing first: rename the work's copy, "
                "start again from the current one (lantern diagram new), and redo the work's changes there",
                rel=project.rel(dest),
                work_id=work.upper(),
            )
        )
    kind = str(notes.get("kind") or "")
    doc = document(project, dest)
    if not doc.exists() and kind not in _kinds(project).roles:
        raise ValueError(msg("The drawing doesn't say which kind it is — make its document first: {rel}", rel=project.rel(doc)))
    lines = save(project, dest, scene)
    notes["base"] = state.sha256_file(dest)  # so the work can change it again and put it back
    save(project, source, scene)
    if not doc.exists():
        lines += _new_document(project, dest, kind)
    return [
        *lines,
        msg("→ Now bring {rel} in line with the design: the table, the examples, and one line of history", rel=project.rel(doc)),
    ]


def load(drawing: Path) -> Scene:
    """Read a drawing.

    Args:
        drawing: The `.excalidraw` file.

    Returns:
        The drawing, ready to change.

    Raises:
        ValueError: It is not an Excalidraw drawing.

    Example:
        >>> load(find(project, "환불 판단")).numbers()  # doctest: +SKIP
        ['D1', 'R1']
    """
    try:
        return Scene.parse(read(drawing))
    except ValueError as e:
        raise ValueError(f"{drawing.name}: {e}") from e


def save(project: Project, drawing: Path, scene: Scene) -> list[str]:
    """Write a drawing and its picture.

    Args:
        project: The project.
        drawing: The `.excalidraw` file.
        scene: What to write.

    Returns:
        One line per file written.

    Example:
        >>> save(project, path, scene)  # doctest: +SKIP
        ['✔ docs/…/환불 판단.excalidraw', '✔ docs/…/환불 판단.svg']
    """
    drawing.parent.mkdir(parents=True, exist_ok=True)
    write(drawing, scene.dump())
    return [f"✔ {project.rel(drawing)}", *render(project, drawing)]


def render(project: Project, drawing: Path) -> list[str]:
    """Write the picture of a drawing.

    Args:
        project: The project.
        drawing: The `.excalidraw` file.

    Returns:
        The file written, or why it was left as it is.

    Raises:
        ValueError: It is not an Excalidraw drawing.

    Example:
        >>> render(project, path)  # doctest: +SKIP
        ['✔ docs/…/환불 판단.svg']
    """
    svg, missing = diagram_svg.draw(load(drawing), f"{MARK} {_fingerprint(drawing)}")
    picture = drawing.with_suffix(".svg")
    if missing:
        return [
            msg(
                "⚠ {name}: lantern can't draw {kinds} — open it in Excalidraw and export it as {rel}",
                name=drawing.name,
                kinds=", ".join(missing),
                rel=project.rel(picture),
            )
        ]
    write(picture, svg)
    return [f"✔ {project.rel(picture)}"]


def problem(drawing: Path) -> str | None:
    """Tell what is wrong with a drawing's file, e.g. after an editor emptied it while saving.

    Args:
        drawing: The `.excalidraw` file.

    Returns:
        What is wrong; None when it can be opened. A drawing a person cleared on purpose can.

    Example:
        >>> problem(path)  # doctest: +SKIP
        '그림 파일이 비어 있습니다 — 그려 둔 내용이 사라졌습니다'
    """
    if not drawing.stat().st_size:
        return msg("The drawing's file is empty — what was drawn in it is gone")
    try:
        Scene.parse(read(drawing))
    except ValueError as e:
        return str(e)
    return None


def restore_hint(project: Project, drawing: Path) -> str:
    """Say how to get a broken drawing back: the command for its last good copy in git, if there is one.

    Args:
        project: The project.
        drawing: The `.excalidraw` file.

    Returns:
        What to do, in one line. Nothing is restored here: that is for a person to run.

    Example:
        >>> restore_hint(project, path)  # doctest: +SKIP
        '그림을 닫은 뒤 실행하면 되살아납니다: git restore --source=ad16c21 -- …'
    """
    cwd = project.docs_git_cwd()
    rel = drawing.relative_to(cwd).as_posix()
    for commit in git_out(["log", "--format=%h", "--", rel], cwd).split():
        copy = git(["show", f"{commit}:./{rel}"], cwd)
        if copy.returncode != 0:
            continue
        try:
            Scene.parse(copy.stdout)
        except ValueError:
            continue
        command = shlex.join(["git", "-C", str(cwd), "restore", f"--source={commit}", "--", rel])
        return msg("Close the drawing, then this brings back the last good copy: {command}", command=command)
    return msg("git has no good copy of it — look in a backup of the folder; the picture beside it (.svg) may still show what it was")


def stale(drawing: Path) -> bool:
    """Tell whether a picture is older than its drawing.

    Args:
        drawing: The `.excalidraw` file.

    Returns:
        True when there is no picture or the drawing changed since; False for a picture exported from Excalidraw by hand.

    Example:
        >>> stale(path)  # doctest: +SKIP
        False
    """
    picture = drawing.with_suffix(".svg")
    if not picture.exists():
        return True
    m = re.search(rf"<!-- {MARK} ([0-9a-f]+) -->", read(picture))
    return bool(m) and m.group(1) != _fingerprint(drawing)


def refresh(project: Project) -> list[str]:
    """Write the pictures that are older than their drawings, e.g. after a person changed one in Excalidraw.

    Args:
        project: The project.

    Returns:
        One line per picture written, and what those drawings and their documents disagree on; broken drawings are
        reported and keep their picture. [] when all are up to date.

    Example:
        >>> refresh(project)  # doctest: +SKIP
        []
    """
    lines: list[str] = []
    for drawing in all_drawings(project, include_archive=True):
        broken = problem(drawing)
        if broken:
            lines += [f"✖ {project.rel(drawing)}: {broken}", f"    → {restore_hint(project, drawing)}"]
        elif stale(drawing) and drawing.parent.parent.parent != project.folder("archive"):
            lines += [*render(project, drawing), *differences(project, drawing)]
    return lines


def differences(project: Project, drawing: Path) -> list[str]:
    """Compare a drawing with the table that explains it, by number, and list the blanks left in the drawing.

    Args:
        project: The project.
        drawing: The `.excalidraw` file.

    Returns:
        One warning per kind of difference; which side is right is for a person to say.

    Example:
        >>> differences(project, path)  # doctest: +SKIP
        ["⚠ 환불 판단: 그림에는 있고 표에는 없음 — D3"]
    """
    scene = load(drawing)
    name = nfc(drawing.stem)
    lines = []
    blanks = scene.blanks()
    if blanks:
        lines.append(msg("ℹ {name}: blanks left in the drawing — {items}", name=name, items=", ".join(blanks)))
    doc = document(project, drawing)
    if not doc.exists():
        return lines
    rows = set(ROW_NUMBER.findall(_about(read(doc), drawing) if _in_work(project, drawing) else read(doc)))
    boxes = set(scene.numbers())
    compared = _letters(rows) & _letters(boxes)  # a table lists only some kinds of box (the questions, not the results)
    for items, text in (
        (boxes - rows, msg("in the drawing but not in the table")),
        (rows - boxes, msg("in the table but not in the drawing")),
    ):
        shown = sorted((n for n in items if _letters({n}) <= compared), key=_order)
        if shown:
            lines.append(f"⚠ {name}: {text} — {', '.join(shown)}")
    return lines


def describe(scene: Scene) -> list[str]:
    """List what is in a drawing, for someone who can't see it.

    Args:
        scene: The drawing.

    Returns:
        The texts, the boxes and the arrows, top to bottom; the first word of each line is how to point at it.

    Example:
        >>> describe(Scene({"elements": [{"id": "title", "type": "text", "text": "환불할까?", "x": 0, "y": 0}]}))
        ['title  환불할까?']
    """
    shown = [*scene.boxes()]
    shown += [e for e in scene.elements if e.get("type") == "text" and not e.get("containerId")]
    lines = []
    for e in sorted(shown, key=lambda e: (e["y"], e["x"])):
        role = ((e.get("customData") or {}).get("lantern") or {}).get("role")
        words = NUMBER.sub("", scene.words(e)).strip().replace("\n", " / ")
        lines.append(f"{scene.name(e)}  {words}" + (f"  [{role}]" if role else ""))
    for arrow, a, b in scene.arrows():
        word = scene.words(arrow)
        lines.append(f"{scene.name(a)}:{scene.name(b)}" + (f"  {word}" if word else ""))
    return lines


def embed(drawing: Path, doc: Path) -> str:
    """Write the line that shows a drawing's picture in a document (a Markdown link, so GitHub shows it too).

    Args:
        drawing: The `.excalidraw` file.
        doc: The document, in a folder above the drawing.

    Returns:
        The line.

    Example:
        >>> embed(Path("/a/다이어그램/환불 판단.excalidraw"), Path("/a/설계.md"))
        '![환불 판단](다이어그램/환불%20판단.svg)'
    """
    return f"![{nfc(drawing.stem)}]({_url(drawing.with_suffix('.svg'), doc)})"


# --------------------------------------------------------------------------- inside


def _kinds(project: Project) -> Enum:
    """The kinds of diagram; a project from before diagrams gets the list with an upgrade."""
    if "diagram_kind" not in project.enums.enums:
        raise LookupError(msg("This project has no kinds of diagram yet — run lantern upgrade first"))
    return project.enums["diagram_kind"]


def _url(path: Path, doc: Path) -> str:
    """A path as a Markdown link takes it; only what would break the link is escaped, so people can still read it."""
    return re.sub(r"[ %()<>]", lambda m: quote(m.group(0)), nfc(path.relative_to(doc.parent).as_posix()))


def _fingerprint(drawing: Path) -> str:
    return state.sha256_file(drawing)[:12]


def _in_work(project: Project, drawing: Path) -> bool:
    return drawing.parent.name != project.names.folder("drawings")


def _embed_lines(project: Project, drawing: Path) -> list[str]:
    """What to put in the design of the work a drawing is in."""
    doc = document(project, drawing)
    return [msg("→ In {file}: {line}", file=doc.name, line=embed(drawing, doc))]


def _template(project: Project, kind: str) -> str:
    """The drawing a new diagram of this kind starts from: the project's copy, else the bundled one."""
    from ..core.enums import load as load_enums
    from .scaffold import base_drawings

    language = project.profile.language
    rel = f"{project.names.folder('drawings')}/{load_enums(language=language).value('diagram_kind', kind)}{SUFFIX}"
    copy = project.templates_dir / rel
    return read(copy) if copy.exists() else base_drawings(language)[rel]


def _new_document(project: Project, drawing: Path, kind: str) -> list[str]:
    """Make the document beside a drawing, with the one table its kind uses."""
    from .scaffold import base_values, condition_context, template_text

    doc = document(project, drawing)
    if doc.exists():
        return [msg("· {rel} is there already", rel=project.rel(doc))]
    name = nfc(drawing.stem)
    values = {
        **base_values(project),
        "id": f"CUR-{name.replace(' ', '-')}",
        "name": name,
        "kind": project.enums.value("diagram_kind", kind),
        "kind_icon": project.enums.icon("diagram_kind", kind),
        "picture": embed(drawing, doc),
        "drawing": f"[{nfc(drawing.name)}]({_url(drawing, doc)})",
    }
    text = templating.render(template_text(project, project.names.doc("diagram")), values, {**condition_context(project), "diagram": kind})
    write(doc, text)
    return [f"✔ {project.rel(doc)}"]


def _about(text: str, drawing: Path) -> str:
    """The part of a design that explains one drawing: from its picture to the next picture or `##` section."""
    lines = text.split("\n")
    name = nfc(drawing.stem)
    start = next((i for i, line in enumerate(lines) if f"/{name}.svg" in unquote(line)), None)
    if start is None:
        return ""
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ") or ".svg" in lines[i]), len(lines))
    return "\n".join(lines[start:end])


def _letters(numbers: set[str]) -> set[str]:
    return {n.rstrip("0123456789") for n in numbers}


def _order(number: str) -> tuple[str, int]:
    letters = number.rstrip("0123456789")
    return letters, int(number[len(letters) :])
