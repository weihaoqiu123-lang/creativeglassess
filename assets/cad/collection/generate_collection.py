"""D-01 and B-01 parametric eyewear design studies. All design units: mm.

The STEP files are editable geometry for factory review, not released tooling.
Run: uv run --no-project --python 3.12 --with build123d==0.13.0 python generate_collection.py
"""

from pathlib import Path
from build123d import (
    Box, Color, Compound, Cylinder, Ellipse, Polygon, Pos, RectangleRounded,
    Rot, extrude, export_gltf, export_step, fillet, loft, make_face,
)

OUT = Path(__file__).resolve().parent
AMBER = Color(0.54, 0.25, 0.055)
CREAM = Color(0.89, 0.79, 0.59)
COBALT = Color(0.10, 0.20, 0.75)
GOLD = Color(0.73, 0.47, 0.17)
CLEAR = Color(0.82, 0.88, 0.85)
YELLOW = Color(0.98, 0.69, 0.025)
ORANGE = Color(0.95, 0.24, 0.035)
PLUM = Color(0.23, 0.09, 0.18)
RED = Color(0.69, 0.035, 0.025)


def part(shape, name, color):
    shape.label = name
    shape.color = color
    return shape


def temple(side, label, color, start_x=70, end_x=75, start_y=8):
    s = float(side)
    stations = (
        (start_x, start_y, -4, 5.8, 11.0),
        (start_x + 2, start_y - 1, -28, 5.0, 10.5),
        (end_x + 2, 1.0, -96, 4.3, 8.4),
        (end_x, -9.0, -137, 4.0, 7.2),
        (end_x - 2, -13.0, -150, 4.0, 6.2),
    )
    sections = []
    for x, y, z, thick, height in stations:
        face = make_face(Polygon(
            (-thick / 2, -height / 2), (thick / 2, -height / 2),
            (thick / 2, height / 2), (-thick / 2, height / 2), align=None,
        ))
        sections.append(Pos(s * x, y, z) * face)
    return part(fillet(loft(sections).edges(), radius=0.35), label, color)


def export_design(name, parts, expected_width):
    assert all(shape.is_valid for shape in parts), f"{name}: invalid solid"
    assembly = Compound(children=parts)
    assembly.label = name.upper().replace('-', '_')
    box = assembly.bounding_box()
    width = box.max.X - box.min.X
    if not expected_width - 5 <= width <= expected_width + 5:
        raise ValueError(f"{name}: front width {width:.1f} outside concept range")
    export_step(assembly, str(OUT / f"{name}.step"))
    # Presentation mesh is deliberately lighter than the exact STEP solids.
    export_gltf(assembly, str(OUT / f"{name}.glb"), binary=True, linear_deflection=0.18, angular_deflection=0.22)
    print(f"{name}: {len(parts)} parts, total bounds {width:.1f} × {box.max.Y-box.min.Y:.1f} × {box.max.Z-box.min.Z:.1f} mm")


def doge_optical():
    """52-20-145 optical concept: two replaceable lenses and laminated acetate."""
    items = []
    top_clip = Pos(0, 25, -1.5) * Box(160, 60, 20)  # split at Y=-5
    bottom_clip = Pos(0, -35, -1.5) * Box(160, 60, 20)
    for side, word in ((-1, 'left'), (1, 'right')):
        x = side * 36  # 52 mm lens width + 20 mm bridge = 72 mm centre spacing
        outer = Pos(x, 0, -4) * extrude(RectangleRounded(59, 47, 11), amount=5)
        aperture = Pos(x, 0, -5) * extrude(RectangleRounded(52, 40, 9), amount=7)
        rim = fillet((outer - aperture).edges(), radius=0.45)
        items.append(part(rim & top_clip, f'{word}_amber_brow', AMBER))
        items.append(part(rim & bottom_clip, f'{word}_cream_lower_rim', CREAM))
        # The blank overlaps the aperture by 0.4 mm per side for a future
        # edging/groove study; the factory sets the actual retention geometry.
        items.append(part(Pos(x, 0, -2.3) * extrude(RectangleRounded(52.8, 40.8, 9.2), amount=1.7), f'{word}_clear_lens_blank', CLEAR))

        # A restrained 3.5 mm brow lift reads as Shiba ears at a glance;
        # it is fused to the upper acetate in the factory, not attached to glass.
        ear_points = [(side * 54, 20), (side * 65, 27), (side * 64, 17)]
        items.append(part(Pos(0, 0, -4) * extrude(make_face(Polygon(*ear_points, align=None)), amount=5), f'{word}_brow_lift', AMBER))

        items.append(temple(side, f'{word}_amber_temple', AMBER, start_x=70, end_x=77, start_y=7))
        core_sections = []
        for sx, sy, sz, height in ((73, 6.5, -15, 1.2), (75, 3.8, -58, 1.2), (79, 0, -102, 1.0)):
            core_sections.append(Pos(side * sx, sy, sz) * make_face(Polygon((-0.45, -height/2), (0.45, -height/2), (0.45, height/2), (-0.45, height/2), align=None)))
        items.append(part(loft(core_sections), f'{word}_temple_metal_core', GOLD))
        inlay_sections = []
        for sx, sy, sz, height in ((73, 0, -14, 0.8), (76, -1, -54, 3.6), (79, -3, -102, 0.8)):
            inlay_sections.append(Pos(side * sx, sy, sz) * make_face(Polygon((-0.42, -height/2), (0.42, -height/2), (0.42, height/2), (-0.42, height/2), align=None)))
        items.append(part(loft(inlay_sections), f'{word}_cream_temple_swoosh', CREAM))
        cover = fillet(Box(5.5, 9, 6).edges(), radius=0.7)
        items.append(part(Pos(side * 70.5, 7, -5) * cover, f'{word}_cobalt_hinge_cover', COBALT))
        items.append(part(Pos(side * 70, 7, -5) * Rot(90, 0, 0) * Cylinder(1.1, 12), f'{word}_hinge_pin', GOLD))

        # A small original animal silhouette cameo sits on the outside of the
        # temple, away from the wearer and the optical field.
        cameo = Pos(side * 74.1, 6, -22) * Rot(0, side * 90, 0) * extrude(make_face(Ellipse(5.4, 4.7)), amount=0.8)
        items.append(part(cameo, f'{word}_shiba_cameo', GOLD))
        tip = fillet(Box(4.8, 7.5, 9).edges(), radius=1.2)
        items.append(part(Pos(side * 75.5, -13, -149) * tip, f'{word}_temple_tip', CREAM))

    bridge = fillet(Box(17, 6.5, 5).edges(), radius=1.2)
    items.append(part(Pos(0, 12.4, -1.5) * bridge, 'keyhole_bridge', AMBER))
    export_design('d01-doge-optical', items, expected_width=163)


def bonk_sun():
    """54-18-145 oval sun concept: thick yellow front and orange temples."""
    items = []
    for side, word in ((-1, 'left'), (1, 'right')):
        x = side * 36
        outer = Pos(x, 0, -5) * extrude(make_face(Ellipse(30.5, 22)), amount=6)
        aperture = Pos(x, 0, -6) * extrude(make_face(Ellipse(27, 18.5)), amount=8)
        items.append(part(fillet((outer - aperture).edges(), radius=0.5), f'{word}_yellow_oval_rim', YELLOW))
        items.append(part(Pos(x, 0, -2.1) * extrude(make_face(Ellipse(27.4, 18.9)), amount=1.8), f'{word}_plum_sun_lens_blank', PLUM))
        items.append(temple(side, f'{word}_translucent_orange_temple', ORANGE, start_x=71, end_x=79, start_y=7))
        core_sections = []
        for sx, sy, sz in ((74, 6, -15), (77, 3, -60), (81, 0, -101)):
            core_sections.append(Pos(side * sx, sy, sz) * make_face(Polygon((-0.4,-0.5),(0.4,-0.5),(0.4,0.5),(-0.4,0.5), align=None)))
        items.append(part(loft(core_sections), f'{word}_temple_metal_core', GOLD))
        housing = fillet(Box(6, 8.5, 7).edges(), radius=0.8)
        items.append(part(Pos(side * 69.5, 7, -5) * housing, f'{word}_hinge_housing', ORANGE))
        items.append(part(Pos(side * 70, 7, -5) * Rot(90, 0, 0) * Cylinder(1.1, 11), f'{word}_hinge_pin', GOLD))
        tip = fillet(Box(4.7, 7.8, 9).edges(), radius=1.2)
        items.append(part(Pos(side * 77.5, -13, -149) * tip, f'{word}_temple_tip', ORANGE))
        for n, z in enumerate((-22, -33, -44), start=1):
            items.append(part(Pos(side * 74.5, 9, z) * Box(1.1, 5, 2.0), f'{word}_impact_inlay_{n}', RED))
    bridge = fillet(Box(12, 8, 6).edges(), radius=2)
    items.append(part(Pos(0, 6, -2) * bridge, 'oval_bridge', YELLOW))
    export_design('b01-bonk-sun', items, expected_width=168)


if __name__ == '__main__':
    doge_optical()
    bonk_sun()
