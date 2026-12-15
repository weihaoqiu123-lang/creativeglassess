"""D-02 DOGE / SHIBA FORM eyewear design study. Units: millimetres.

The sculpted frame is intentionally different from D-01. This is an editable
concept assembly for supplier discussion, not a production-approved drawing.
Run: uv run --no-project --python 3.12 --with build123d==0.13.0 python generate_d02.py
"""

from pathlib import Path

from build123d import (
    Bezier, Box, Circle, Color, Compound, Cylinder, Plane, Polygon, Pos,
    RectangleRounded, Rot, Wire, extrude, export_gltf, export_step,
    fillet, loft, make_face, mirror,
)

OUT = Path(__file__).resolve().parent
HONEY = Color(0.43, 0.19, 0.055)
IVORY = Color(0.85, 0.75, 0.57)
SILVER = Color(0.65, 0.67, 0.64)
CLEAR = Color(0.84, 0.88, 0.86)
RUBBER = Color(0.29, 0.17, 0.10)

# Seven cubic curves make the RIGHT frame's outer perimeter. The tip at
# (+29,+28) is a restrained, 3 mm Shiba-ear lift from the adjacent brow.
OUTER_CUBICS = [
    [(-30, 8), (-30, 18), (-27, 22), (-14, 22)],
    [(-14, 22), (-1, 22), (14, 25), (23, 25)],
    [(23, 25), (26, 25), (28, 28), (29, 28)],
    [(29, 28), (32, 25), (32, 12), (31, -8)],
    [(31, -8), (30, -20), (23, -23), (15, -24)],
    [(15, -24), (2, -26), (-15, -24), (-23, -21)],
    [(-23, -21), (-31, -17), (-31, -5), (-30, 8)],
]


def named(shape, label, color):
    shape.label = label
    shape.color = color
    return shape


def right_rim():
    edges = [Bezier(*points) for points in OUTER_CUBICS]
    outer = make_face(Wire.combine(edges)[0])
    shell = Pos(36, 0, -4) * extrude(outer, amount=5.5)
    opening = Pos(36, -2, -5) * extrude(RectangleRounded(52, 40, 9), amount=7.5)
    return shell - opening


def right_temple():
    stations = [
        (70, 8, -9, 5.8, 12.0),
        (73, 6, -28, 5.2, 11.0),
        (74, 2, -66, 4.4, 8.7),
        (75, -5, -113, 3.8, 7.2),
        (71, -12, -150, 3.6, 6.5),
    ]
    sections = []
    for x, y, z, thick, tall in stations:
        section = make_face(Polygon(
            (-thick/2, -tall/2), (thick/2, -tall/2),
            (thick/2, tall/2), (-thick/2, tall/2), align=None,
        ))
        sections.append(Pos(x, y, z) * section)
    return fillet(loft(sections).edges(), radius=0.4)


def right_tail_inlay():
    # The 38 mm low-relief insert has an actual curl and a tapered return.
    # It sits just proud of the outward temple face, unlike a separate badge.
    curl = Pos(15, 4, 0) * extrude(Circle(3.5) - Circle(2.2), amount=0.7)
    tail = extrude(make_face(Polygon(
        (16.8, 1.3), (20.5, 2.6), (25, 3.1), (32, 2.7),
        (40, 1.7), (49, 1.2), (47, 0.25), (37, 0.55),
        (29, 1.15), (23, 1.4), (19, 0.25), align=None,
    )), amount=0.7)
    return Pos(75.65, 3.2, -12) * Rot(0, 90, 0) * (curl + tail)


parts = []
for side, label in ((1, "right"), (-1, "left")):
    reflect = (lambda shape: shape) if side == 1 else (lambda shape: mirror(shape, about=Plane.YZ))
    parts.append(named(reflect(right_rim()), f"{label}_sculpted_honey_rim", HONEY))
    lens = Pos(36, -2, -1.7) * extrude(RectangleRounded(52.8, 40.8, 9.4), amount=1.5)
    parts.append(named(reflect(lens), f"{label}_clear_lens_blank", CLEAR))
    parts.append(named(reflect(right_temple()), f"{label}_honey_temple", HONEY))
    parts.append(named(reflect(right_tail_inlay()), f"{label}_shiba_tail_inlay", IVORY))

    # Five interleaved barrel positions show a plausible hinge stack. Leaf
    # dimensions, pin stock and real clearances still need supplier selection.
    housing = Pos(69.8, 6.1, -7) * fillet(Box(5.5, 11, 6).edges(), radius=0.65)
    parts.append(named(reflect(housing), f"{label}_hinge_housing", HONEY))
    for index, y in enumerate((1.9, 4.05, 6.2, 8.35, 10.5)):
        barrel = Pos(69.8, y, -7) * Rot(90, 0, 0) * Cylinder(1.45, 1.95)
        parts.append(named(reflect(barrel), f"{label}_hinge_barrel_{index+1}", SILVER))
    pin = Pos(69.8, 6.2, -7) * Rot(90, 0, 0) * Cylinder(0.65, 12)
    parts.append(named(reflect(pin), f"{label}_hinge_pin", SILVER))

    tip = Pos(71, -12, -150) * fillet(Box(4.6, 7.2, 10).edges(), radius=1.25)
    parts.append(named(reflect(tip), f"{label}_soft_tip", RUBBER))

bridge = Pos(0, 10.5, -1.3) * fillet(Box(18, 7, 5).edges(), radius=1.4)
parts.append(named(bridge, "muzzle_arch_bridge", HONEY))

assembly = Compound(children=parts)
assembly.label = "D02_SHIBA_FORM_CONCEPT"
if not all(shape.is_valid for shape in parts):
    raise RuntimeError("Invalid D-02 BREP")
bb = assembly.bounding_box()
width = bb.max.X - bb.min.X
height = bb.max.Y - bb.min.Y
depth = bb.max.Z - bb.min.Z
if not 140 <= width <= 164 or not 52 <= height <= 57 or not 146 <= depth <= 166:
    raise RuntimeError(f"Unexpected bounds: {width:.1f} × {height:.1f} × {depth:.1f}")
export_step(assembly, str(OUT / "d02-shiba-form.step"))
export_gltf(assembly, str(OUT / "d02-shiba-form.glb"), binary=True,
            linear_deflection=0.18, angular_deflection=0.22)

# The drawing uses the very same cubic control points and lens apertures as
# the solid. It is an industrial-design review sheet, not an optical cut file.
def path_from_cubics(curves):
    first = curves[0][0]
    commands = [f"M {first[0]} {first[1]}"]
    for _, p1, p2, p3 in curves:
        commands.append(f"C {p1[0]} {p1[1]} {p2[0]} {p2[1]} {p3[0]} {p3[1]}")
    return " ".join(commands) + " Z"


outline_path = path_from_cubics(OUTER_CUBICS)
front_right = f'<path d="{outline_path}" transform="translate(36 0)"/>'
front_left = f'<path d="{outline_path}" transform="scale(-1 1) translate(36 0)"/>'
side_stations = [(9, 8, 12), (28, 6, 11), (66, 2, 8.7),
                 (113, -5, 7.2), (150, -12, 6.5)]
upper = [(u, y + h/2) for u, y, h in side_stations]
lower = [(u, y - h/2) for u, y, h in reversed(side_stations)]
side_outline = " ".join(f"{x},{y}" for x, y in upper + lower)
sheet = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000">
<title>D-02 SHIBA FORM industrial design study</title>
<desc>Front and side elevations share the control points and dimensions of d02-shiba-form.step. Lens ghost marking is a sample proposal only.</desc>
<defs>
  <linearGradient id="amber" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#d38a3d"/><stop offset=".45" stop-color="#9f501d"/><stop offset="1" stop-color="#633111"/></linearGradient>
  <linearGradient id="glass" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#e9f4ee" stop-opacity=".8"/><stop offset="1" stop-color="#aebfbb" stop-opacity=".35"/></linearGradient>
  <filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur stdDeviation="8"/></filter>
  <marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5 0 10" fill="none" stroke="#6e6254" stroke-width="1"/></marker>
</defs>
<rect width="1600" height="1000" fill="#e8e3d9"/>
<path d="M0 80H1600M0 602H1600" stroke="#b8ad9e" stroke-width="1"/>
<text x="92" y="54" font-family="Arial,sans-serif" font-size="21" font-weight="700" letter-spacing="4" fill="#1d2222">CRYPTO GLASSES / OBJECT STUDY 02</text>
<text x="92" y="138" font-family="Arial,sans-serif" font-size="66" font-weight="800" fill="#1b1e1e">SHIBA FORM</text>
<text x="96" y="178" font-family="Arial,sans-serif" font-size="18" letter-spacing="3" fill="#8d5532">EAR · CHEEK · TAIL · GHOST</text>
<text x="92" y="232" font-family="Arial,sans-serif" font-size="17" fill="#6e6254">01 / FRONT ELEVATION · 52–20–145 CONCEPT</text>
<g transform="translate(790 380) scale(4 -4)">
  <g fill="#514439" opacity=".14" filter="url(#shadow)" transform="translate(0 -2)">{front_left}{front_right}</g>
  <g fill="url(#amber)" stroke="#713913" stroke-width=".45">{front_left}{front_right}</g>
  <rect x="-62" y="-22" width="52" height="40" rx="9" fill="url(#glass)" stroke="#f4d3a2" stroke-width=".45"/>
  <rect x="10" y="-22" width="52" height="40" rx="9" fill="url(#glass)" stroke="#f4d3a2" stroke-width=".45"/>
  <rect x="-61.6" y="-21.6" width="51.2" height="39.2" rx="8.8" fill="none" stroke="#4f2c1b" stroke-opacity=".6" stroke-width=".4"/>
  <rect x="10.4" y="-21.6" width="51.2" height="39.2" rx="8.8" fill="none" stroke="#4f2c1b" stroke-opacity=".6" stroke-width=".4"/>
  <rect x="-9" y="7" width="18" height="7" rx="3.5" fill="url(#amber)" stroke="#713913" stroke-width=".35"/>
  <g fill="none" stroke="#c79360" stroke-width=".28" opacity=".28">
    <path d="M54 12l1 5 2-2 2 2 1-5q-3-3-6 0zM-54 12l-1 5-2-2-2 2-1-5q3-3 6 0z"/>
  </g>
</g>
<path d="M510 516H1070" stroke="#6e6254" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
<text x="762" y="541" font-family="Arial,sans-serif" font-size="16" fill="#6e6254">~ 136 FRONT / 153.8 OPEN ASSEMBLY</text>
<text x="92" y="644" font-family="Arial,sans-serif" font-size="17" fill="#6e6254">02 / OUTER TEMPLE ELEVATION · LOW-RELIEF TAIL INLAY</text>
<g transform="translate(337 765) scale(4 -4)">
  <polygon points="{side_outline}" fill="url(#amber)" stroke="#713913" stroke-width=".45"/>
  <circle cx="27" cy="7.2" r="3.5" fill="#e7c998" stroke="#9e7049" stroke-width=".25"/>
  <circle cx="27" cy="7.2" r="2.2" fill="url(#amber)"/>
  <path d="M28.8 4.5L32.5 5.8 37 6.3 44 5.9 52 4.9 61 4.4 59 3.45 49 3.75 41 4.35 35 4.6 31 3.45Z" fill="#e7c998" stroke="#9e7049" stroke-width=".25"/>
  <rect x="6.3" y="1" width="5.5" height="11" rx=".7" fill="#a87d4d"/>
</g>
<path d="M372 887H934" stroke="#6e6254" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
<text x="625" y="913" font-family="Arial,sans-serif" font-size="16" fill="#6e6254">145 TEMPLE TARGET</text>
<text x="1090" y="660" font-family="Arial,sans-serif" font-size="17" fill="#6e6254">03 / LENS MARK STUDY</text>
<rect x="1090" y="686" width="380" height="215" rx="8" fill="#d7d2c7" stroke="#b8ad9e"/>
<path d="M1150 800l12-56 21 20q18-12 37 0l22-20 10 56q-51 38-102 0z" fill="none" stroke="#a27250" stroke-opacity=".32" stroke-width="2"/>
<text x="1270" y="766" font-family="Arial,sans-serif" font-size="15" fill="#514439">OUTER UPPER CORNER ONLY</text>
<text x="1270" y="791" font-family="Arial,sans-serif" font-size="15" fill="#514439">PLAIN + MARKED SAMPLES</text>
<text x="1270" y="816" font-family="Arial,sans-serif" font-size="15" fill="#514439">VISION TEST REQUIRED</text>
<text x="96" y="972" font-family="Arial,sans-serif" font-size="15" fill="#72685d">PARAMETRIC CONCEPT / NOT TOOLING RELEASE · mm · IMAGE AND STEP FROM SAME SILHOUETTE</text>
</svg>'''
(OUT / "d02-shiba-design-sheet.svg").write_text(sheet, encoding="utf-8")

# Two matched lens proofs share the 52 x 40 mm boxing outline. The marked
# version keeps the art in a 9 x 8 mm peripheral zone. The grey contour is a
# position proposal, not a specified coating process or a visibility claim.
lens_proof = '''<svg xmlns="http://www.w3.org/2000/svg" width="1300" height="560" viewBox="0 0 1300 560">
<title>D-02 lens sample comparison</title>
<desc>Plain and peripheral Shiba ghost-mark concepts at identical 52 by 40 millimetre lens geometry.</desc>
<defs>
  <linearGradient id="lens" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#eef3ee"/><stop offset="1" stop-color="#b9cbc4"/></linearGradient>
  <linearGradient id="ghost" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#bf9e65" stop-opacity=".22"/><stop offset="1" stop-color="#e7cf95" stop-opacity=".07"/></linearGradient>
  <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#a9a69d" stroke-opacity=".24"/></pattern>
</defs>
<rect width="1300" height="560" fill="#e8e3d9"/>
<rect x="32" y="32" width="1236" height="496" fill="url(#grid)" stroke="#bab1a3"/>
<text x="68" y="82" font-family="Arial,sans-serif" font-size="17" letter-spacing="4" font-weight="700" fill="#2c2b28">D-02 / MATCHED LENS PROOFS</text>
<text x="68" y="116" font-family="Arial,sans-serif" font-size="13" fill="#776b5d">SAME BASE LENS · SAME TINT · SAME COATING · ONLY THE MOTIF CHANGES</text>
<g transform="translate(92 156)">
  <rect width="520" height="400" rx="90" fill="url(#lens)" stroke="#7b735f" stroke-width="2"/>
  <path d="M130 28Q260 85 430 26" stroke="#fff" stroke-opacity=".45" stroke-width="14" fill="none"/>
  <rect x="110" y="80" width="300" height="240" fill="none" stroke="#74817d" stroke-dasharray="7 9" stroke-opacity=".42"/>
</g>
<g transform="translate(690 156)">
  <rect width="520" height="400" rx="90" fill="url(#lens)" stroke="#7b735f" stroke-width="2"/>
  <path d="M130 28Q260 85 430 26" stroke="#fff" stroke-opacity=".45" stroke-width="14" fill="none"/>
  <rect x="110" y="80" width="300" height="240" fill="none" stroke="#74817d" stroke-dasharray="7 9" stroke-opacity=".42"/>
  <g transform="translate(405 27)">
    <path d="M0 49L8 11L27 28Q45 18 63 28L82 11L90 49Q70 71 45 74Q18 70 0 49Z" fill="url(#ghost)" stroke="#9b7855" stroke-opacity=".3" stroke-width="2.2"/>
    <path d="M18 47q12 7 26 4 15 4 29-5M33 59q11 8 24 0" fill="none" stroke="#9b7855" stroke-opacity=".21" stroke-width="2" stroke-linecap="round"/>
  </g>
</g>
<text x="92" y="144" font-family="Arial,sans-serif" font-size="14" font-weight="700" fill="#463727">A / PLAIN</text>
<text x="690" y="144" font-family="Arial,sans-serif" font-size="14" font-weight="700" fill="#463727">B / PERIPHERAL GHOST MARK</text>
<text x="562" y="546" font-family="Arial,sans-serif" font-size="12" fill="#776b5d">ART POSITION ONLY · NOT A TRANSMITTANCE OR WEAR TEST</text>
</svg>'''
(OUT / "d02-shiba-lens-proofs.svg").write_text(lens_proof, encoding="utf-8")
print(f"D-02: {len(parts)} parts, {width:.1f} × {height:.1f} × {depth:.1f} mm")
