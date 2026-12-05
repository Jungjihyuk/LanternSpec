"""Idea cards: find overlapping ideas, move an idea through its status flow and into its status's folder.

Responsibilities:
    - find overlapping ideas
    - change an idea's status, log it, and keep the card in the folder of its status
    - mark ideas done once every work they became is done

Not here:
    - creating an idea card → work/scaffold.py
    - moving documents and rewriting their links → check/layout.py (move_docs)
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..core import frontmatter, sections
from ..core.messages import msg
from ..core.project import Project, nfc, read, today, wikilink, write


def _tokens(s: str) -> set:
    words = re.findall(r"[\w가-힣]+", nfc(s).lower())
    out = set(w for w in words if len(w) >= 2)
    # Korean compounds: also index 2-char shingles so "카톡로그인" meets "카카오 로그인"
    for w in words:
        if re.search(r"[가-힣]", w) and len(w) >= 3:
            out |= {w[i : i + 2] for i in range(len(w) - 1)}
    return out


def idea_find(project: Project, text: str, limit: int = 5) -> list[dict[str, Any]]:
    """Find idea cards that overlap with a text, best match first.

    Words of the title and the at-a-glance line weigh three times the words of the raw note.
    Korean words are also split into two-letter pieces so compounds meet their spaced forms.

    Args:
        project: The project.
        text: The new idea, in any words.
        limit: Most results to return.

    Returns:
        One mapping per hit with id, title, status, kind, dropped_reason, blocked_reason, revisit_when, path and score.

    Example:
        >>> [h["id"] for h in idea_find(project, "카톡 로그인")]  # doctest: +SKIP
        ['IDEA-003']
    """
    folder = project.folder("ideas")
    if not folder.exists():
        return []
    q = _tokens(text)
    hits = []
    for p in sorted(folder.rglob("*.md")):
        body = read(p)
        doc = frontmatter.parse(body)
        title = nfc(p.stem).split(" ", 1)[-1]
        glance = re.search(r"\[!abstract\][^\n]*\n>\s*(.+)", doc.body)
        hay = _tokens(title) | _tokens(glance.group(1) if glance else "")
        hay_raw = _tokens(sections.body(doc.body, project.names.titles("raw")))
        score = 3 * len(q & hay) + len(q & hay_raw)
        if score:
            hits.append(
                {
                    "id": str(doc.meta.get("id", "")),
                    "title": title,
                    "status": doc.meta.get("status"),
                    "kind": doc.meta.get("kind"),
                    "dropped_reason": doc.meta.get("dropped_reason") or "",
                    "blocked_reason": doc.meta.get("blocked_reason") or "",
                    "revisit_when": doc.meta.get("revisit_when") or "",
                    "path": project.rel(p),
                    "score": score,
                }
            )
    hits.sort(key=lambda h: (-h["score"], h["id"]))
    return hits[:limit]


def idea_path(project: Project, idea_id: str) -> Path | None:
    """Find an idea card by its ID.

    Args:
        project: The project.
        idea_id: The ID, e.g. "IDEA-003".

    Returns:
        The card; None when nothing in the ideas folder has that ID.

    Example:
        >>> idea_path(project, "IDEA-003").name  # doctest: +SKIP
        'IDEA-003 카톡 로그인.md'
    """
    path = project.find_by_id(idea_id)
    return path if path is not None and project.folder("ideas").resolve() in path.resolve().parents else None


# statuses of ideas nobody has taken up yet: their cards stay at the top of the ideas folder
INBOX_ROLES = ("new", "reviewing")


def idea_folder(project: Project, status: str) -> Path:
    """Tell which folder an idea card with this status belongs in.

    New and reviewing ideas (and a missing or unknown status) sit in the ideas folder itself;
    every other status has a subfolder named after it, so finished or set-aside cards leave the inbox.

    Args:
        project: The project.
        status: An idea_status value from enums.yaml.

    Returns:
        The folder.

    Example:
        >>> from lanternspec.core.profile import Profile
        >>> p = Project(root=Path("/p"), profile=Profile(data={}))
        >>> p.docs_rel(idea_folder(p, "보류")), p.docs_rel(idea_folder(p, "새 아이디어")), p.docs_rel(idea_folder(p, ""))
        ('1. 아이디어/보류', '1. 아이디어', '1. 아이디어')
    """
    folder = project.folder("ideas")
    statuses = project.enums["idea_status"]
    if status not in statuses.values or status in (statuses.roles.get(r) for r in INBOX_ROLES):
        return folder
    return folder / status


def move_idea(project: Project, path: Path) -> Path:
    """Move an idea card into the folder of its status, rewriting the links that pointed at it.

    A card already in place, or one whose place is taken by another file, stays where it is.

    Args:
        project: The project.
        path: The idea card.

    Returns:
        Where the card is now.

    Example:
        >>> move_idea(project, path).parent.name  # doctest: +SKIP
        '보류'
    """
    from ..check.layout import move_docs

    status = frontmatter.as_str(frontmatter.parse(read(path)).meta.get("status"))
    dest = idea_folder(project, status) / path.name
    if nfc(str(dest)) == nfc(str(path)) or dest.exists():
        return path
    move_docs(project, [(path, dest)])
    return dest


def place_all(project: Project) -> list[Path]:
    """Move every idea card into the folder of its status (after a status was renamed).

    Args:
        project: The project.

    Returns:
        The cards that moved, at their new places.

    Example:
        >>> place_all(project)  # doctest: +SKIP
        [PosixPath('…/1. 아이디어/작업 중/IDEA-003 카톡 로그인.md')]
    """
    folder = project.folder("ideas")
    if not folder.exists():
        return []
    moved = []
    for card in sorted(folder.rglob("*.md")):
        dest = move_idea(project, card)
        if dest != card:
            moved.append(dest)
    return moved


def linked_ideas(project: Project, plan: Path) -> list[Path]:
    """Find the idea cards linked with a work's plan in either direction (the plan names its idea, a worked idea names the plan).

    Args:
        project: The project.
        plan: The work's plan.

    Returns:
        The idea cards.

    Example:
        >>> [p.name for p in linked_ideas(project, plan)]  # doctest: +SKIP
        ['IDEA-003 카톡 로그인.md']
    """
    ideas = project.folder("ideas")
    if not plan.exists() or not ideas.exists():
        return []
    from_plan = _targets(project, plan)
    return [card for card in sorted(ideas.rglob("*.md")) if card.resolve() in from_plan or plan.resolve() in _targets(project, card)]


def _targets(project: Project, doc: Path) -> set[Path]:
    """The documents the `links` field of a document points at."""
    from ..core.links import Resolver, iter_links

    resolver = Resolver(project.docs)
    links = frontmatter.as_list(frontmatter.parse(read(doc)).meta.get("links"))
    found = (resolver.resolve(link, doc) for link in iter_links("\n".join(map(str, links))))
    return {p.resolve() for p in found if p}


def _works_done(project: Project, card: Path) -> bool:
    """Every work the idea links to is done (and it links to at least one)."""
    plans = [p for p in _targets(project, card) if frontmatter.parse(read(p)).meta.get("type") == "plan"]
    done = project.enums.value("work_status", "done")
    return bool(plans) and all(frontmatter.parse(read(p)).meta.get("status") == done for p in plans)


def finish_done(project: Project, cards: list[Path], note: str | None = None) -> list[str]:
    """Mark done the in-work ideas among the cards whose works are all done; the cards move to the done folder.

    An idea split over several works stays in work until the last of them is done.

    Args:
        project: The project.
        cards: Idea cards to look at.
        note: A note for the status log, e.g. the work just archived.

    Returns:
        One line per idea marked done.

    Example:
        >>> finish_done(project, linked_ideas(project, plan), note="W-012")  # doctest: +SKIP
        ['🎉 IDEA-003 → 완료 (every work it became is done)']
    """
    statuses = project.enums["idea_status"]
    worked, done = statuses.roles.get("worked"), statuses.roles.get("done")
    if not (worked and done):  # a project not upgraded yet has no done status
        return []
    out = []
    for card in cards:
        meta = frontmatter.parse(read(card)).meta
        if meta.get("status") != worked or not _works_done(project, card):
            continue
        idea_id = str(meta.get("id") or nfc(card.stem).split(" ")[0])
        idea_status(project, idea_id, done, note=note)
        out.append(msg("{icon} {id} → {status} (every work it became is done)", icon=statuses.icon(done), id=idea_id, status=done))
    return out


def finish_all(project: Project) -> list[str]:
    """Mark done every in-work idea whose works are all done (catching up a project from before the done status).

    Args:
        project: The project.

    Returns:
        One line per idea marked done.

    Example:
        >>> finish_all(project)  # doctest: +SKIP
        ['🎉 IDEA-001 → 완료 (every work it became is done)']
    """
    folder = project.folder("ideas")
    return finish_done(project, sorted(folder.rglob("*.md"))) if folder.exists() else []


def _log(project: Project, text: str, line: str) -> str:
    """Add a line to the status log; a missing section only loses the line, and check asks about it."""
    if project.names.is_unused("status_log"):
        return text
    return sections.append(text, project.names.titles("status_log"), line) or text


def link_card(project: Project, path: Path, link: str, line: str) -> None:
    """Link a card made because of an idea from that idea, and log it.

    Args:
        project: The project.
        path: The idea card.
        link: The wikilink of the new card.
        line: The line for the status log.

    Example:
        >>> link_card(project, path, "[[D-009]]", "- 2026-11-03 → [[D-009]]")  # doctest: +SKIP
    """
    text = read(path)
    links = frontmatter.as_list(frontmatter.parse(text).meta.get("links"))
    write(path, _log(project, frontmatter.set_fields(text, {"links": [*links, link]}), line))


def idea_status(
    project: Project,
    idea_id: str,
    status: str,
    work: str | None = None,
    reason: str | None = None,
    note: str | None = None,
    revisit: str | None = None,
) -> Path:
    """Move an idea to another status and log the change under `## 상태 기록`.

    Dropping needs a reason; marking it worked needs the work ID, and links the work's plan. Blocking
    needs why and what would reopen it; leaving the blocked status clears both, and the log keeps them.

    Args:
        project: The project.
        idea_id: The idea, e.g. "IDEA-003".
        status: An idea_status value from enums.yaml.
        work: The work it became (required for the "worked" role).
        reason: Why it was dropped or blocked (required for the "dropped" and "blocked" roles).
        note: An extra note for the log line.
        revisit: What would reopen it, in checkable terms (required for the "blocked" role).

    Returns:
        The idea card, in the folder of its new status.

    Raises:
        ValueError: The idea or work does not exist, the status is unknown, or a required value is missing.

    Example:
        >>> project.docs_rel(idea_status(project, "IDEA-003", "작업 중", work="W-012"))  # doctest: +SKIP
        '1. 아이디어/작업 중/IDEA-003 카톡 로그인.md'
    """
    path = idea_path(project, idea_id)
    if path is None:
        raise ValueError(msg("Idea {idea_id} not found", idea_id=idea_id))
    enums = project.enums
    allowed = enums.values("idea_status")
    if status not in allowed:
        raise ValueError(msg("'{status}' is not an idea status (available: {items})", status=status, items=", ".join(allowed)))
    roles = project.enums["idea_status"]
    if status == roles.value("dropped") and not (reason or "").strip():
        raise ValueError(msg("Dropping needs a one-line reason (--reason)"))
    blocked = status == roles.roles.get("blocked")  # a project not upgraded yet has no such value
    if blocked and not ((reason or "").strip() and (revisit or "").strip()):
        raise ValueError(msg("Blocking needs why (--reason) and what would reopen it (--revisit)"))
    text = read(path)
    meta = frontmatter.parse(text).meta
    updates: dict[str, Any] = {"status": status}
    detail = ""
    if status == roles.value("worked"):
        if not work:
            raise ValueError(msg("In-work needs a work ID (--work W-012)"))
        folder = project.find_work(work)
        if folder is None:
            raise ValueError(msg("Work {work} not found", work=work))
        link = wikilink(project, project.doc_path(folder, "plan"), work.upper())
        links = frontmatter.as_list(meta.get("links"))
        if link not in links:
            updates["links"] = links + [link]
        detail = f" → {link}"
    if status == roles.value("dropped"):
        updates["dropped_reason"] = reason
        detail = f" — {reason}"
    if blocked:
        updates |= {"blocked_reason": reason, "revisit_when": revisit}
        detail = " — " + msg("{reason} (look again when: {revisit})", reason=reason, revisit=revisit)
    elif meta.get("blocked_reason") or meta.get("revisit_when"):
        updates |= {"blocked_reason": "", "revisit_when": ""}
    if note:
        detail += f" ({note})"
    icon = enums["idea_status"].icon(status)
    write(path, _log(project, frontmatter.set_fields(text, updates), f"- {today()} {icon} {status}{detail}"))
    return move_idea(project, path)
