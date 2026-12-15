"""Six front modules and six interchangeable temple pairs from one datum.

All dimensions are millimetres. These solids are visual and dimensional design
masters for pre-sale presentation, not a released optical or tooling drawing.
"""

from dataclasses import dataclass

from build123d import (
    Box, Circle, Color, Ellipse, Polygon, Pos, RectangleRounded, Rot, Text,
    extrude, fillet, loft, make_face,
)

from interface import CONNECTOR_X, front_connector, temple_socket


@dataclass(frozen=True)
class Style:
    id: str
    name: str
    line: str
    description: str
    main_hex: str
    accent_hex: str
    main: Color
    accent: Color
    lens: Color | None = None


FRONTS: dict[str, Style] = {
    "square": Style("square", "FORM 01", "CORE", "柔和方框，清晰而利落。", "#393f43", "#a9b5ad", Color(.22,.25,.27), Color(.64,.71,.68), Color(.78,.86,.85)),
    "round": Style("round", "FORM 02", "CORE", "圆框与轻盈的玳瑁琥珀。", "#553b2d", "#d1ad7e", Color(.34,.23,.17), Color(.82,.67,.47), Color(.80,.86,.82)),
    "btc": Style("btc", "BTC / DOUBLE", "WEB3", "双环轮廓与金属眉线。", "#3a4144", "#c39254", Color(.23,.26,.27), Color(.76,.52,.28), Color(.18,.23,.25)),
    "doge": Style("doge", "DOGE / GOOD BOY", "WEB3", "蜜金、奶油色与轻微上扬的犬耳。", "#b87837", "#ead6ae", Color(.71,.40,.16), Color(.91,.81,.64), Color(.78,.84,.81)),
    "shib": Style("shib", "SHIB / REDLINE", "WEB3", "赤橙眉峰和更锋利的轮廓。", "#c4482e", "#f1d4b6", Color(.76,.20,.12), Color(.94,.78,.64), Color(.19,.23,.25)),
    "bonk": Style("bonk", "BONK / IMPACT", "WEB3", "琥珀框体与亮黄冲击线。", "#b9741e", "#f8d818", Color(.73,.45,.12), Color(.96,.82,.05), Color(.32,.35,.35)),
}

TEMPLES: dict[str, Style] = {
    "metal": Style("metal", "BRUSHED METAL", "CORE", "薄金属镜腿。", "#818e92", "#434d50", Color(.45,.51,.54), Color(.26,.30,.31)),
    "acetate": Style("acetate", "AMBER ACETATE", "CORE", "茶琥珀板材镜腿。", "#a26432", "#d1ad7e", Color(.62,.31,.12), Color(.82,.67,.47)),
    "btc": Style("btc", "BTC / DOUBLE", "WEB3", "石墨镜腿与金色双线。", "#3a4144", "#c39254", Color(.23,.26,.27), Color(.76,.52,.28)),
    "doge": Style("doge", "DOGE / GOOD BOY", "WEB3", "蜜金镜腿与浅奶油尾线。", "#b87837", "#ead6ae", Color(.71,.40,.16), Color(.91,.81,.64)),
    "shib": Style("shib", "SHIB / REDLINE", "WEB3", "赤橙镜腿与浅色下缘。", "#c4482e", "#f1d4b6", Color(.76,.20,.12), Color(.94,.78,.64)),
    "bonk": Style("bonk", "BONK / IMPACT", "WEB3", "橙色镜腿与三道冲击切线。", "#f28b16", "#f8d818", Color(.94,.42,.06), Color(.96,.82,.05)),
}


def named(shape, name: str, color: Color):
    shape.label = name
    shape.color = color
    return shape


def _face(style: str, *, opening: bool):
    if style == "round":
        return make_face(Ellipse(25.5 if opening else 29.5, 20 if opening else 24))
    if style == "btc":
        return make_face(RectangleRounded(53 if opening else 60, 39 if opening else 47, 18 if opening else 21))
    if style == "bonk":
        if opening:
            points = [(-26,-16),(-21,-20),(20,-20),(27,-13),(26,15),(20,20),(-20,20),(-27,14)]
        else:
            points = [(-31,-18),(-24,-24),(24,-24),(32,-15),(31,18),(24,25),(-24,25),(-32,17)]
        return make_face(Polygon(*points, align=None))
    if style == "shib":
        return make_face(RectangleRounded(53 if opening else 61, 40 if opening else 48, 8 if opening else 11))
    return make_face(RectangleRounded(54 if opening else 62, 40 if opening else 48, 10 if opening else 12))


def _lens_mark(style: str, side: int, x_center: float, lens_color: Color):
    """Subtle edge print only; the central viewing zone is unmarked."""
    x = side * (x_center + 17)
    y = 14.5
    if style in ("btc", "doge"):
        glyph = Text("₿" if style == "btc" else "Ð", font_size=2.4, font="Arial")
        shape = Pos(x, y, .25) * extrude(glyph, amount=.04)
    elif style == "shib":
        shape = Pos(x, y, .25) * extrude(make_face(Polygon(
            (-1,-.6),(-1,.35),(-.55,1),(0,.5),(.55,1),(1,.35),(1,-.6),
            (0,-1), align=None)), amount=.04)
    else:
        shape = Pos(x, y, .25) * extrude(make_face(Polygon(
            (-1,-.35),(-.16,1),(.1,.15),(1,.35),(0,-1), align=None)), amount=.04)
    return named(shape, ("left" if side < 0 else "right") + "_lens_edge_mark", lens_color)


def front_parts(style_id: str):
    style = FRONTS[style_id]
    parts = []
    lens_center = 35 if style_id == "round" else 36
    for side in (-1, 1):
        word = "left" if side < 0 else "right"
        x = side * lens_center
        outer = Pos(x, 0, -4) * extrude(_face(style_id, opening=False), amount=5.0)
        aperture = Pos(x, 0, -4.8) * extrude(_face(style_id, opening=True), amount=6.6)
        rim = fillet((outer - aperture).edges(), radius=.48)
        if style_id in ("doge", "shib"):
            upper = rim & (Pos(x, 23, -1.5) * Box(70, 56, 12))
            lower = rim & (Pos(x, -33.5, -1.5) * Box(70, 57, 12))
            parts.append(named(upper, f"{word}_upper_sculpted_rim", style.main))
            parts.append(named(lower, f"{word}_lower_sculpted_rim", style.main))
        else:
            parts.append(named(rim, f"{word}_sculpted_rim", style.main))
        lens_blank = Pos(x, 0, -1.65) * extrude(_face(style_id, opening=True), amount=1.8)
        parts.append(named(lens_blank, f"{word}_fitted_lens_blank", style.lens or Color(.8,.86,.84)))
        # The endpiece overlaps the outer rim and carries force into the hinge.
        endpiece = Pos(side * 65.4, 6.0, -3.9) * fillet(Box(8.3, 7.8, 5.0).edges(), radius=.75)
        parts.append(named(endpiece, f"{word}_endpiece", style.main))
        parts.extend(front_connector(side, style.main))
        if style_id in ("doge", "shib"):
            ear_height = 3.2 if style_id == "shib" else 2.4
            ear = Pos(0, 0, -4) * extrude(make_face(Polygon(
                (side*55, 20), (side*61, 23+ear_height),
                (side*65, 19), align=None,
            )), amount=5)
            parts.append(named(ear, f"{word}_ear_brow", style.main))
            cheek = Pos(side*53, -20.1, 1.1) * Box(18, 1.1, .55)
            parts.append(named(cheek, f"{word}_light_cheek_inlay", style.accent))
        elif style_id == "btc":
            # A pair of long horizontal lines reads as B's double bowl when
            # the whole front is rotated; both follow the existing rim.
            upper_mark = rim & (Pos(x, 22.8, .8) * Box(44, 1.0, .55))
            lower_mark = rim & (Pos(x, -22.8, .8) * Box(34, .75, .55))
            parts.append(named(upper_mark, f"{word}_double_brow_inlay", style.accent))
            parts.append(named(lower_mark, f"{word}_lower_double_inlay", style.accent))
        elif style_id == "bonk":
            slash = Pos(0,0,-3.8) * extrude(make_face(Polygon(
                (side*58,23),(side*64,26),(side*67,23), align=None,
            )), amount=5)
            parts.append(named(slash, f"{word}_impact_corner", style.accent))
        if style_id in ("btc", "doge", "shib", "bonk"):
            parts.append(_lens_mark(style_id, side, lens_center, style.accent))
    bridge = Pos(0, 10.4, -1.5) * fillet(Box(19 if style_id == "round" else 18.5, 6.8, 5.0).edges(), radius=1.2)
    parts.append(named(bridge, "sculpted_bridge", style.main))
    # Integral pads sit behind the optical field, one on each side of bridge.
    for side in (-1,1):
        pad = Pos(side*8.2, -7.2, -4.3) * extrude(make_face(Ellipse(2.4, 4.0)), amount=1.4)
        parts.append(named(pad, ("left" if side < 0 else "right") + "_nose_contact", style.accent))
    return parts


TEMPLE_PROFILES = {
    # X, Y, Z, width, height. The socket is identical; these are the
    # visible lengths after the common root and their ear-contact bends.
    "metal": [
        (69,6,-20.5,4.8,7.0), (70,5,-38,3.2,5.8),
        (72,2,-82,2.0,4.1), (72,-4,-121,1.8,3.8), (70,-12,-150,2.5,5.0),
    ],
    "acetate": [
        (69,6,-20.5,6.1,10.0), (70,5,-38,7.0,12.2),
        (72,3,-62,6.1,10.8), (73,0,-86,4.8,8.1),
        (73,-5,-121,4.2,7.2), (70,-12,-150,4.4,7.6),
    ],
    "btc": [
        (69,6,-20.5,6.1,10.0), (70,5,-38,6.2,10.2),
        (71,4,-66,5.8,9.4), (72,1,-88,4.5,7.4),
        (72,-4,-121,3.7,6.1), (70,-12,-150,4.0,6.9),
    ],
    "doge": [
        (69,6,-20.5,6.1,10.0), (71,5,-38,6.5,10.6),
        (74,3,-64,5.7,9.0), (75,1,-87,4.5,7.2),
        (74,-4,-121,4.0,7.3), (70,-12,-150,5.2,8.7),
    ],
    "shib": [
        (69,6,-20.5,6.1,10.0), (71,6,-36,7.2,11.8),
        (75,3,-60,5.7,8.7), (75,0,-84,4.2,6.2),
        (73,-5,-121,3.5,5.4), (70,-12,-150,4.3,7.0),
    ],
    "bonk": [
        (69,6,-20.5,6.1,10.0), (71,6,-36,7.0,12.0),
        (75,3,-58,7.1,11.0), (75,0,-82,5.7,8.8),
        (73,-5,-121,4.1,6.8), (70,-12,-150,4.9,7.7),
    ],
}


def _temple_body(side: int, style_id: str):
    stations = TEMPLE_PROFILES[style_id]
    sections = []
    for x, y, z, thick, tall in stations:
        sections.append(Pos(side*x,y,z) * make_face(Polygon(
            (-thick/2,-tall/2),(thick/2,-tall/2),
            (thick/2,tall/2),(-thick/2,tall/2),align=None,
        )))
    return fillet(loft(sections).edges(), radius=.42)


def _temple_emblem(style_id: str, side: int, accent: Color):
    """A small recessed-style cameo in the side face, never in the lens."""
    orient = Rot(0, side*90, 0)
    base = Pos(side*72.9, 5.1, -38) * orient
    disk = base * extrude(Circle(4.5), amount=.55)
    pieces = [named(disk, ("left" if side < 0 else "right")+"_coin_cameo", accent)]
    if style_id == "doge":
        icon = Text("Ð", font_size=6, font="Arial")
    elif style_id == "shib":
        icon = make_face(Polygon((-3,-1),(-3,1),(-1.5,3),
                                 (0,1.5),(1.5,3),(3,1),(3,-1),
                                 (0,-2.8),align=None))
    elif style_id == "btc":
        icon = Text("₿", font_size=6, font="Arial")
    else:
        icon = make_face(Polygon((-3,-1),(0,3),(.6,.5),(3,1),
                                 (0,-3),align=None))
    pieces.append(named(base * Pos(0,0,.57) * extrude(icon, amount=.28),
                        ("left" if side < 0 else "right")+"_coin_symbol", Color(.13,.14,.15)))
    return pieces


def temple_parts(style_id: str):
    style = TEMPLES[style_id]
    parts = []
    slim = style_id == "metal"
    for side in (-1,1):
        word = "left" if side < 0 else "right"
        parts.extend(temple_socket(side, style.main))
        parts.append(named(_temple_body(side, style_id), f"{word}_temple_body", style.main))
        if not slim:
            # The visible core follows the temple but terminates before the
            # ear contact zone. A real sample would require lamination study.
            parts.append(named(Pos(side*73.0, 1.0, -75) * Box(.65, 1.1, 78),
                               f"{word}_metal_core", Color(.66,.66,.62)))
        tip = Pos(side*70, -12, -149) * fillet(Box(4.5, 7.0, 10.0).edges(), radius=1.6)
        parts.append(named(tip, f"{word}_soft_tip", style.accent if style_id != "metal" else Color(.15,.17,.18)))
        if style_id in ("btc", "doge", "shib", "bonk"):
            parts.extend(_temple_emblem(style_id, side, style.accent))
            if style_id == "doge":
                parts.append(named(Pos(side*74.4,1.5,-70) * Box(.48,1.1,36), f"{word}_cream_tail_line", style.accent))
            if style_id == "shib":
                parts.append(named(Pos(side*74.4,-1.5,-73) * Box(.48,1.1,43), f"{word}_pale_lower_line", style.accent))
            if style_id == "bonk":
                for n,z in enumerate((-55,-62,-69),1):
                    parts.append(named(Pos(side*74.1,4,z)*Box(.55,4,1.6), f"{word}_impact_stripe_{n}", style.accent))
    return parts
