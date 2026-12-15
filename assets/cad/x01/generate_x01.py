"""Parametric X-01 BTC eyewear concept; all dimensions are millimetres.

This is a design-study assembly, not an approved optical or tooling drawing.
Run with: uv run --no-project --python 3.12 --with build123d==0.13.0 python generate_x01.py
"""

from pathlib import Path
from build123d import (
    Box, Color, Compound, Cylinder, Polygon, Pos, Rot,
    extrude, export_gltf, export_step, loft, make_face,
)

OUT = Path(__file__).resolve().parent

# Dimensions are concept choices informed by current commercial wraparound
# eyewear and ISO 8624's measuring vocabulary. They require fit and lens tests.
FRONT_WIDTH = 148.0
FRONT_HEIGHT = 52.0
TEMPLE_LENGTH = 145.0
HINGE_X = 71.0
HINGE_Y = 18.0
HINGE_Z = -13.0
LENS_WRAP_RADIUS = 164.0
LENS_THICKNESS = 2.0
FRONT_RIM_DEPTH = 5.0
NOSE_CLEARANCE = 20.0

BLACK = Color(0.055, 0.064, 0.073)
SMOKE = Color(0.18, 0.205, 0.22)
GOLD = Color(0.66, 0.47, 0.21)
RUBBER = Color(0.095, 0.105, 0.11)


def prism(points, z0=-30.0, depth=55.0):
    outline = Polygon(*points, align=None)
    return Pos(0, 0, z0) * extrude(make_face(outline), amount=depth)


def curved_sheet(radius, thickness):
    # Cylinder axis runs vertically; only the front arc is retained.
    center_z = -radius + 2.0
    outer = Pos(0, 0, center_z) * Rot(90, 0, 0) * Cylinder(radius, 100)
    inner = Pos(0, 0, center_z) * Rot(90, 0, 0) * Cylinder(radius - thickness, 102)
    forward_half = Pos(0, 0, -3) * Box(180, 100, 55)
    return (outer - inner) & forward_half


OUTER = [
    (-69, 26), (69, 26), (74, 22), (74, -15), (68, -24),
    (14, -26), (9, -20), (5, -7), (0, -2), (-5, -7),
    (-9, -20), (-14, -26), (-68, -24), (-74, -15), (-74, 22),
]
APERTURE = [
    (-65, 18), (65, 18), (68, 14), (68, -13), (63, -19),
    (18, -20), (12, -13), (9, 0), (0, 5), (-9, 0),
    (-12, -13), (-18, -20), (-63, -19), (-68, -13), (-68, 14),
]
LENS_EDGE = [
    (-66, 19), (66, 19), (69, 15), (69, -14), (64, -20),
    (17, -21), (11, -14), (8, -1), (0, 4), (-8, -1),
    (-11, -14), (-17, -21), (-64, -20), (-69, -14), (-69, 15),
]


def named(shape, label, color):
    shape.label = label
    shape.color = color
    return shape


# The aperture is cut from a five-millimetre front shell. The shield lens
# overlaps the aperture under the rim by about one millimetre for retention.
front = (prism(OUTER) - prism(APERTURE)) & curved_sheet(164, FRONT_RIM_DEPTH)
front = named(front, "front_shell", BLACK)
# Set the lens behind the rim's front surface. Coincident curved surfaces
# caused depth flicker and a serrated-looking silhouette in WebGL.
lens = Pos(0, 0, -0.8) * (prism(LENS_EDGE) & curved_sheet(LENS_WRAP_RADIUS, LENS_THICKNESS))
lens = named(lens, "shield_lens", SMOKE)

parts = [front, lens]


def temple(side):
    sx = float(side)
    sections = [
        Pos(sx * 72.0, 17.0, -17.0) * make_face(Polygon((-4.5, -4.0), (4.5, -4.0), (4.5, 4.0), (-4.5, 4.0), align=None)),
        Pos(sx * 71.5, 16.0, -62.0) * make_face(Polygon((-4.2, -3.7), (4.2, -3.7), (4.2, 3.7), (-4.2, 3.7), align=None)),
        Pos(sx * 68.0, 10.0, -120.0) * make_face(Polygon((-3.4, -3.0), (3.4, -3.0), (3.4, 3.0), (-3.4, 3.0), align=None)),
        Pos(sx * 64.0, 4.0, -157.0) * make_face(Polygon((-2.8, -2.4), (2.8, -2.4), (2.8, 2.4), (-2.8, 2.4), align=None)),
    ]
    return named(loft(sections), "right_temple" if side > 0 else "left_temple", BLACK)


for side, side_name in ((-1, "left"), (1, "right")):
    parts.append(temple(side))
    # Two physical hinge leaves plus a vertical pin. The pin is shown as
    # distinct material for the homepage explode animation.
    parts.append(named(Pos(side * HINGE_X, HINGE_Y, HINGE_Z) * Box(6, 5, 6), f"{side_name}_hinge_front", GOLD))
    parts.append(named(Pos(side * (HINGE_X + 1), HINGE_Y, HINGE_Z - 5) * Box(6, 5, 6), f"{side_name}_hinge_temple", GOLD))
    parts.append(named(Pos(side * HINGE_X, HINGE_Y, HINGE_Z - 2.5) * Rot(90, 0, 0) * Cylinder(1.1, 11), f"{side_name}_hinge_pin", GOLD))
    parts.append(named(Pos(side * 63.5, 4.0, -158.0) * Box(6, 5.3, 10), f"{side_name}_tip", RUBBER))
    parts.append(named(Pos(side * 72.0, 21.5, -22.0) * Box(1.2, 1.8, 18), f"{side_name}_brow_inlay", GOLD))
    # Three short, recessed-look brow bars follow the rendered X-01 visual.
    # The lens surface is never used as a structural mounting surface.
    for index, x in enumerate((47.0, 54.0, 61.0), start=1):
        parts.append(named(Pos(side * x, 23.5, 0.8) * Box(5.6, 0.8, 0.7), f"{side_name}_brow_block_{index}", GOLD))
    parts.append(named(Pos(side * 75.0, 11.0, -29.0) * Box(0.8, 3.2, 7.0), f"{side_name}_temple_block_a", GOLD))
    parts.append(named(Pos(side * 75.0, 9.0, -36.0) * Box(0.8, 2.4, 5.0), f"{side_name}_temple_block_b", GOLD))

# Separate, replaceable nose pads. Their shape and placement are concept only.
for side, side_name in ((-1, "left"), (1, "right")):
    parts.append(named(Pos(side * 10.0, -2.5, -1.5) * Box(5.5, 8.0, 3.0), f"{side_name}_nose_pad", RUBBER))

assembly = Compound(children=parts)
assembly.label = "X01_BTC_CONCEPT"

if not all(part.is_valid for part in parts):
    raise RuntimeError("Invalid BREP in X-01 assembly")

bb = assembly.bounding_box()
width = bb.max.X - bb.min.X
height = bb.max.Y - bb.min.Y
depth = bb.max.Z - bb.min.Z
if not 145 <= width <= 158 or not 48 <= height <= 57 or not 145 <= depth <= 180:
    raise RuntimeError(f"Unexpected assembly bounds: {width:.1f} x {height:.1f} x {depth:.1f} mm")

step_path = OUT / "x01-btc-concept.step"
glb_path = OUT / "x01-btc-concept.glb"
export_step(assembly, str(step_path))
export_gltf(assembly, str(glb_path), binary=True, linear_deflection=0.025, angular_deflection=0.06)

print(f"X-01 concept: {len(parts)} named assemblies, {width:.1f} × {height:.1f} × {depth:.1f} mm")
print(f"STEP: {step_path}")
print(f"GLB: {glb_path}")
