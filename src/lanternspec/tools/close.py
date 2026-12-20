"""`lantern close` — every skill's common close: changed diagrams → check → map → debt status → report → run record → (asked) commit.

Closing /l-build for a work whose tasks are all done also writes the AI retro rows of the outside systems it used.

Works for every tool, with or without agent hooks.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath

from ..core import frontmatter
from ..core.messages import msg
from ..core.project import Project, git, nfc, read, today

# what each skill's commit is called, by the document role it writes
COMMIT_DOC = {"l-plan": "plan", "l-design": "design", "l-task": "tasks", "l-adr": "adr"}


def close(
    project: Project,
    skill: str,
    work: str | None = None,
    start: str | None = None,
    model: str | None = None,
    check: bool = True,
    do_map: bool = True,
    commit: bool = False,
) -> list[str]:
    """Close a skill run: check changed documents, refresh the MOC, debt status and status report, show glossary candidates, log the run.

    The status report is refreshed so its kanban and timeline follow every skill; its three summary lines are kept
    (only /l-report writes new ones).

    Args:
        project: The project.
        skill: The skill that ran, e.g. "l-build".
        work: The work it ran for.
        start: When it started (ISO time).
        model: The model in use.
        check: Check the documents.
        do_map: Refresh the MOC.
        commit: Commit the work's documents (`commit_work_docs`), unless lantern.yaml docs.commit is manual.

    Returns:
        One line per step.

    Example:
        >>> close(project, "l-build", work="W-012")[-1]  # doctest: +SKIP
        '✔ 실행 기록 — l-build · W-012 (.lantern/runs.jsonl)'
    """
    from ..check import check_docs
    from ..report import doc_map
    from . import runlog

    lines: list[str] = []
    if project.docs.exists():
        from ..work import diagram

        lines += diagram.refresh(project)  # a person may have changed a drawing in Excalidraw
    counts = {"error": 0, "warn": 0, "info": 0}
    if check and project.docs.exists():
        changed = check_docs.changed_docs(project)
        rep = check_docs.run(project, changed if changed else None, templates=True)
        counts = rep.counts()
        shown = [f for f in rep.findings if f.level != "info" and f.code != "drawing-broken"]  # refresh said those above
        if shown:
            lines.append(check_docs.Report(shown, rep.files).format(show_info=False))
        else:
            lines.append(
                msg("✔ check — {files} documents are well-formed", files=rep.files)
                + (msg(" ({info} notes)", info=counts["info"]) if counts["info"] else "")
            )
    if do_map and project.docs.exists():
        doc_map.run(project)
        lines.append(msg("✔ map — MOC updated"))
    if project.folder("debt").exists():
        from ..learn.debt import write_status

        write_status(project)
    if do_map and project.docs.exists():
        from ..report import views

        views.run(project)
        lines.append(msg("✔ report — status report updated"))
    from ..refs.terms import candidates

    waiting = candidates(project)
    if waiting:
        items = ", ".join(f"{c['term']} ({c['asked']})" for c in waiting[:5])
        lines.append(
            msg(
                "📘 Glossary candidates — words asked about that the documents use: {items}. "
                'Show each with a draft meaning and ask; approved → lantern ref glossary "<term>" --meaning "…", '
                'not a project word → lantern ref candidate "<term>" --drop',
                items=items,
            )
        )
    from ..report.evaluate import config_snapshot

    if skill == "l-build" and work:
        lines += _integration_rows(project, work)
    runlog.skill_run(project, skill, start, model, {"work": work, "check": counts, "config": config_snapshot(project)})
    lines.append(msg("✔ Run recorded — {skill}{value} (.lantern/runs.jsonl)", skill=skill, value=" · " + work if work else ""))
    if commit:
        lines.append(commit_work_docs(project, skill, work))
    return lines


def _integration_rows(project: Project, work: str) -> list[str]:
    """Add the AI retro rows of the outside systems a finished work used; the retro is optional, so a failure only warns."""
    from ..report import retro

    try:
        added = retro.record_integrations(project, work)
    except Exception as e:  # noqa: BLE001  the retro is optional: whatever goes wrong in it, the close goes on
        return [msg("⚠ The AI retro could not be written: {problem}", problem=e)]
    if not added:
        return []
    return [
        msg(
            "✔ AI retro — outside systems of {work}: {items} (judge: lantern retro judge <run> <system> …)",
            work=work,
            items=", ".join(f"{r.key} ({r.run})" for r in added),
        )
    ]


def work_doc_paths(project: Project, work: str) -> list[Path]:
    """The documents a work owns: its folder, idea cards, the decision records its design lists, and the pages close refreshes.

    An archived work's folder counts too, so the close after `lantern work archive` still finds it.

    Args:
        project: The project.
        work: The work, e.g. "W-012".

    Returns:
        The paths (the ones that exist).

    Example:
        >>> [p.name for p in work_doc_paths(project, "W-012")]  # doctest: +SKIP
        ['W-012 로그인', 'IDEA-003 카톡 로그인.md', 'ADR-002 세션 방식.md', '개발문서 MOC.md']
    """
    folder = project.find_work(work)
    if folder is None:
        return []
    from ..work.ideas import linked_ideas

    paths = [folder, *linked_ideas(project, project.doc_path(folder, "plan"))]
    design = project.doc_path(folder, "design")
    if design.exists():
        adrs = frontmatter.parse(read(design)).meta.get("adr")
        for adr in adrs if isinstance(adrs, list) else [adrs] if adrs else []:
            found = project.find_by_id(str(adr))
            if found:
                paths.append(found)
    paths += _refreshed_pages(project)
    return [p for p in paths if p.exists()]


def _refreshed_pages(project: Project) -> list[Path]:
    """The pages close itself rewrites: the MOC, debt status, the status report and today's copy of it."""
    return [
        project.moc,
        project.folder("debt") / project.names.file("debt_status"),
        project.folder("reports") / project.names.file("report"),
        project.folder("past_reports") / f"{today()}.md",
    ]


def status_entries(porcelain_z: str) -> list[tuple[str, str]]:
    r"""Split `git status --porcelain -z` output into (two-letter code, path) pairs.

    Args:
        porcelain_z: The raw output, entries separated by NUL; a rename's old path follows it as its own field.

    Returns:
        One pair per changed path; a staged rename (`git mv`) gives its new path and its old one as deleted.

    Example:
        >>> status_entries(" M MOC.md\0 D 2. 작업/W-019 뉴스/기록.md\0R  새.md\0옛.md\0?? 보관/W-019 뉴스/기록.md\0")
        [(' M', 'MOC.md'), (' D', '2. 작업/W-019 뉴스/기록.md'), ('R ', '새.md'), ('D ', '옛.md'), ('??', '보관/W-019 뉴스/기록.md')]
    """
    fields = porcelain_z.split("\0")
    out: list[tuple[str, str]] = []
    i = 0
    while i < len(fields):
        entry = fields[i]
        i += 1
        if len(entry) < 4:
            continue
        code = entry[:2]
        out.append((code, nfc(entry[3:])))
        if "R" in code or "C" in code:  # the old path follows as its own field
            if "R" in code and i < len(fields):
                out.append(("D ", nfc(fields[i])))
            i += 1
    return out


def moved_away(entries: list[tuple[str, str]], names: set[str]) -> list[str]:
    """The deleted paths left behind where a work folder or idea card used to be before it moved.

    Args:
        entries: `git status` pairs (`status_entries`).
        names: Names of the folders and cards that may have moved, e.g. {"W-019 뉴스", "IDEA-027 소스.md"}.

    Returns:
        The deleted paths with one of those names in them.

    Example:
        >>> entries = [(" D", "2. 작업/W-019 뉴스/기록.md"), (" D", "2. 작업/W-020 알림/기록.md"), (" M", "2. 작업/W-019 뉴스/x.md")]
        >>> moved_away(entries, {"W-019 뉴스"})
        ['2. 작업/W-019 뉴스/기록.md']
    """
    return [rel for code, rel in entries if "D" in code and names & set(PurePosixPath(rel).parts)]


def _links_to(project: Project, path: Path, folder: Path) -> bool:
    """Whether a changed document outside other works' folders links into this work's folder."""
    if path.suffix != ".md" or not path.is_file():
        return False
    if any(w != folder and path.is_relative_to(w) for w in project.work_dirs(include_archive=True)):
        return False  # another work's documents are its own to commit
    text = nfc(read(path))
    name = nfc(folder.name)
    return name in text or name.replace(" ", "%20") in text


def _drawings_of(project: Project, docs: list[Path], cwd: Path) -> list[str]:
    """The drawings and pictures of the diagram documents that go into a commit (a picture can't link to a work itself)."""
    from ..work.diagram import SUFFIX, folder

    drawings = folder(project)
    files = [drawings / f"{doc.stem}{suffix}" for doc in docs if doc.parent == drawings.parent for suffix in (SUFFIX, ".svg")]
    return [f.relative_to(cwd).as_posix() for f in files if f.exists()]


def _broken_drawings(rels: list[str], cwd: Path) -> list[str]:
    """The emptied or damaged drawings among changed files."""
    from ..work.diagram import SUFFIX, problem

    return [rel for rel in dict.fromkeys(rels) if rel.endswith(SUFFIX) and (cwd / rel).is_file() and problem(cwd / rel)]


def commit_work_docs(project: Project, skill: str, work: str | None) -> str:
    """Commit only the documents a work owns, leaving everything else as it is.

    Other works' documents, editor settings and code stay out, so a session running in
    parallel with others never commits their files. In local mode the commit goes to the
    documents branch. With lantern.yaml `docs.commit: manual` nothing is committed.
    An emptied or damaged drawing is left out, so the good copy stays the latest one in git.

    What finishing a work changes goes along too: after `lantern work archive` the folder's
    new place and the files gone from the old one, idea cards moved to their status folder,
    and changed documents outside other works that link into the work (current-state
    documents, debt cards, rewritten links). That commit is called after the archive folder.

    Args:
        project: The project.
        skill: The skill closing, e.g. "l-design" (it names the commit).
        work: The work, e.g. "W-012"; nothing is committed without one.

    Returns:
        One line saying what happened, and another when drawings were left out.

    Example:
        >>> commit_work_docs(project, "l-design", "W-012")  # doctest: +SKIP
        '✔ 커밋 — docs: W-012 설계 [W-012]'
    """
    if not work:
        return msg("ℹ --commit needs --work, so nothing was committed")
    wid = work.upper()
    cwd = project.docs_git_cwd()
    folder = project.find_work(wid)
    paths = work_doc_paths(project, wid)
    r = git(["status", "--porcelain", "-z", "--untracked-files=all"], cwd)
    entries = status_entries(r.stdout) if r.returncode == 0 else []
    owned = [p.relative_to(cwd).as_posix() for p in paths]
    # the pages close refreshes on every run go along with the work's own changes, never in a commit of their own
    refreshed = {p.resolve() for p in _refreshed_pages(project)}
    extra: list[str] = []
    if folder is not None:
        movable = {nfc(folder.name)} | {nfc(p.name) for p in paths if p.is_file()}
        extra = moved_away(entries, movable)
        extra += [
            rel
            for code, rel in entries
            if "D" not in code and (cwd / rel).resolve() not in refreshed and _links_to(project, cwd / rel, folder)
        ]
        extra += _drawings_of(project, [cwd / rel for rel in extra], cwd)
    own = [p.relative_to(cwd).as_posix() for p in paths if p.resolve() not in refreshed] + extra
    changed = [rel for _, rel in entries if any(rel == o or rel.startswith(o + "/") for o in own)]
    held = _broken_drawings(changed, cwd)
    left = "\n" + msg("⚠ Left out of the commit, since the file is broken: {items}", items=", ".join(held)) if held else ""
    if len(held) == len(changed):
        return msg("ℹ Nothing to commit for {work}", work=wid) + left
    rels = [rel for rel in dict.fromkeys(owned + extra) if rel not in held]
    if project.profile.get("docs.commit") == "manual":
        return msg("ℹ docs.commit: manual — documents to commit: {items}", items=", ".join(rels)) + left
    without = [f":(exclude,literal){rel}" for rel in held]
    role = COMMIT_DOC.get(skill)
    archived = folder is not None and folder.parent == project.folder("archive")
    label = project.names.doc(role) if role else nfc(project.folder("archive").name) if archived else skill
    message = f"docs: {wid} {label} [{wid}]"
    staged_away = {rel for code, rel in entries if code[0] == "D"}  # moved with git mv: already out of the index, nothing to add
    r = git(["add", "--", *[rel for rel in rels if rel not in staged_away], *without], cwd)
    if r.returncode == 0:
        r = git(["commit", "-m", message, "--", *rels, *without], cwd)
    if r.returncode != 0:
        return msg("⚠ Couldn't commit: {strip}", strip=(r.stderr or r.stdout).strip()) + left
    return msg("✔ Committed — {message}", message=message) + left
