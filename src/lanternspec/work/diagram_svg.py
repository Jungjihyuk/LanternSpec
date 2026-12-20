"""Draw an Excalidraw drawing as SVG, so documents show it without Excalidraw.

Only clean shapes: hand-drawn wobble and hatching are left out. A kind of element it can't draw is reported, never dropped silently.
"""

from __future__ import annotations

import math
from html import escape
from typing import Any

from .diagram_scene import SHAPES, Element, Scene

MARGIN = 24
FONTS = {1: "Virgil", 2: "Helvetica", 3: "Cascadia", 5: "Excalifont", 6: "Nunito", 7: "Lilita One", 8: "Comic Shanns", 9: "Liberation Sans"}
ASCENT = 0.77  # share of a line's letters above the baseline (Helvetica), as Excalidraw places them
DASHES = {"dashed": "8 {}", "dotted": "1.5 {}"}
DRAWN = (*SHAPES, "text", "arrow", "line", "freedraw", "image", "frame")


def draw(scene: Scene, mark: str = "") -> tuple[str, list[str]]:
    """Draw the whole drawing on white.

    Args:
        scene: The drawing.
        mark: A comment to put in the file, so it can be told which drawing it was made from.

    Returns:
        (the SVG, the kinds of elements that could not be drawn).

    Example:
        >>> svg, missing = draw(Scene({"elements": [{"id": "a", "type": "rectangle", "x": 0, "y": 0, "width": 10, "height": 10}]}))
        >>> svg.startswith("<svg"), missing
        (True, [])
    """
    missing = sorted({str(e.get("type")) for e in scene.elements if e.get("type") not in DRAWN})
    shown = [e for e in scene.elements if e.get("type") in DRAWN]
    corners = [c for e in shown for c in _corners(e)] or [(0.0, 0.0)]
    left, top = min(x for x, _ in corners) - MARGIN, min(y for _, y in corners) - MARGIN
    width, height = max(x for x, _ in corners) + MARGIN - left, max(y for _, y in corners) + MARGIN - top
    files = scene.data.get("files") or {}
    body = "\n".join(_element(scene, e, files) for e in shown)
    size = f'viewBox="{_n(left)} {_n(top)} {_n(width)} {_n(height)}" width="{_n(width)}" height="{_n(height)}"'
    back = f'<rect x="{_n(left)}" y="{_n(top)}" width="{_n(width)}" height="{_n(height)}" fill="#ffffff"/>'
    note = f"<!-- {mark} -->\n" if mark else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" {size}>\n{note}{back}\n{body}\n</svg>\n', missing


def _n(value: float) -> str:
    """A short number."""
    return f"{value:.1f}".removesuffix(".0")


def _points(e: Element) -> list[tuple[float, float]]:
    return [(e["x"] + p[0], e["y"] + p[1]) for p in e.get("points") or [[0, 0]]]


def _corners(e: Element) -> list[tuple[float, float]]:
    """The points a drawing has to make room for, turned when the element is."""
    if e.get("points"):
        corners = _points(e)
    else:
        x, y, w, h = e["x"], e["y"], e["width"], e["height"]
        corners = [(x, y), (x + w, y), (x, y + h), (x + w, y + h)]
    angle = e.get("angle") or 0
    if not angle:
        return corners
    cx, cy = _centre(e)
    cos, sin = math.cos(angle), math.sin(angle)
    return [(cx + (x - cx) * cos - (y - cy) * sin, cy + (x - cx) * sin + (y - cy) * cos) for x, y in corners]


def _centre(e: Element) -> tuple[float, float]:
    if e.get("points"):
        xs, ys = [p[0] for p in _points(e)], [p[1] for p in _points(e)]
        return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return e["x"] + e["width"] / 2, e["y"] + e["height"] / 2


def _stroke(e: Element, dashed: bool = True) -> str:
    width = e.get("strokeWidth") or 2
    dash = DASHES.get(str(e.get("strokeStyle"))) if dashed else None
    dashes = f' stroke-dasharray="{dash.format(_n(8 + width))}"' if dash else ""
    color = escape(str(e.get("strokeColor") or "#1e1e1e"))
    return f'stroke="{color}" stroke-width="{_n(width)}" stroke-linecap="round" stroke-linejoin="round"{dashes}'


def _fill(e: Element) -> str:
    color = str(e.get("backgroundColor") or "transparent")
    if color == "transparent":
        return 'fill="none"'
    light = "" if e.get("fillStyle", "solid") == "solid" else ' fill-opacity="0.5"'  # hatched in Excalidraw
    return f'fill="{escape(color)}"{light}'


def _radius(e: Element) -> float:
    """Excalidraw's corner: a quarter of the shorter side, at most 32px for boxes."""
    if not e.get("roundness"):
        return 0
    quarter = min(e["width"], e["height"]) * 0.25
    return min(quarter, 32) if e["roundness"].get("type") == 3 else quarter


def _element(scene: Scene, e: Element, files: dict[str, Any]) -> str:
    """One element as SVG."""
    kind = e["type"]
    x, y, w, h = e["x"], e["y"], e["width"], e["height"]
    if kind == "rectangle":
        out = f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="{_n(_radius(e))}" {_fill(e)} {_stroke(e)}/>'
    elif kind == "ellipse":
        out = f'<ellipse cx="{_n(x + w / 2)}" cy="{_n(y + h / 2)}" rx="{_n(w / 2)}" ry="{_n(h / 2)}" {_fill(e)} {_stroke(e)}/>'
    elif kind == "diamond":
        corners = f"{_n(x + w / 2)},{_n(y)} {_n(x + w)},{_n(y + h / 2)} {_n(x + w / 2)},{_n(y + h)} {_n(x)},{_n(y + h / 2)}"
        out = f'<polygon points="{corners}" {_fill(e)} {_stroke(e)}/>'
    elif kind == "text":
        out = _text(e)
    elif kind == "image":
        url = str((files.get(str(e.get("fileId"))) or {}).get("dataURL") or "")
        safe = escape(url) if url.startswith("data:image/") else ""
        out = f'<image x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" href="{safe}"/>'
    elif kind == "frame":
        words = escape(str(e.get("name") or ""))
        name = f'<text x="{_n(x)}" y="{_n(y - 6)}" font-size="14" font-family="sans-serif" fill="#868e96">{words}</text>'
        out = f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="8" fill="none" stroke="#bbbbbb"/>{name}'
    else:
        out = _line(scene, e)
    attrs = ""
    if e.get("angle"):
        cx, cy = _centre(e)
        attrs += f' transform="rotate({_n(math.degrees(e["angle"]))} {_n(cx)} {_n(cy)})"'
    if (e.get("opacity") or 100) < 100:
        attrs += f' opacity="{e["opacity"] / 100}"'
    return f"<g{attrs}>{out}</g>" if attrs else out


def _text(e: Element) -> str:
    size, line = e.get("fontSize") or 20, (e.get("lineHeight") or 1.25) * (e.get("fontSize") or 20)
    align = e.get("textAlign", "left")
    x = e["x"] + {"center": e["width"] / 2, "right": e["width"]}.get(align, 0)
    anchor = {"center": "middle", "right": "end"}.get(align, "start")
    first = e["y"] + (line - size) / 2 + size * ASCENT
    font = f"{FONTS.get(e.get('fontFamily') or 0, 'Helvetica')}, sans-serif"
    attrs = f'font-size="{_n(size)}" font-family="{font}" fill="{escape(str(e.get("strokeColor") or "#1e1e1e"))}" text-anchor="{anchor}"'
    rows = str(e.get("text") or "").split("\n")
    spans = "".join(f'<tspan x="{_n(x)}" y="{_n(first + i * line)}">{escape(row)}</tspan>' for i, row in enumerate(rows))
    return f"<text {attrs}>{spans}</text>"


def _path(points: list[tuple[float, float]], curved: bool) -> str:
    """A path through the points; rounded lines bend smoothly through each of them."""
    out = [f"M{_n(points[0][0])} {_n(points[0][1])}"]
    for i in range(1, len(points)):
        p1, p2 = points[i - 1], points[i]
        if curved and len(points) > 2:
            p0, p3 = points[max(i - 2, 0)], points[min(i + 1, len(points) - 1)]
            a = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            b = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            out.append(f"C{_n(a[0])} {_n(a[1])} {_n(b[0])} {_n(b[1])} {_n(p2[0])} {_n(p2[1])}")
        else:
            out.append(f"L{_n(p2[0])} {_n(p2[1])}")
    return " ".join(out)


def _line(scene: Scene, e: Element) -> str:
    """An arrow, a line or a freehand stroke; the line stops around an arrow's word."""
    points = _points(e)
    curved = bool(e.get("roundness"))
    closed = e["type"] == "line" and len(points) > 2 and math.dist(points[0], points[-1]) < 1
    path = f'<path d="{_path(points, curved)}" {_fill(e) if closed else 'fill="none"'} {_stroke(e)}'
    word = scene.label(e) if e["type"] == "arrow" else None
    before = ""
    if word:
        id_ = f"gap-{escape(str(e['id']))}"
        left, top = min(x for x, _ in points) - 50, min(y for _, y in points) - 50
        right, bottom = max(x for x, _ in points) + 50, max(y for _, y in points) + 50
        all_ = f'<rect x="{_n(left)}" y="{_n(top)}" width="{_n(right - left)}" height="{_n(bottom - top)}" fill="white"/>'
        size = f'width="{_n(word["width"] + 8)}" height="{_n(word["height"])}"'
        hole = f'<rect x="{_n(word["x"] - 4)}" y="{_n(word["y"])}" {size} fill="black"/>'
        area = f'x="{_n(left)}" y="{_n(top)}" width="{_n(right - left)}" height="{_n(bottom - top)}"'
        before = f'<mask id="{id_}" maskUnits="userSpaceOnUse" {area}>{all_}{hole}</mask>'
        path += f' mask="url(#{id_})"'
    out = f"{before}{path}/>"
    if len(points) > 1:
        out += _head(e, str(e.get("endArrowhead") or ""), points[-2], points[-1])
        out += _head(e, str(e.get("startArrowhead") or ""), points[1], points[0])
    return out


def _head(e: Element, kind: str, back: tuple[float, float], tip: tuple[float, float]) -> str:
    """The end of an arrow: open, filled, a bar or a dot."""
    length = math.dist(back, tip)
    if not kind or not length:
        return ""
    size = min(16 if "triangle" in kind or kind in ("bar", "dot", "circle") else 18, length / 2)
    ux, uy = (tip[0] - back[0]) / length, (tip[1] - back[1]) / length
    color = escape(str(e.get("strokeColor") or "#1e1e1e"))
    if kind in ("dot", "circle", "circle_outline"):
        fill = "#ffffff" if kind.endswith("outline") else color
        r = size / 4
        return f'<circle cx="{_n(tip[0] - ux * r)}" cy="{_n(tip[1] - uy * r)}" r="{_n(r)}" fill="{fill}" {_stroke(e, False)}/>'
    if kind == "bar":
        a, b = (tip[0] - uy * size / 2, tip[1] + ux * size / 2), (tip[0] + uy * size / 2, tip[1] - ux * size / 2)
        return f'<path d="{_path([a, b], False)}" {_stroke(e, False)}/>'
    wing = math.tan(math.radians(22))
    bx, by = tip[0] - ux * size, tip[1] - uy * size
    a, b = (bx - uy * size * wing, by + ux * size * wing), (bx + uy * size * wing, by - ux * size * wing)
    if "triangle" in kind:
        fill = "#ffffff" if kind.endswith("outline") else color
        return f'<path d="{_path([a, tip, b], False)} Z" fill="{fill}" {_stroke(e, False)}/>'
    return f'<path d="{_path([a, tip, b], False)}" fill="none" {_stroke(e, False)}/>'
