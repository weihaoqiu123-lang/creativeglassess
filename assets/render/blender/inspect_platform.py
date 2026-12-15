"""Print imported GLB object names and world bounds for render setup."""

import bpy
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
for path in (
    ROOT / "apps/web/public/models/platform/front-square.glb",
    ROOT / "apps/web/public/models/platform/temples-metal.glb",
):
    bpy.ops.import_scene.gltf(filepath=str(path))

for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    low = tuple(round(min(p[i] for p in points), 4) for i in range(3))
    high = tuple(round(max(p[i] for p in points), 4) for i in range(3))
    print("PART", obj.name, "BOUNDS", low, high)
