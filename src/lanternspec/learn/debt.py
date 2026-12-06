"""📒 Debt ledger — one card per debt. Counting and status changes are scripted.

Responsibilities:
    - find debt cards by ID, title or alias
    - create cards, count asks (once per conversation), resolve, promote to competency debt, log practice
    - the known-tech list that keeps familiar terms out of the candidates
    - the generated debt status page (`부채 현황.md`)

Not here:
    - reading the person's knowledge store → learn/knowledge/
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from ..core import frontmatter, sections, templating
from ..core.messages import msg
from ..core.new_id import next_id
from ..core.project import Project, nfc, now_minute, read, safe_name, today, wikilink, write

STATUS_DOC_ID = "DEBT-status"  # frontmatter id of the generated debt status document (the layout check finds it by this)


def norm(term: str) -> str:
    """Normalize a term for matching: lower case, NFC, no spaces or separators.

    Args:
        term: A term as written, e.g. "Server-Side Rendering".

    Returns:
        The normalized form.

    Example:
        >>> norm("Server-Side Rendering") == norm("serverside rendering")
        True
    """
    return re.sub(r"[\s\-_.·/]+", "", nfc(term).lower())


@dataclass
class Card:
    """One debt card.

    Attributes:
        path: The card file.
        meta: Its frontmatter.

    Example:
        >>> card = Card(Path("D-007 JWT.md"), {"id": "D-007", "aliases": ["JSON Web Token"]})
        >>> card.id, card.title, card.names
        ('D-007', 'JWT', ['JWT', 'JSON Web Token'])
    """

    path: Path
    meta: dict

    @property
    def id(self) -> str:
        """The card's ID, e.g. "D-007"."""
        return str(self.meta.get("id", ""))

    @property
    def title(self) -> str:
        """The card's title: the file name without the ID."""
        stem = nfc(self.path.stem)
        return stem.split(" ", 1)[1] if " " in stem else stem

    @property
    def names(self) -> list[str]:
        """The title followed by the aliases."""
        return [self.title] + [str(a) for a in frontmatter.as_list(self.meta.get("aliases"))]

    def matches(self, term: str) -> bool:
        """Tell whether a term names this card (title or alias, ignoring case, spaces and separators).

        Args:
            term: The term.

        Returns:
            True when the term matches one of the names.

        Example:
            >>> Card(Path("D-007 JWT.md"), {"aliases": ["JSON Web Token"]}).matches("json web-token")
            True
        """
        t = norm(term)
        return any(norm(n) == t for n in self.names if n)


def cards(project: Project) -> list[Card]:
    """Read every debt card.

    Args:
        project: The project.

    Returns:
        The cards, sorted by file name; empty when there is no card folder.

    Example:
        >>> [c.id for c in cards(project)]  # doctest: +SKIP
        ['D-001', 'D-002']
    """
    folder = project.folder("debt_cards")
    if not folder.exists():
        return []
    return [Card(p, frontmatter.parse(read(p)).meta) for p in sorted(folder.glob("*.md"))]


def default_area(project: Project) -> str:
    """Return the topic used when none is given: the value with the "other" role, else the last topic.

    Args:
        project: The project.

    Returns:
        A value of enums.yaml `area`.

    Example:
        >>> default_area(project)  # doctest: +SKIP
        '기타'
    """
    e = project.enums["area"]
    return e.roles.get("other") or list(e.values)[-1]


def kind_of(project: Project, card: Card) -> str:
    """Return a card's debt kind.

    Args:
        project: The project.
        card: The card.

    Returns:
        Its `kind`; the "understanding" kind when the card has none.

    Example:
        >>> kind_of(project, cards(project)[0])  # doctest: +SKIP
        '이해'
    """
    return str(card.meta.get("kind") or project.enums.value("debt_kind", "understanding"))


def status_label(project: Project, status: str) -> str:
    """Return the icon and name of a debt status, from enums.yaml.

    Args:
        project: The project.
        status: A debt_status value.

    Returns:
        "icon name".

    Example:
        >>> status_label(project, "되물음")  # doctest: +SKIP
        '🤔 되물음'
    """
    return project.enums["debt_status"].labelled(status)


def find(project: Project, term: str, kind: str | None = None) -> Card | None:
    """Find a card by ID, title or alias.

    Args:
        project: The project.
        term: An ID such as "D-007", a title or an alias.
        kind: A debt_kind role (understanding · competency · tech) to limit the search; any kind when None.

    Returns:
        The first matching card; None when nothing matches.

    Example:
        >>> find(project, "json web token").id  # doctest: +SKIP
        'D-007'
    """
    want = project.enums.value("debt_kind", kind) if kind else None
    for c in cards(project):
        if want and kind_of(project, c) != want:
            continue
        if c.id.upper() == term.upper() or c.matches(term):
            return c
    return None


# --------------------------------------------------------------------------- known tech


def known_file(project: Project) -> Path:
    """Return the known-tech list file (`📒 부채/아는 기술.md`).

    Args:
        project: The project.

    Returns:
        Its path (it may not exist).

    Example:
        >>> known_file(project).name  # doctest: +SKIP
        '아는 기술.md'
    """
    return project.folder("debt") / project.names.file("known_tech")


def known_list(project: Project) -> list[list[str]]:
    """Read the known-tech list.

    Args:
        project: The project.

    Returns:
        One list of names per entry: the name, then its aliases. Empty when there is no list.

    Example:
        >>> known_list(project)  # doctest: +SKIP
        [['React', 'ReactJS']]
    """
    p = known_file(project)
    if not p.exists():
        return []
    out = []
    for line in read(p).split("\n"):
        m = re.match(r"^- (.+?)(?: \((.+?)\))?(?: — .*)?$", line.strip())
        if m and not line.strip().startswith("- {{"):
            names = [m.group(1).strip()] + [a.strip() for a in (m.group(2) or "").split(",") if a.strip()]
            out.append(names)
    return out


def is_known(project: Project, term: str) -> bool:
    """Tell whether a term is on the known-tech list.

    Args:
        project: The project.
        term: The term.

    Returns:
        True when it matches a name or alias on the list.

    Example:
        >>> is_known(project, "reactjs")  # doctest: +SKIP
        True
    """
    t = norm(term)
    return any(norm(n) == t for names in known_list(project) for n in names)


def known_add(project: Project, name: str, aliases: list[str] | None = None) -> Path:
    """Add a term to the known-tech list (creating the list when missing); known terms are skipped.

    Args:
        project: The project.
        name: The term.
        aliases: Other names for it.

    Returns:
        The known-tech list file.

    Example:
        >>> known_add(project, "React", ["ReactJS"]).name  # doctest: +SKIP
        '아는 기술.md'
    """
    n = project.names
    p = known_file(project)
    if not p.exists():
        from ..work.scaffold import create_from_template

        create_from_template(project, n.doc("known_tech"), p)
    if is_known(project, name) or n.is_unused("known_list"):
        return p
    alias = f" ({', '.join(aliases)})" if aliases else ""
    text = sections.append(read(p), n.titles("known_list"), f"- {name}{alias} — {today()}")
    if text is None:
        raise sections.SectionMissing(n, "known_list", p)
    write(p, frontmatter.set_fields(text, {}))
    return p


# --------------------------------------------------------------------------- cards


def refuse_ai(by: str) -> None:
    """Refuse an AI as the one who asked: the ledger keeps what people don't know, and what the AI got stuck on goes to the AI retro.

    Args:
        by: Who asked ("지혁" · "claude-opus-5-5"), several separated by commas; "" when not known.

    Raises:
        ValueError: One of the names is an AI's.

    Example:
        >>> refuse_ai("지혁")
        >>> refuse_ai("claude-opus-5-5")  # doctest: +ELLIPSIS
        Traceback (most recent call last):
        ...
        ValueError: ...
    """
    from ..tools import who_did

    for name in (n.strip() for n in by.split(",")):
        if name and who_did([name]) == "ai":
            raise ValueError(
                msg(
                    "Debt is what a person doesn't know, and {by} is an AI — "
                    'write what it got stuck on in the AI retro: lantern retro note W-012-T03 --stuck "…" --solved "…"',
                    by=name,
                )
            )


def new_card(
    project: Project,
    name: str,
    area: str | None = None,
    aliases: list[str] | None = None,
    work: str | None = None,
    note: str | None = None,
    session: str = "",
    context: str = "",
    kind: str | None = None,
    by: str = "",
) -> Path:
    """Create a debt card under the next debt ID.

    Understanding debt by default — or technical debt recorded by hand (`--kind 기술`).
    Competency debt comes from promote.

    Args:
        project: The project.
        name: The term.
        area: Topic, one of enums.yaml `area`; the "other" topic when None.
        aliases: Other names for the term.
        work: The work it came up in.
        note: A link or name of the person's own note about it.
        session: The conversation it came up in (so asks are counted once per conversation).
        context: One line on where it came up.
        kind: The understanding or tech kind; understanding when None.
        by: Who asked — a person; "" when not known (e.g. a card made for a work built without being understood).

    Returns:
        The new card.

    Raises:
        ValueError: The topic or kind is not allowed, or `by` is an AI.
        FileExistsError: A card of that kind already has the name.

    Example:
        >>> new_card(project, "JWT", area="보안", work="W-012").name  # doctest: +SKIP
        'D-008 JWT.md'
    """
    refuse_ai(by)
    area = area or default_area(project)
    enums = project.enums
    allowed = [enums.value("debt_kind", "understanding"), enums.value("debt_kind", "tech")]
    kind = kind or allowed[0]
    if area not in enums.values("area"):
        raise ValueError(
            msg("Topic '{area}' is not an enums.yaml area value (available: {items})", area=area, items=", ".join(enums.values("area")))
        )
    if kind not in allowed:
        raise ValueError(msg("A new card's kind is {items} (for competency debt, lantern debt promote D-NNN)", items=" · ".join(allowed)))
    existing = find(project, name, kind=enums["debt_kind"].role_of(kind))
    if existing:
        raise FileExistsError(msg("A card already exists: {id} {title} (lantern debt ask {id})", id=existing.id, title=existing.title))
    debt_id = next_id(project, "debt")
    dest = project.folder("debt_cards") / f"{debt_id} {safe_name(name)}.md"
    owner = (project.profile.get("project.members") or [""])[0] if project.profile.team else ""
    work_link = _work_link(project, work) if work else ""
    status = enums.value("debt_status", "new")
    from ..work.scaffold import create_from_template

    create_from_template(
        project,
        project.names.doc("debt_card"),
        dest,
        {
            "id": debt_id,
            "name": safe_name(name),
            "status": templating.yaml_str(status),
            "kind": kind,
            "area": templating.yaml_str(area),
            "aliases": templating.yaml_list(aliases or []),
            "owner": templating.yaml_str(owner),
            "asked_by": templating.yaml_str(by),
            "note": templating.yaml_str(note or ""),
            "work": templating.yaml_list([work_link] if work_link else []),
            "session": templating.yaml_str(session),
            "links": templating.yaml_list([work_link] if work_link else []),
            "work_text": " · ".join(x for x in [work_link or msg("asked directly"), context] if x),
        },
    )
    if by:  # a project's own copy of the template may be older than the field
        write(dest, frontmatter.set_fields(read(dest), {"asked_by": by}))
    return dest


def understanding_debt(project: Project, work_id: str) -> Path | None:
    """Make the understanding-debt card of a work the person handed over and an automatic loop built.

    Only a work marked as not understood that the run log shows a build loop tried, in a project that keeps a
    debt ledger, gets one; a work never gets a second card.

    Args:
        project: The project.
        work_id: The work, e.g. "W-012".

    Returns:
        The new card; None when the work needs none (or already has it).

    Example:
        >>> understanding_debt(project, "W-012")  # doctest: +SKIP
        PosixPath('…/📒 부채/카드/D-007 W-012 카카오 로그인.md')
    """
    from ..work import loop, stages

    folder = project.find_work(work_id)
    if folder is None or not project.folder("debt").exists() or stages.understood(project, work_id) is not False:
        return None
    if not loop.built_by_loop(project, work_id):
        return None
    try:
        return new_card(project, folder.name, work=work_id, context=msg("Built automatically without being understood"))
    except FileExistsError:
        return None


def _work_link(project: Project, work_id: str) -> str:
    folder = project.find_work(work_id)
    if folder is None:
        return work_id.upper()
    return wikilink(project, project.doc_path(folder, "plan"), work_id.upper())


def _append_origin(project: Project, text: str, line: str) -> str:
    """Add a line to the card's "어디서 나왔나"; unchanged when the section is missing or turned off."""
    n = project.names
    if n.is_unused("origin"):
        return text
    return sections.append(text, n.titles("origin"), line) or text


@dataclass
class AskResult:
    """What `lantern debt ask` did.

    Attributes:
        card: The card file.
        counted: Whether this ask was counted (once per conversation).
        status: The card's status now.
        ask_count: How many times it has been asked.
        reopened: Whether a resolved card was opened again.

    Example:
        >>> AskResult(Path("D-007 JWT.md"), True, "되물음", 2, False).ask_count
        2
    """

    card: Path
    counted: bool
    status: str
    ask_count: int
    reopened: bool


def ask(project: Project, term: str, work: str | None = None, session: str = "", context: str = "", by: str = "") -> AskResult:
    """Count one more ask of an understanding-debt card: once per conversation; resolved cards reopen.

    Args:
        project: The project.
        term: The card's ID, title or alias.
        work: The work it came up in; linked from the card.
        session: The conversation; a second ask in the same conversation is not counted.
        context: One line on where it came up.
        by: Who asked — a person; "" when not known.

    Returns:
        What happened.

    Raises:
        ValueError: `by` is an AI.
        LookupError: There is no understanding-debt card for the term.

    Example:
        >>> ask(project, "JWT", work="W-012", session="s1").ask_count  # doctest: +SKIP
        2
    """
    refuse_ai(by)
    card = find(project, term, kind="understanding")
    if card is None:
        raise LookupError(msg("No card for '{term}' — create one with lantern debt new", term=term))
    st = project.enums["debt_status"]
    meta = card.meta
    count = int(meta.get("ask_count") or 0)
    status = str(meta.get("status") or st.value("new"))
    if session and str(meta.get("last_session") or "") == session:
        return AskResult(card.path, False, status, count, False)
    reopened = status == st.value("resolved")
    new_status = st.value("asked_again")
    updates: dict = {"ask_count": count + 1, "status": new_status, "last_asked": today()}
    if session:
        updates["last_session"] = session
    if by:
        updates["asked_by"] = by
    if reopened:
        updates["resolved"] = ""
    links = frontmatter.as_list(meta.get("work"))
    if work:
        wl = _work_link(project, work)
        if wl not in links:
            updates["work"] = links + [wl]
            all_links = frontmatter.as_list(meta.get("links"))
            if wl not in all_links:
                updates["links"] = all_links + [wl]
    text = frontmatter.set_fields(read(card.path), updates)
    again = msg("↩️ asked again after {value} · ", value=st.value("resolved")) if reopened else ""
    origin = f"- {today()} {again}{_work_link(project, work) if work else msg('asked directly')}"
    if context:
        origin += f" · {context}"
    write(card.path, _append_origin(project, text, origin))
    return AskResult(card.path, True, new_status, count + 1, reopened)


def resolve(project: Project, term: str, note: str | None = None) -> Path:
    """Mark a card resolved (with today's date).

    Args:
        project: The project.
        term: The card's ID, title or alias.
        note: A note to record with it.

    Returns:
        The card file.

    Raises:
        LookupError: There is no card for the term.

    Example:
        >>> resolve(project, "D-007").name  # doctest: +SKIP
        'D-007 JWT.md'
    """
    card = find(project, term)
    if card is None:
        raise LookupError(msg("No card for '{term}'", term=term))
    updates: dict = {"status": project.enums.value("debt_status", "resolved"), "resolved": today()}
    if note:
        updates["note"] = note
    write(card.path, frontmatter.set_fields(read(card.path), updates))
    return card.path


# --------------------------------------------------------------------------- competency debt (understanding → competency)


def _competency_card(project: Project, source: str, title: str, link: str, area: str, aliases: list[str], owner: str) -> tuple[Path, str]:
    """Create a competency-debt card from what it came from; returns the card and its ID."""
    debt_id = next_id(project, "debt")
    dest = project.folder("debt_cards") / f"{debt_id} {title}.md"
    from ..work.scaffold import create_from_template

    create_from_template(
        project,
        project.names.doc("competency_card"),
        dest,
        {
            "status": templating.yaml_str(project.enums.value("debt_status", "new")),
            "kind": project.enums.value("debt_kind", "competency"),
            "id": debt_id,
            "name": title,
            "area": templating.yaml_str(area),
            "aliases": templating.yaml_list(aliases),
            "owner": templating.yaml_str(owner),
            "source": source,
            "source_link": link,
            "links": templating.yaml_list([link]),
        },
    )
    return dest, debt_id


def _promote_idea(project: Project, path: Path, name: str | None) -> Path:
    """Create the competency card a blocked idea waits for, linked both ways."""
    from ..work import ideas

    meta = frontmatter.parse(read(path)).meta
    idea_id = str(meta.get("id") or path.stem.split(" ")[0])
    blocked = project.enums["idea_status"].roles.get("blocked")
    if not blocked or meta.get("status") != blocked:
        raise ValueError(msg('{id} is not blocked — lantern idea status {id} "<blocked>" --reason … --revisit … first', id=idea_id))
    for c in cards(project):
        if kind_of(project, c) == project.enums.value("debt_kind", "competency") and str(c.meta.get("from") or "") == idea_id:
            raise FileExistsError(msg("A competency card already exists: {id} {title}", id=c.id, title=c.title))
    title = safe_name(name or msg("Build {title} yourself", title=nfc(path.stem).split(" ", 1)[-1]))
    dest, debt_id = _competency_card(project, idea_id, title, wikilink(project, path, idea_id), default_area(project), [], "")
    link = wikilink(project, dest, debt_id)
    competency = project.enums.label("debt_kind", "competency")
    ideas.link_card(
        project, path, link, msg("- {today} waits for {competency} debt → {wikilink}", today=today(), competency=competency, wikilink=link)
    )
    return dest


def promote(project: Project, term: str, name: str | None = None) -> Path:
    """Create a competency-debt card ("build it myself") from a resolved understanding card or a blocked idea.

    Args:
        project: The project.
        term: The understanding card's ID, title or alias, or a blocked idea's ID.
        name: The new card's title; "<title> 직접 만들기" when None.

    Returns:
        The new competency card.

    Raises:
        LookupError: There is no understanding card for the term.
        ValueError: The understanding card is not resolved yet, or the idea is not blocked.
        FileExistsError: It already has a competency card.

    Example:
        >>> promote(project, "D-007").name  # doctest: +SKIP
        'D-009 JWT 직접 만들기.md'
    """
    from ..work.ideas import idea_path

    blocked_idea = idea_path(project, term)
    if blocked_idea is not None:
        return _promote_idea(project, blocked_idea, name)
    src = find(project, term, kind="understanding")
    if src is None:
        raise LookupError(msg("No understanding-debt card for '{term}'", term=term))
    if src.meta.get("status") != project.enums.value("debt_status", "resolved"):
        raise ValueError(msg("{id} is not resolved yet — understanding first, competency after (lantern debt resolve {id})", id=src.id))
    for c in cards(project):
        if kind_of(project, c) == project.enums.value("debt_kind", "competency") and str(c.meta.get("from") or "") == src.id:
            raise FileExistsError(msg("A competency card already exists: {id} {title}", id=c.id, title=c.title))
    title = safe_name(name or msg("Build {title} yourself", title=src.title))
    dest, debt_id = _competency_card(
        project,
        src.id,
        title,
        wikilink(project, src.path, src.id),
        str(src.meta.get("area") or default_area(project)),
        [str(a) for a in frontmatter.as_list(src.meta.get("aliases"))],
        str(src.meta.get("owner") or ""),
    )
    competency = project.enums.label("debt_kind", "competency")
    write(
        src.path,
        _append_origin(
            project,
            read(src.path),
            msg(
                "- {today} moved to {competency} debt → {wikilink}",
                today=today(),
                competency=competency,
                wikilink=wikilink(project, dest, debt_id),
            ),
        ),
    )
    return dest


def practice(project: Project, term: str, result: str) -> Path:
    """Log something built for a competency-debt card and mark it practicing.

    Args:
        project: The project.
        term: The competency card's ID, title or alias.
        result: What was built, in one line.

    Returns:
        The card file.

    Raises:
        LookupError: There is no competency card for the term.

    Example:
        >>> practice(project, "D-009", "토큰 발급 직접 구현").name  # doctest: +SKIP
        'D-009 JWT 직접 만들기.md'
    """
    competency = project.enums.value("debt_kind", "competency")
    card = next(
        (c for c in cards(project) if kind_of(project, c) == competency and (c.id.upper() == term.upper() or c.matches(term))), None
    )
    if card is None:
        raise LookupError(msg("No competency card for '{term}' (run lantern debt promote first)", term=term))
    text = frontmatter.set_fields(read(card.path), {"status": project.enums.value("debt_status", "practicing")})
    n = project.names
    if not n.is_unused("practice"):  # a missing section only loses the log line; check asks about it
        text = sections.append(text, n.titles("practice"), f"- {today()} {result}") or text
    write(card.path, text)
    return card.path


# --------------------------------------------------------------------------- debt status page (generated)


def stats(project: Project) -> dict:
    """Count the debt cards.

    Args:
        project: The project.

    Returns:
        total, open and resolved counts, by_status (status → count) and
        table (kind → topic → open count).

    Example:
        >>> stats(project)["open"]  # doctest: +SKIP
        3
    """
    cs = cards(project)
    enums = project.enums
    resolved = enums.value("debt_status", "resolved")
    table: dict[str, Counter] = {k: Counter() for k in enums.values("debt_kind")}
    status = Counter()
    for c in cs:
        st = str(c.meta.get("status") or "")
        status[st] += 1
        if st != resolved:
            table.setdefault(kind_of(project, c), Counter())[str(c.meta.get("area") or default_area(project))] += 1
    return {
        "total": len(cs),
        "open": sum(1 for c in cs if c.meta.get("status") != resolved),
        "resolved": status.get(resolved, 0),
        "by_status": dict(status),
        "table": {k: dict(v) for k, v in table.items()},
    }


def status_markdown(project: Project) -> str:
    """Build the table of open debt by kind and topic.

    Non-zero counts are bolded so open debt stands out in plain Markdown and Obsidian alike.

    Args:
        project: The project.

    Returns:
        A Markdown table: one row per kind, one column per topic, plus a total.

    Example:
        >>> status_markdown(project).splitlines()[0]  # doctest: +SKIP
        '| 부채 (열린 것) | 프론트 | 백엔드 | 기타 | 합계 |'
    """
    enums = project.enums
    areas = enums.values("area")
    kinds = enums.values("debt_kind")
    s = stats(project)
    lines = [msg("| Debt (open) | ") + " | ".join(areas) + msg(" | Total |"), "|---|" + ":-:|" * (len(areas) + 1)]
    for k in kinds:
        row = s["table"].get(k, {})
        icon = enums["debt_kind"].icon(k) if enums.get("debt_kind") else ""
        cells = [f"**{n}**" if (n := row.get(a, 0)) else "0" for a in areas]
        total = sum(row.values())
        total_cell = f"**{total}**" if total else "0"
        lines.append(f"| {icon} {k} | " + " | ".join(cells) + f" | {total_cell} |")
    return "\n".join(lines)


def write_status(project: Project) -> Path:
    """Write the generated debt status page (`📒 부채/부채 현황.md`).

    Args:
        project: The project.

    Returns:
        The page.

    Example:
        >>> write_status(project).name  # doctest: +SKIP
        '부채 현황.md'
    """
    p = project.folder("debt") / project.names.file("debt_status")
    s = stats(project)
    cs = cards(project)
    resolved = project.enums.value("debt_status", "resolved")
    open_cards = [c for c in cs if c.meta.get("status") != resolved]
    open_cards.sort(key=lambda c: (-int(c.meta.get("ask_count") or 0), c.id))
    rows = [msg("| Card | Kind | Topic | Status | Times asked | Note |"), "|---|---|---|---|---|---|"]
    for c in open_cards:
        st = str(c.meta.get("status") or "")
        note = str(c.meta.get("note") or "")
        k = kind_of(project, c)
        kind_icon = project.enums["debt_kind"].icon(k) if project.enums.get("debt_kind") else ""
        kind_cell = f"{kind_icon} {k}".strip()
        rows.append(
            f"| {wikilink(project, c.path, c.id + ' ' + c.title, table=True)} | {kind_cell} | {c.meta.get('area', '')} | "
            f"{status_label(project, st)} | {c.meta.get('ask_count', 0)} | {note.replace('|', chr(92) + '|')} |"
        )
    if len(rows) == 2:
        rows.append(msg("| (no open debt) | | | | | |"))
    open_counts = " · ".join(
        f"{status_label(project, v)} {s['by_status'].get(v, 0)}" for v in project.enums.values("debt_status") if v != resolved
    )
    body = "\n".join(
        [
            msg("# 📒 Debt Status"),
            "",
            msg("> ⚙️ Generated — `lantern debt status` · as of {now_minute}. Don't edit by hand.", now_minute=now_minute()),
            "",
            f"> [!abstract] {project.names.marker('glance')}",
            msg(
                "> Open debt {open} ({open_counts}) · {label} {resolved}",
                open=s["open"],
                open_counts=open_counts,
                label=project.enums.label("debt_status", "resolved"),
                resolved=s["resolved"],
            ),
            "",
            msg("## Count by kind · topic"),
            status_markdown(project),
            "",
            msg("## Open cards (most asked first)"),
            *rows,
            "",
        ]
    )
    meta = {
        "id": STATUS_DOC_ID,
        "type": "report",
        "status": project.enums.value("current_status", "active"),
        "generated": True,
        "updated": today(),
        "stats": {"open": s["open"], "resolved": s["resolved"], "total": s["total"]},
    }
    write(p, frontmatter.render(meta, body))
    return p
