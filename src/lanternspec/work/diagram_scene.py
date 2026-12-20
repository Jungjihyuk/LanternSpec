"""Edit an Excalidraw drawing: find boxes by number, change texts, add · join · remove boxes and make room for them.

Responsibilities:
    - read and write the JSON of a `.excalidraw` file
    - place what is added (a person who drags boxes around keeps their layout: things below only move down or up together)

Not here:
    - drawing the picture people see → work/diagram_svg.py
    - which file a drawing is in, and the document beside it → work/diagram.py
"""

from __future__ import annotations

import copy
import json
import re
import zlib
from collections import Counter
from typing import Any

from ..core.messages import msg

Element = dict[str, Any]

NUMBER = re.compile(r"^([A-Z]{1,3})(\d+)\b")  # the number a box's text starts with: D1, R2, DB1
SHAPES = ("rectangle", "diamond", "ellipse")
LINES = ("arrow", "line")
PREFIX = {"ask": "D", "do": "P", "main": "R", "good": "R", "stop": "R", "warn": "R", "limit": "L"}  # when the drawing has no example
WIDTH = 960  # how wide the bundled drawings are
GAP, LABEL_GAP = 44, 84  # between two boxes, without and with a word on the arrow
SIDE_GAP = 120
SECTION_GAP = 48
FRAME_PAD = 24  # inside a frame drawn around boxes
PAD = 14
TOUCH = 4  # space between an arrow's end and its box


def text_width(text: str, size: float) -> float:
    """Estimate how wide a line of text is drawn (no font file is read).

    Args:
        text: One line.
        size: Font size in pixels.

    Returns:
        The width in pixels, a little generous.

    Example:
        >>> round(text_width("가나", 10), 1), round(text_width("ab", 10), 1)
        (18.4, 11.6)
    """
    return size * sum(0.92 if ord(c) > 0x2E80 else 0.3 if c in " .,·'\"()|:!il" else 0.58 for c in text)


def wrap(text: str, size: float, room: float) -> str:
    r"""Break text into lines that fit, at spaces only; line breaks already there stay.

    Args:
        text: The text.
        size: Font size in pixels.
        room: The width to fit in.

    Returns:
        The text with line breaks.

    Example:
        >>> wrap("하나 둘 셋", 10, 35)
        '하나 둘\n셋'
    """
    out: list[str] = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split(" "):
            longer = f"{line} {word}".strip()
            if line and text_width(longer, size) > room:
                out.append(line)
                line = word
            else:
                line = longer
        out.append(line)
    return "\n".join(out)


class Scene:
    """One drawing, held as the JSON Excalidraw writes.

    A box is named by the number its text starts with ("D1") or by its id, an arrow by the two boxes it joins ("D1:R1").

    Attributes:
        data: The whole file.
        elements: The drawing's elements, back to front (the ones deleted in Excalidraw are left out).

    Example:
        >>> scene = Scene({"elements": [{"id": "a", "type": "rectangle", "x": 0, "y": 0, "width": 200, "height": 60}]})
        >>> scene.set_text("a", "D1 로그인했나?")
        >>> scene.get("D1")["id"]
        'a'
    """

    def __init__(self, data: dict[str, Any]) -> None:
        """Take the parsed JSON of a drawing.

        Args:
            data: The file's content.

        Raises:
            ValueError: It is not an Excalidraw drawing.
        """
        if not isinstance(data, dict) or not isinstance(data.get("elements"), list):
            raise ValueError(msg("Not an Excalidraw drawing"))
        self.data = data
        self.elements: list[Element] = [e for e in data["elements"] if not e.get("isDeleted")]

    @classmethod
    def parse(cls, text: str) -> Scene:
        """Read a drawing from the text of a `.excalidraw` file.

        Args:
            text: The file's text.

        Returns:
            The drawing.

        Raises:
            ValueError: It is not an Excalidraw drawing.

        Example:
            >>> len(Scene.parse('{"elements": []}').elements)
            0
        """
        try:
            return cls(json.loads(text))
        except json.JSONDecodeError as e:
            raise ValueError(msg("Not an Excalidraw drawing")) from e

    def dump(self) -> str:
        r"""Write the drawing as the text of a `.excalidraw` file, one element per line so that git shows what changed.

        Returns:
            The file's text.

        Example:
            >>> Scene({"type": "excalidraw", "elements": [{"id": "a"}]}).dump()
            '{\n"type": "excalidraw",\n"elements": [\n{"id": "a"}\n]\n}\n'
        """
        # `index` is Excalidraw's own ordering key; without it the order of the list counts, which is what we keep
        items = [{k: v for k, v in e.items() if k != "index"} for e in self.elements]
        parts = []
        for key, value in self.data.items():
            if key == "elements":
                body = ",\n".join(json.dumps(e, ensure_ascii=False) for e in items)
                parts.append(f'"elements": [\n{body}\n]' if items else '"elements": []')
            else:
                parts.append(f"{json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}")
        return "{\n" + ",\n".join(parts) + "\n}\n"

    # ----------------------------------------------------------------- finding

    def by_id(self, id_: str | None) -> Element | None:
        """Find an element by its id.

        Args:
            id_: The id.

        Returns:
            The element, or None.

        Example:
            >>> Scene({"elements": [{"id": "a"}]}).by_id("b") is None
            True
        """
        return next((e for e in self.elements if e.get("id") == id_), None)

    def label(self, element: Element) -> Element | None:
        """Find the text written inside a box or on an arrow.

        Args:
            element: The box or arrow.

        Returns:
            Its text element, or None.

        Example:
            >>> scene = Scene({"elements": [{"id": "a"}, {"id": "t", "type": "text", "containerId": "a"}]})
            >>> scene.label(scene.elements[0])["id"]
            't'
        """
        return next((e for e in self.elements if e.get("type") == "text" and e.get("containerId") == element["id"]), None)

    def words(self, element: Element) -> str:
        """Read what an element says: its own text, or the text inside it.

        Args:
            element: Any element.

        Returns:
            The text without the line breaks made only to fit; "" when it says nothing.

        Example:
            >>> scene = Scene({"elements": [{"id": "t", "type": "text", "text": "제목"}]})
            >>> scene.words(scene.elements[0])
            '제목'
        """
        source = element if element.get("type") == "text" else self.label(element)
        return str(source.get("originalText") or source.get("text") or "") if source else ""

    def number(self, element: Element) -> str:
        """Read the number a box's text starts with.

        Args:
            element: The box.

        Returns:
            The number, e.g. "D1"; "" when it has none.

        Example:
            >>> scene = Scene({"elements": [{"id": "a"}, {"id": "t", "type": "text", "containerId": "a", "text": "D1 로그인?"}]})
            >>> scene.number(scene.elements[0])
            'D1'
        """
        m = NUMBER.match(self.words(element))
        return m.group(0) if m else ""

    def boxes(self) -> list[Element]:
        """List the boxes that say something, top to bottom (the colour key at the bottom is left out).

        Returns:
            The boxes.

        Example:
            >>> Scene({"elements": [{"id": "a", "type": "rectangle"}]}).boxes()
            []
        """
        found = [e for e in self.elements if e.get("type") in SHAPES and self.words(e) and not _meta(e).get("key")]
        return sorted(found, key=lambda e: (e["y"], e["x"]))

    def arrows(self) -> list[tuple[Element, Element, Element]]:
        """List the arrows that join two boxes.

        Returns:
            (arrow, box it leaves, box it reaches).

        Example:
            >>> Scene({"elements": []}).arrows()
            []
        """
        out = []
        for e in self.elements:
            if e.get("type") == "arrow":
                a = self.by_id((e.get("startBinding") or {}).get("elementId"))
                b = self.by_id((e.get("endBinding") or {}).get("elementId"))
                if a and b:
                    out.append((e, a, b))
        return out

    def get(self, ref: str) -> Element:
        """Find a box by its number, a text or box by its id, or an arrow by the boxes it joins.

        Args:
            ref: "D1", "title" or "D1:R1".

        Returns:
            The element.

        Raises:
            LookupError: Nothing has that name, or two boxes have the same number.

        Example:
            >>> Scene({"elements": [{"id": "title", "type": "text", "text": "제목"}]}).get("title")["text"]
            '제목'
        """
        if ":" in ref:
            start, end = (self.get(x)["id"] for x in ref.split(":", 1))
            for arrow, a, b in self.arrows():
                if (a["id"], b["id"]) == (start, end):
                    return arrow
            raise LookupError(msg("No arrow {ref} in the drawing", ref=ref))
        same = [b for b in self.boxes() if self.number(b) == ref]
        if len(same) > 1:
            raise LookupError(msg("Two boxes have the number {ref} — give one of them another number", ref=ref))
        found = same[0] if same else self.by_id(ref)
        if found is None:
            raise LookupError(
                msg("No box {ref} in the drawing (boxes: {items})", ref=ref, items=", ".join(self.name(b) for b in self.boxes()) or "—")
            )
        return found

    def name(self, element: Element) -> str:
        """Say how to point at an element in a command.

        Args:
            element: The box or text.

        Returns:
            Its number, else its id.

        Example:
            >>> scene = Scene({"elements": [{"id": "title", "type": "text", "text": "제목"}]})
            >>> scene.name(scene.elements[0])
            'title'
        """
        return self.number(element) or str(element["id"])

    def numbers(self) -> list[str]:
        """List the numbers in the drawing, top to bottom.

        Returns:
            The numbers, e.g. ["D1", "R1"].

        Example:
            >>> Scene({"elements": []}).numbers()
            []
        """
        return [n for n in (self.number(b) for b in self.boxes()) if n]

    def blanks(self) -> list[str]:
        """List what still has a template blank (`{{…}}`) in it.

        Returns:
            How to point at each of them.

        Example:
            >>> Scene({"elements": [{"id": "title", "type": "text", "text": "{{질문}}"}]}).blanks()
            ['title']
        """
        out = []
        for e in self.elements:
            if e.get("type") == "text" and "{{" in self.words(e):
                box = self.by_id(e.get("containerId"))
                pair = next(((a, b) for arrow, a, b in self.arrows() if box is arrow), None)
                out.append(f"{self.name(pair[0])}:{self.name(pair[1])}" if pair else self.name(box or e))
        return out

    def notes(self) -> dict[str, Any]:
        """Get what lantern noted about the whole drawing; change it to note more.

        It is kept on the line that names the kind of drawing, because Excalidraw keeps what is on elements.

        Returns:
            The notes: "kind" (decision · structure · concept) and, in a work's copy, "base"; {} when that line is gone.

        Example:
            >>> Scene({"elements": [{"id": "kind", "customData": {"lantern": {"kind": "concept"}}}]}).notes()
            {'kind': 'concept'}
        """
        return next((_meta(e) for e in self.elements if _meta(e).get("kind")), {})

    # ----------------------------------------------------------------- changing

    def set_text(self, ref: str, text: str) -> None:
        r"""Change what a box, a heading or an arrow says; a box that gets too small grows and what is below moves down.

        A box keeps its number unless the new text starts with one.

        Args:
            ref: Which one ("D1", "title", "D1:R1").
            text: The new text; "\n" breaks the line.

        Raises:
            LookupError: Nothing has that name.

        Example:
            >>> box = {"id": "a", "type": "rectangle", "x": 0, "y": 0, "width": 120, "height": 40}
            >>> scene = Scene({"elements": [box]})
            >>> scene.set_text("a", "D1 아주 긴 질문을 여기에 쓰면 상자가 커진다")
            >>> scene.set_text("D1", "짧은 질문?")
            >>> scene.words(box), box["height"] > 40
            ('D1 짧은 질문?', True)
        """
        element = self.get(ref)
        if element.get("type") in LINES:
            self._write_on_arrow(element, text)
            return
        if element.get("type") == "text":
            old = element["y"] + element["height"]
            self._write(element, text, WIDTH)
            self._shift(old, element["y"] + element["height"] - old, keep=element)
            return
        number = self.number(element)
        if number and not NUMBER.match(text):
            text = f"{number} {text}"
        self._write_in_box(element, text)

    def add(
        self, after: str, text: str, role: str = "ask", side: str = "down", label: str | None = None, next_label: str | None = None
    ) -> str:
        """Add a box below or beside another one, joined by an arrow.

        Below a box that already leads down, the new box goes in between: the arrow's word stays on the way in,
        unless `label` gives another.

        Args:
            after: The box it comes after ("D1").
            text: What it says; a number is put in front unless it starts with one.
            role: Which kind of box, as in the colour key: start · ask · do · main · good · stop · warn · limit.
            side: "down" or "right".
            label: The word on the arrow into it, e.g. "예".
            next_label: The word on the arrow from it to the box that came next.

        Returns:
            The new box's number (or id when its kind has no number).

        Raises:
            LookupError: The box to come after does not exist, or the drawing has no box of that role to copy.
            ValueError: The number is taken, or there is no room on the right.

        Example:
            >>> scene.add("D2", "환불 기간이 지났나?", label="예")  # doctest: +SKIP
            'D3'
        """
        first = self.get(after)
        if first.get("type") not in SHAPES:
            raise LookupError(msg("{ref} is not a box", ref=after))
        like = self._like(role)
        found = NUMBER.match(text)
        number = found.group(0) if found else self._next_number(role)
        if number in self.numbers():
            raise ValueError(msg("The number {number} is already in the drawing", number=number))
        if number and not found:
            text = f"{number} {text}"
        joined = role != "limit"
        bottom = first["y"] + first["height"]
        if side == "right":
            beside = [b for b in self.boxes() if b["x"] >= first["x"] + first["width"]]
            spot = Counter((b["x"], b["width"]) for b in beside).most_common(1)
            x, width = spot[0][0] if spot else (first["x"] + first["width"] + SIDE_GAP, first["width"])
            box = self._box(like, number, x, first["y"], width, first["height"])
            blocked = [b for b in self.boxes() if _overlap(b, box)]
            if blocked:
                raise ValueError(msg("No room to the right of {ref}: {other} is there", ref=after, other=self.name(blocked[0])))
            self._append(box)
            self._write_in_box(box, text, push=False)
            if box["height"] > first["height"]:
                self._grow(first, box["height"], keep=box)
            if joined:
                self._join(first, box, label)
            return self.name(box)
        onward = next(
            ((arrow, b) for arrow, a, b in self.arrows() if a is first and b["y"] >= bottom - 1 and _share(first, b, "x") > 0), None
        )
        if onward and label is None:
            label = self.words(onward[0]) or None
        box = self._box(like, number, first["x"], bottom + (LABEL_GAP if label else GAP), first["width"], 0)
        self._append(box)
        self._write_in_box(box, text, push=False)
        end = box["y"] + box["height"]
        others = [e for e in self.elements if e is not box and e.get("containerId") != box["id"] and e.get("type") not in LINES]
        if onward:
            self._drop(onward[0])
            self._shift(bottom, end + (LABEL_GAP if next_label else GAP) - onward[1]["y"], keep=box, only_down=True)
            self._join(box, onward[1], next_label)
        else:
            below = [e["y"] for e in others if e["y"] >= bottom and _share(first, e, "x") > 0]
            frames = [_bottom(e) for e in others if self._holds(e, first)]
            self._shift(
                bottom,
                max([end + SECTION_GAP - y for y in below] + [end + FRAME_PAD - y for y in frames], default=0),
                keep=box,
                only_down=True,
            )
        if joined:
            self._join(first, box, label)
        return self.name(box)

    def add_section(self, title: str, start: str, role: str = "start") -> str:
        """Add a part of its own (a heading and the box it starts with) above the limits at the bottom.

        Args:
            title: The heading, e.g. "2. 답이 끝날 때".
            start: What the first box says.
            role: Which kind the first box is.

        Returns:
            How to point at the first box.

        Raises:
            LookupError: The drawing has no heading or no box of that role to copy.

        Example:
            >>> scene.add_section("2. 환불할 때", "고객이 환불을 요청함")  # doctest: +SKIP
            'flow2'
        """
        like = self._like(role)
        headings = [e for e in self.elements if _meta(e).get("part") == "heading"]
        rules = [e for e in self.elements if _meta(e).get("part") == "rule"]
        if not headings or not rules:
            raise LookupError(msg("The drawing has no heading to copy (was it made with lantern diagram new?)"))
        last = max(headings, key=lambda e: e["y"])
        top = last["y"] if last["id"] == "limits" else max(_bottom(e) for e in self.elements) + SECTION_GAP
        n = 1
        while self.by_id(f"flow{n}") or self.by_id(f"flow{n}-title"):
            n += 1
        number = self._next_number(role)
        examples = [b for b in self.boxes() if _meta(b).get("role") == role]
        width = examples[0]["width"] if examples else WIDTH / 2
        box = self._box(like, number, 0, top + 60, width, 0, id_=f"flow{n}")
        heading, rule = copy.deepcopy(last), copy.deepcopy(rules[-1])
        heading.update(id=f"flow{n}-title", x=0, y=top)
        rule.update(id=f"flow{n}-rule", x=0, y=top + 38)
        self._append(box)
        self._write_in_box(box, start if NUMBER.match(start) or not number else f"{number} {start}", push=False)
        self._append(heading)
        self._append(rule)
        self._write(heading, title, WIDTH)
        own = (box, heading, rule)
        self._shift(top, box["y"] + box["height"] + SECTION_GAP - top, keep=own)
        return self.name(box)

    def connect(self, start: str, end: str, label: str | None = None) -> list[str]:
        """Join two boxes with an arrow.

        Args:
            start: The box it leaves.
            end: The box it reaches.
            label: The word on it.

        Returns:
            The boxes the straight arrow runs over; a person bends it around them in Excalidraw.

        Raises:
            LookupError: One of the boxes does not exist.
            ValueError: They are joined that way already.

        Example:
            >>> scene.connect("M2", "E1", "알림")  # doctest: +SKIP
            []
        """
        a, b = self.get(start), self.get(end)
        if a.get("type") not in SHAPES or b.get("type") not in SHAPES or a is b:
            raise ValueError(msg("An arrow joins two boxes"))
        if any(x is a and y is b for _, x, y in self.arrows()):
            raise ValueError(msg("{start} and {end} are joined already", start=start, end=end))
        self._join(a, b, label)
        (ax, ay), (bx, by) = _route(a, b)
        path = [(ax + (bx - ax) * i / 100, ay + (by - ay) * i / 100) for i in range(101)]
        others = [e for e in self.boxes() if e is not a and e is not b]
        return [self.name(e) for e in others if any(e["x"] < x < e["x"] + e["width"] and e["y"] < y < _bottom(e) for x, y in path)]

    def remove(self, refs: list[str]) -> None:
        """Remove boxes, texts or arrows; what led to a removed box goes on to what came after it, and the gap closes.

        Args:
            refs: Which ones ("D2", "R2", "D1:R1").

        Raises:
            LookupError: One of them does not exist (nothing is removed then).

        Example:
            >>> scene.remove(["D2", "R2"])  # doctest: +SKIP
        """
        targets = [self.get(ref) for ref in refs]
        gone = {t["id"] for t in targets}
        for t in targets:
            if t.get("type") not in SHAPES:
                self._drop(t)
        for t in (t for t in targets if t.get("type") in SHAPES):
            above = [(e, a) for e, a, b in self.arrows() if b is t and a["id"] not in gone and _bottom(a) <= t["y"]]
            below = [(e, b) for e, a, b in self.arrows() if a is t and b["id"] not in gone and b["y"] >= _bottom(t)]
            word = self.words(above[0][0]) if above else ""
            for arrow, a, b in self.arrows():
                if a is t or b is t:
                    self._drop(arrow)
            self._drop(t)
            band = [e for e in self.elements if e.get("type") not in LINES and e["y"] < _bottom(t) and _bottom(e) > t["y"]]
            holders = [e for e in band if self._holds(e, t)]
            left = [e for e in band if e not in holders and e.get("containerId") not in gone and e["id"] not in gone]
            if not left:
                gap = below[0][1]["y"] - _bottom(t) if below else t["y"] - _bottom(above[0][1]) if above else 0
                self._shift(_bottom(t), -(t["height"] + gap))
            if len(above) == 1 and len(below) == 1:
                self._join(above[0][1], below[0][1], word or None)

    # ----------------------------------------------------------------- inside

    def _like(self, role: str) -> Element:
        """The box whose colours a new box of this role copies (the colour key has one of each)."""
        found = [e for e in self.elements if e.get("type") in SHAPES and _meta(e).get("role") == role]
        if not found:
            roles = sorted({str(_meta(e)["role"]) for e in self.elements if e.get("type") in SHAPES and _meta(e).get("role")})
            raise LookupError(
                msg("The drawing has no '{role}' box to copy the colours of (it has: {items})", role=role, items=", ".join(roles) or "—")
            )
        return next((e for e in found if not _meta(e).get("key")), found[0])

    def _next_number(self, role: str) -> str:
        """The next free number for a role, with the letters its other boxes use."""
        used = [NUMBER.match(self.words(b)) for b in self.boxes() if _meta(b).get("role") == role and not _meta(b).get("part")]
        letters = Counter(m.group(1) for m in used if m).most_common(1)
        if not letters and (role not in PREFIX or any(m is None for m in used)):
            return ""  # boxes of this kind go without a number (where a flow starts)
        prefix = letters[0][0] if letters else PREFIX[role]
        taken = [int(m.group(2)) for m in (NUMBER.match(n) for n in self.numbers()) if m and m.group(1) == prefix]
        return f"{prefix}{max(taken, default=0) + 1}"

    def _new(self, like: Element | None, type_: str, id_: str, **values: Any) -> Element:
        """A new element with another one's looks."""
        seed = zlib.crc32(id_.encode()) & 0x7FFFFFFF
        base: Element = {
            "angle": 0,
            "strokeColor": "#868e96",
            "backgroundColor": "transparent",
            "fillStyle": "solid",
            "strokeWidth": 2,
            "strokeStyle": "solid",
            "roughness": 0,
            "opacity": 100,
            "roundness": None,
        }
        looks = {k: like[k] for k in base if k in like} if like else {}
        fixed = {"groupIds": [], "frameId": None, "boundElements": [], "isDeleted": False, "link": None, "locked": False}
        return {
            "id": id_,
            "type": type_,
            **base,
            **looks,
            **fixed,
            "seed": seed,
            "version": 1,
            "versionNonce": seed,
            "updated": 1,
            **values,
        }

    def _free_id(self, wanted: str) -> str:
        id_, n = wanted, 2
        while self.by_id(id_):
            id_, n = f"{wanted}-{n}", n + 1
        return id_

    def _box(self, like: Element, number: str, x: float, y: float, width: float, height: float, id_: str = "") -> Element:
        role = _meta(like).get("role")
        id_ = id_ or self._free_id(number or f"box-{role}")
        return self._new(like, like["type"], id_, x=x, y=y, width=width, height=height, customData={"lantern": {"role": role}})

    def _append(self, element: Element) -> None:
        self.elements.append(element)

    def _drop(self, element: Element) -> None:
        """Take an element out, with the text it holds and what points at it."""
        gone = {element["id"]} | {e["id"] for e in self.elements if e.get("containerId") == element["id"]}
        self.elements = [e for e in self.elements if e["id"] not in gone]
        for e in self.elements:
            if e.get("boundElements"):
                e["boundElements"] = [b for b in e["boundElements"] if b.get("id") not in gone]
            for side in ("startBinding", "endBinding"):
                if (e.get(side) or {}).get("elementId") in gone:
                    e[side] = None

    def _write(self, element: Element, text: str, room: float) -> None:
        """Put words into a text element and size it."""
        size = element.get("fontSize") or 20
        line = element.get("lineHeight") or 1.25
        fitted = wrap(text, size, room)
        lines = fitted.split("\n")
        element.update(text=fitted, originalText=text, width=max(text_width(x, size) for x in lines), height=len(lines) * size * line)

    def _text_for(self, holder: Element, size: int, color: str) -> Element:
        """The text element of a box or arrow, made when it has none yet."""
        text = self.label(holder)
        if text is None:
            style = next((e for e in self.elements if e.get("type") == "text"), {})
            looks = {"fontFamily": style.get("fontFamily", 2), "lineHeight": style.get("lineHeight", 1.35)}
            text = self._new(None, "text", self._free_id(f"{holder['id']}-text"), x=0, y=0, width=0, height=0, **looks)
            text.update(strokeColor=color, fontSize=size, textAlign="center", verticalAlign="middle", containerId=holder["id"])
            text.update(autoResize=True)
            self._append(text)
            holder["boundElements"] = [*(holder.get("boundElements") or []), {"type": "text", "id": text["id"]}]
        return text

    def _write_in_box(self, box: Element, text: str, push: bool = True) -> None:
        """Write into a box, growing it when the words need more room; with `push`, what is below moves down."""
        element = self.label(box)
        if element is None:
            like = next((e for e in self.elements if e is not box and _role(e) == _role(box) and _role(e) and self.label(e)), None)
            model = self.label(like) if like else None
            key = bool(like) and _meta(like or {}).get("key")
            size = 18 if key or not model else model["fontSize"]  # the colour key is written smaller
            element = self._text_for(box, size, model["strokeColor"] if model else "#1e1e1e")
        room = box["width"] * (0.5 if box["type"] == "diamond" else 1) - 2 * PAD
        self._write(element, text, room)
        need = element["height"] * (2 if box["type"] == "diamond" else 1) + 2 * PAD
        if need > box["height"] and push:
            self._grow(box, need)
        box["height"] = max(box["height"], need)
        self._place_text(box)

    def _write_on_arrow(self, arrow: Element, text: str) -> None:
        """Write a word on an arrow, making room when the two boxes are too close for it."""
        element = self._text_for(arrow, 16, "#1864ab")
        self._write(element, text, 200)
        pair = next(((a, b) for e, a, b in self.arrows() if e is arrow), None)
        if pair and pair[1]["y"] >= _bottom(pair[0]) and _share(*pair, "x") > 0:
            self._shift(pair[1]["y"] - TOUCH - 1, LABEL_GAP - (pair[1]["y"] - _bottom(pair[0])), keep=pair[0], only_down=True)
        self._place_word(arrow)

    def _place_text(self, box: Element) -> None:
        """Put a box's text back where its alignment says."""
        text = self.label(box)
        if text is None:
            return
        spare = box["width"] - text["width"]
        text["x"] = box["x"] + {"left": 5, "right": spare - 5}.get(text.get("textAlign", "center"), spare / 2)
        tall = box["height"] - text["height"]
        text["y"] = box["y"] + {"top": 5, "bottom": tall - 5}.get(text.get("verticalAlign", "middle"), tall / 2)

    def _place_word(self, arrow: Element) -> None:
        """Put an arrow's word back on its middle."""
        text = self.label(arrow)
        if text is None:
            return
        x, y = middle(arrow)
        text["x"], text["y"] = x - text["width"] / 2, y - text["height"] / 2

    def _grow(self, box: Element, height: float, keep: Element | None = None) -> None:
        """Make a box taller; what is below moves down by as much."""
        old = _bottom(box)
        more = height - box["height"]
        box["height"] = height
        self._place_text(box)
        self._shift(old, more, keep=(box, keep) if keep else box)

    def _holds(self, outer: Element, inner: Element) -> bool:
        """Whether a box without words of its own is drawn around another (the dashed frame of our system)."""
        return (
            outer.get("type") in (*SHAPES, "frame")
            and self.label(outer) is None
            and outer["x"] <= inner["x"]
            and outer["x"] + outer["width"] >= inner["x"] + inner["width"]
            and outer["y"] <= inner["y"]
        )

    def _shift(self, line: float, by: float, keep: Element | tuple[Element, ...] = (), only_down: bool = False) -> None:
        """Move everything below a line by the same amount, so a layout a person made stays as it is.

        Frames drawn across the line grow instead, and arrows across it stretch.
        """
        if abs(by) < 0.5 or (only_down and by < 0):
            return
        kept = {e["id"] for e in (keep if isinstance(keep, tuple) else (keep,))}
        for e in self.elements:
            if e["id"] in kept or e.get("containerId"):
                continue
            if e.get("type") in (*LINES, "freedraw") and e.get("points"):
                points = [(e["x"] + p[0], e["y"] + p[1]) for p in e["points"]]
                if any(y >= line for _, y in points):
                    set_points(e, [(x, y + by if y >= line else y) for x, y in points])
            elif e["y"] >= line:
                e["y"] += by
            elif _bottom(e) > line and e.get("type") in (*SHAPES, "frame") and self.label(e) is None:
                e["height"] += by
        for e in self.elements:
            if e.get("type") in SHAPES and e["id"] not in kept:
                self._follow(e)
            elif e.get("type") == "arrow":
                self._place_word(e)

    def _follow(self, box: Element) -> None:
        """Bring a moved box's text along."""
        text = self.label(box)
        if text is not None and not (box["y"] <= text["y"] and _bottom(text) <= _bottom(box)):
            self._place_text(box)
        elif text is not None and text.get("verticalAlign", "middle") == "middle":
            text["y"] = box["y"] + (box["height"] - text["height"]) / 2

    def _join(self, a: Element, b: Element, label: str | None) -> None:
        """Draw a straight arrow between the facing sides of two boxes."""
        like = next((e for e in self.elements if e.get("type") == "arrow"), None)
        arrow = self._new(
            like, "arrow", self._free_id(f"{self.name(a)}-{self.name(b)}"), x=0, y=0, width=0, height=0, points=[[0, 0], [0, 0]]
        )
        arrow.update(startArrowhead=None, endArrowhead="arrow", lastCommittedPoint=None, elbowed=False)
        for side, box in (("startBinding", a), ("endBinding", b)):
            arrow[side] = {"elementId": box["id"], "focus": 0, "gap": TOUCH}
            box["boundElements"] = [*(box.get("boundElements") or []), {"type": "arrow", "id": arrow["id"]}]
        self._append(arrow)
        set_points(arrow, _route(a, b))
        if label:
            self._write_on_arrow(arrow, label)


# --------------------------------------------------------------------------- geometry


def set_points(element: Element, points: list[tuple[float, float]]) -> None:
    """Give a line its points, from absolute positions.

    Args:
        element: The arrow or line.
        points: Where it goes, as (x, y) on the canvas.

    Example:
        >>> line = {}
        >>> set_points(line, [(10, 10), (10, 30)])
        >>> line["points"], line["height"]
        ([[0, 0], [0, 20]], 20)
    """
    x0, y0 = points[0]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    element.update(x=x0, y=y0, width=max(xs) - min(xs), height=max(ys) - min(ys), points=[[x - x0, y - y0] for x, y in points])


def middle(element: Element) -> tuple[float, float]:
    """Find the point halfway along an arrow, where its word sits.

    Args:
        element: The arrow.

    Returns:
        (x, y) on the canvas.

    Example:
        >>> middle({"x": 10, "y": 0, "points": [[0, 0], [0, 40]]})
        (10.0, 20.0)
    """
    points = element["points"]
    half = len(points) // 2
    if len(points) % 2:
        return element["x"] + float(points[half][0]), element["y"] + float(points[half][1])
    (ax, ay), (bx, by) = points[half - 1], points[half]
    return element["x"] + (ax + bx) / 2, element["y"] + (ay + by) / 2


def _meta(element: Element) -> dict[str, Any]:
    """What lantern noted on an element (Excalidraw keeps it)."""
    return (element.get("customData") or {}).get("lantern") or {}


def _role(element: Element) -> str:
    return str(_meta(element).get("role") or "")


def _bottom(element: Element) -> float:
    return element["y"] + element["height"]


def _share(a: Element, b: Element, axis: str) -> float:
    """How much two elements overlap along an axis (negative: the distance between them)."""
    size = "width" if axis == "x" else "height"
    return min(a[axis] + a[size], b[axis] + b[size]) - max(a[axis], b[axis])


def _overlap(a: Element, b: Element) -> bool:
    return _share(a, b, "x") > 0 and _share(a, b, "y") > 0


def _route(a: Element, b: Element) -> list[tuple[float, float]]:
    """Two points: from the side of `a` that faces `b` to the side of `b` that faces `a`."""
    across, down = _share(a, b, "x"), _share(a, b, "y")
    if across > 0 or (down <= 0 and down < across):
        x = max(a["x"], b["x"]) + across / 2 if across > 0 else None
        ax, bx = (x, x) if x is not None else (a["x"] + a["width"] / 2, b["x"] + b["width"] / 2)
        if b["y"] >= a["y"]:
            return [(ax, _bottom(a) + TOUCH), (bx, b["y"] - TOUCH)]
        return [(ax, a["y"] - TOUCH), (bx, _bottom(b) + TOUCH)]
    y = max(a["y"], b["y"]) + down / 2 if down > 0 else None
    ay, by = (y, y) if y is not None else (a["y"] + a["height"] / 2, b["y"] + b["height"] / 2)
    if b["x"] >= a["x"]:
        return [(a["x"] + a["width"] + TOUCH, ay), (b["x"] - TOUCH, by)]
    return [(a["x"] - TOUCH, ay), (b["x"] + b["width"] + TOUCH, by)]
