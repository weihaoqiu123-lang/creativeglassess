"""Make the BTC 200K shield and its two quick-release temple sets in mm.

Run with uv run --no-project --python 3.12 --with build123d==0.13.0 python
assets/cad/x01/generate_200k.py from the repository root. The exports describe
nominal design geometry for the motion preview.
"""

import json
from pathlib import Path
import sys

from build123d import (
    Box, Color, Compound, Edge, Face, Helix, Plane, Polygon, Pos, Rot, Vector, Wire,
    Cylinder, extrude, export_gltf, export_step, fillet, loft, make_face, sweep,
)

OUT = Path(__file__).resolve().parent / "out" / "btc-200k-button"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "platform"))
from interface import (  # noqa: E402
    HINGE_Y, front_connector, temple_socket,
)

BLACK = Color(0.065, 0.068, 0.071)
LENS = Color(0.19, 0.20, 0.205)
METAL = Color(0.29, 0.30, 0.31)
PAD = Color(0.09, 0.093, 0.095)
RADIUS = 164.0
WRAP_CENTER = 2 - RADIUS
ROOT_Z = -26.0
BUTTON_Z = -14.0
BUTTON_TRAVEL = .96
COIL_BASE = 3.18
COIL_HEIGHT = 1.78

OUTER = [(-70, 25, 3), (-48, 26, 6), (48, 26, 6), (70, 25, 3),
         (74, 22, 2), (74, -12, 4), (69, -17, 4), (65, -25, 6),
         (20, -26, 6), (14, -23, 4), (6, -3, 3), (0, 1, 4),
         (-6, -3, 3), (-14, -23, 4), (-20, -26, 6), (-65, -25, 6),
         (-69, -17, 4), (-74, -12, 4), (-74, 22, 2)]
APERTURE = [(-69, 16.6, 2), (-44, 17.6, 3), (-37, 21.0, 4),
            (37, 21.0, 4), (44, 17.6, 3), (69, 16.6, 2), (71, -11.2, 4),
            (66, -15.8, 4), (62.5, -22, 6), (20, -23.1, 6), (16.3, -21, 3),
            (8.5, -1.5, 3), (0, 4.4, 4), (-8.5, -1.5, 3), (-16.3, -21, 3),
            (-20, -23.1, 6), (-62.5, -22, 6), (-66, -15.8, 4), (-71, -11.2, 4)]


def named(shape, label, color):
    shape.label = label
    shape.color = color
    return shape


def soft_profile(points):
    """Round each profile corner with a tangent quadratic segment."""
    vertex = [Vector(x, y, 0) for x, y, _ in points]
    incoming = []
    outgoing = []
    for index, point in enumerate(vertex):
        toward_previous = vertex[index - 1] - point
        toward_next = vertex[(index + 1) % len(vertex)] - point
        cut = min(points[index][2], toward_previous.length * .43, toward_next.length * .43)
        incoming.append(point + toward_previous.normalized() * cut)
        outgoing.append(point + toward_next.normalized() * cut)
    edges = []
    for index, point in enumerate(vertex):
        edges.append(Edge.make_line(outgoing[index - 1], incoming[index]))
        edges.append(Edge.make_bezier(incoming[index], point, outgoing[index]))
    return Face(Wire(edges))


def prism(points):
    return Pos(0, 0, -32) * extrude(soft_profile(points), amount=43, dir=(0, 0, 1))


def shell(outer, inner):
    a = Pos(0, 0, WRAP_CENTER) * Rot(90, 0, 0) * Cylinder(outer, 75)
    b = Pos(0, 0, WRAP_CENTER) * Rot(90, 0, 0) * Cylinder(inner, 76)
    return (a - b) & (Pos(0, 0, -13) * Box(165, 72, 42))


def round_block(width, height, depth, radius):
    box = Box(width, height, depth)
    return fillet(box.edges(), radius)


def shield_parts():
    outer = prism(OUTER)
    aperture = prism(APERTURE)
    lens_opening = Pos(0, -.34, 0) * extrude(soft_profile([
        (x * 1.024, y * 1.025, radius) for x, y, radius in APERTURE
    ]), amount=43, dir=(0, 0, 1))
    lens_opening = Pos(0, 0, -32) * lens_opening
    lens = lens_opening & shell(RADIUS - 1.15, RADIUS - 3.15)
    rim = ((outer - aperture) & shell(RADIUS, RADIUS - 4.6)) - lens
    parts = [named(rim, "shield_rim", BLACK), named(lens, "shield_lens", LENS)]
    for side, side_name in ((-1, "left"), (1, "right")):
        center_x = 55 * side
        insert_profile = [(center_x + x, 21.25 + y, 1.25)
                          for x, y in [(-10.2, -1.5), (10.2, -1.5), (10.2, 1.5), (-10.2, 1.5)]]
        insert = prism(insert_profile) & shell(RADIUS + .045, RADIUS - .08)
        parts.append(named(insert, f"{side_name}_brow_insert", BLACK))
        shoulder = Pos(side * 72.4, 18.0, -19.1) * round_block(7.35, 10.5, 7.35, .88)
        parts.append(named(shoulder - rim, f"{side_name}_shoulder", BLACK))
        pad = Pos(side * 8.5, -4.1, -3.5) * Rot(0, 0, side * 24) * round_block(3.4, 10, 3.2, .95)
        parts.append(named(pad, f"{side_name}_nose_pad", PAD))
    return parts


def connector_offset(side):
    return Pos(side * 4, 12, ROOT_Z + 10)


def connector_parts(side):
    prefix = "right" if side > 0 else "left"
    # Keep the platform tongue and pocket. The shield variant has a sloped
    # ear-side face for insertion and a square face for withdrawal retention.
    profile = Plane.YZ * Polygon(
        (HINGE_Y + 2.8, -15.3), (HINGE_Y + 2.8, -12.9),
        (HINGE_Y + 4.22, -12.9), (HINGE_Y + 4.22, -13.28),
        (HINGE_Y + 3.18, -15.3), align=None,
    )
    bump = Pos(side * 69 - 1, 0, 0) * extrude(make_face(profile), amount=2, dir=(1, 0, 0))
    original = front_connector(side, BLACK)
    pin = Pos(side * 69, HINGE_Y, -7.5) * Rot(90, 0, 0) * Cylinder(.8, 8.24)
    original[1] = named(pin, f"{prefix}_hinge_pin", METAL)
    original[-1] = named(bump, f"{prefix}_spring_bump", METAL)
    offset = connector_offset(side)
    return [named(offset * part, part.label, part.color) for part in original]


def control_point(side, x, y, z):
    return Pos(side * (69 + x), HINGE_Y + y, BUTTON_Z + z)


BEZEL_TAB_CENTERS = ((-2.73, -3.26), (-2.73, 3.26), (2.73, -3.26), (2.73, 3.26))


def shield_socket(side):
    shared = temple_socket(side, BLACK)[0]
    guide = control_point(side, 0, 4.77, 0) * round_block(5.90, 1.66, 6.11, .12)
    bezel_seat = control_point(side, 0, 5.47, 0) * round_block(6.32, .61, 7.26, .15)
    shared = shared - guide - bezel_seat
    for spring_x in (-2.50, 2.50):
        spring_seat = control_point(side, spring_x, 3.64, 0) * Cylinder(.39, 1.04, rotation=(90, 0, 0))
        shared = shared - spring_seat
    for x, z in BEZEL_TAB_CENTERS:
        locating_pocket = control_point(side, x, 4.97, z) * Box(.60, .72, .58)
        shared = shared - locating_pocket
    return connector_offset(side) * shared


def button_assembly(side, style):
    direction = "right" if side > 0 else "left"
    offset = connector_offset(side)
    # The stop flange is wider than the bezel aperture. The bezel attaches
    # after the plunger so the user cannot pull it from the socket.
    bezel = control_point(side, 0, 5.33, 0) * round_block(6.26, .30, 7.18, .12)
    opening = control_point(side, 0, 5.33, 0) * round_block(4.81, .85, 5.43, .16)
    bezel = bezel - opening
    for x, z in BEZEL_TAB_CENTERS:
        locating_tab = control_point(side, x, 4.99, z) * Box(.48, .56, .46)
        bezel = bezel + locating_tab
    head = control_point(side, 0, 5.43, 0) * round_block(4.46, .73, 5.03, .26)
    flange = control_point(side, 0, 5.05, 0) * round_block(5.65, .23, 5.70, .095)
    stem = control_point(side, 0, 4.65, .47) * round_block(1.62, .83, 1.45, .095)
    plunger = head + flange + stem

    coil = Helix(COIL_HEIGHT / 4, COIL_HEIGHT, .27)
    wire_plane = Plane(origin=coil.position_at(0), z_dir=coil.tangent_at(0))
    wire = Face(Wire.make_circle(.055, wire_plane))
    spring = Rot(-90, 0, 0) * sweep(wire, coil)
    parts = [named(offset * bezel, f"{direction}_button_bezel_{style}", BLACK),
             named(offset * plunger, f"{direction}_release_button_{style}", METAL)]
    for label, x in (("inboard", -2.50), ("outboard", 2.50)):
        spring_position = control_point(side, x, COIL_BASE, 0)
        parts.append(named(offset * spring_position * spring, f"{direction}_button_coil_{label}_{style}", METAL))
    return parts


def section(side, spec):
    x, y, z, width, height, radius = spec
    corners = [(-width / 2, -height / 2, radius), (width / 2, -height / 2, radius),
               (width / 2, height / 2, radius), (-width / 2, height / 2, radius)]
    return Pos(side * x, y, z) * soft_profile(corners)


def temple_parts(side, wide):
    label = "right" if side > 0 else "left"
    socket = shield_socket(side)
    # Both parts use the same solid collar. Tapers begin beyond the blind slot.
    if wide:
        sections = [(73, 18, ROOT_Z - 10.05, 7.34, 10.5, .87),
                    (73.7, 17.7, -51, 7.2, 10.35, .85), (73, 17.1, -83, 6.15, 8.5, 1),
                    (68.5, 12.4, -117, 5.4, 5.8, 1.25), (64.5, -1, -143, 5, 5.1, 1.6),
                    (62.5, -23.85, -160, 4.5, 4.3, 1.7)]
    else:
        sections = [(73, 18, ROOT_Z - 10.7, 7.35, 10.55, .86),
                    (73.7, 17.8, -53, 4.3, 5.2, .95), (73, 16.1, -84, 3.2, 4.15, .9),
                    (68.5, 12.4, -117, 3.9, 4.5, 1.2), (64.5, -1, -143, 4.5, 4.8, 1.5),
                    (62.5, -23.85, -160, 4.4, 4.3, 1.7)]
    body = loft([section(side, spec) for spec in sections])
    if wide:
        return [named(socket + body, f"{label}_temple_wide", BLACK), *button_assembly(side, "wide")]
    tip_split = Pos(0, 0, -176) * Box(180, 100, 103)
    return [named(socket, f"{label}_socket_slim", BLACK),
            named((body - socket) - tip_split, f"{label}_temple_slim", METAL),
            named(body & tip_split, f"{label}_ear_tip", PAD), *button_assembly(side, "slim")]


def insertion_press(gap):
    """Deflection from the sloped latch face and the moving top-hole edge."""
    if gap > 5.30 or gap <= .39:
        return 0.0
    leading_z = -10 - gap
    return min(BUTTON_TRAVEL, max(0, min(4.22, 3.18 + (leading_z + 15.30) * (1.04 / 2.02)) - 3.4 + .025))


def withdrawal_press(gap):
    button = BUTTON_TRAVEL * min(1.0, max(0.0, (1.5 - gap) / .8))
    return button, max(button, insertion_press(gap))


def verify_connectors():
    for side in (-1, 1):
        hinge, _, tongue, _, bump = connector_parts(side)
        socket = shield_socket(side)
        assert (hinge & socket).volume < 1e-6
        assert (tongue & socket).volume < 1e-6
        assert (bump & socket).volume < 1e-6
        assert (bump & (Pos(0, 0, -.9) * socket)).volume > .02
        bezel, button, *_ = button_assembly(side, "wide")
        assert (bezel & socket).volume < 1e-5
        pressed = Pos(0, -BUTTON_TRAVEL, 0) * bump
        assert (pressed & tongue).volume < 1e-6
        for index in range(13):
            depth = BUTTON_TRAVEL * index / 12
            moving_button = Pos(0, -depth, 0) * button
            assert (moving_button & socket).volume < 1e-5
            assert (moving_button & bezel).volume < 1e-5
            assert (moving_button & (Pos(0, -depth, 0) * bump)).volume < 1e-5
        assert ((Pos(0, .20, 0) * button) & bezel).volume > .05
        gaps = [index / 10 for index in range(1, 81)] + [.38, .39, .4, 5.28, 5.3]
        for gap in gaps:
            moving_socket = Pos(0, 0, -gap) * socket
            assert (moving_socket & tongue).volume < 1e-6
            assert (moving_socket & pressed).volume < 1e-6
            deflected = Pos(0, -insertion_press(gap), 0) * bump
            if (deflected & moving_socket).volume >= 1e-6 or (deflected & (Pos(0, 0, -gap) * button)).volume >= 1e-5:
                raise RuntimeError(f"Insertion cam intersects the socket at {gap:.2f} mm")
            button_depth, depth = withdrawal_press(gap)
            withdrawal_button = Pos(0, -button_depth, -gap) * button
            withdrawal_latch = Pos(0, -depth, 0) * bump
            if ((withdrawal_button & withdrawal_latch).volume >= 1e-5
                    or (withdrawal_button & tongue).volume >= 1e-5
                    or (withdrawal_latch & moving_socket).volume >= 1e-5):
                raise RuntimeError(f"Withdrawal button or latch intersects at {gap:.2f} mm")


def export_module(stem, parts):
    if not all(part.is_valid and part.volume > 0 for part in parts):
        raise RuntimeError(f"Invalid solid in {stem}")
    assembly = Compound(children=parts)
    assembly.label = stem
    export_step(assembly, str(OUT / f"{stem}.step"))
    export_gltf(assembly, str(OUT / f"{stem}.glb"), binary=True,
                linear_deflection=.04, angular_deflection=.10)


def main():
    verify_connectors()
    OUT.mkdir(parents=True, exist_ok=True)
    export_module("front", shield_parts() + connector_parts(-1) + connector_parts(1))
    export_module("temples-wide", temple_parts(-1, True) + temple_parts(1, True))
    export_module("temples-slim", temple_parts(-1, False) + temple_parts(1, False))
    profile_gaps = [index / 10 for index in range(83, 3, -1)] + [.39, 0]
    (OUT / "latch-motion.json").write_text(json.dumps({
        "release_travel_mm": BUTTON_TRAVEL,
        "coil_base_m": (18 + COIL_BASE) / 1000,
        "coil_height_m": COIL_HEIGHT / 1000,
        "insertion_mm": [[gap, insertion_press(gap)] for gap in profile_gaps],
        "withdrawal_mm": [[index / 10, *withdrawal_press(index / 10)] for index in range(59)],
    }), encoding="utf-8")
    print("BTC 200K: 3 STEP/GLB modules, verified nominal withdrawal and insertion on both sides")


if __name__ == "__main__":
    main()
