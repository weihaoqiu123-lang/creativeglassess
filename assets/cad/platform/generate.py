"""Export the platform's independent front and temple CAD/GLB modules.

Run from this directory:
  uv run --no-project --python 3.12 --with build123d==0.13.0 python generate.py
"""

import json
from pathlib import Path

from build123d import Compound, export_gltf, export_step

from catalog import FRONTS, TEMPLES, front_parts, temple_parts

ROOT = Path(__file__).resolve().parents[3]
CAD_OUT = Path(__file__).resolve().parent / "out"
WEB_OUT = ROOT / "apps/web/public/models/platform"
CATALOG_OUT = ROOT / "apps/web/components/studio/platform-catalog.ts"


def export_module(kind: str, style_id: str, parts):
    if not all(item.is_valid for item in parts):
        raise RuntimeError(f"Invalid solid in {kind}/{style_id}")
    solid = Compound(children=parts)
    solid.label = f"CG_M_{kind.upper()}_{style_id.upper()}"
    bounds = solid.bounding_box()
    width = bounds.max.X - bounds.min.X
    depth = bounds.max.Z - bounds.min.Z
    if kind == "front" and not 130 <= width <= 150:
        raise RuntimeError(f"{kind}/{style_id}: front width {width:.1f} mm")
    if kind == "temples" and not 135 <= depth <= 160:
        raise RuntimeError(f"{kind}/{style_id}: temple depth {depth:.1f} mm")
    stem = f"{kind}-{style_id}"
    export_step(solid, str(CAD_OUT / f"{stem}.step"))
    export_gltf(solid, str(WEB_OUT / f"{stem}.glb"), binary=True,
                linear_deflection=0.13, angular_deflection=0.18)
    print(f"{stem}: {len(parts)} parts; {width:.1f} W × {depth:.1f} D mm")


def write_web_catalog():
    def entry(kind, style):
        result = {
            "id": style.id,
            "name": style.name,
            "line": style.line,
            "description": style.description,
            "color": style.main_hex,
            "accent": style.accent_hex,
            "model": f"/models/platform/{kind}-{style.id}.glb",
        }
        if kind == "front":
            version = "v3" if style.id in ("doge", "shib", "bonk") else "v1"
            result["image"] = f"/collection/platform/{style.id}-{version}.webp"
        return result

    front_entries = [entry("front", style) for style in FRONTS.values()]
    temple_entries = [entry("temples", style) for style in TEMPLES.values()]
    CATALOG_OUT.write_text(
        "// Generated from assets/cad/platform/catalog.py. Edit the CAD source.\n"
        "export const platformFronts = " + json.dumps(front_entries, ensure_ascii=False, indent=2) + " as const;\n\n"
        "export const platformTemples = " + json.dumps(temple_entries, ensure_ascii=False, indent=2) + " as const;\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    CAD_OUT.mkdir(parents=True, exist_ok=True)
    WEB_OUT.mkdir(parents=True, exist_ok=True)
    for style_id in FRONTS:
        export_module("front", style_id, front_parts(style_id))
    for style_id in TEMPLES:
        export_module("temples", style_id, temple_parts(style_id))
    write_web_catalog()
