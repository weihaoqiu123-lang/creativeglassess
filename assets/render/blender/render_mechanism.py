"""Same-camera CAD connector proof frames: locked, release, and separated.

The second frame is a kinematic illustration: the spring is pressed down by
1.65 mm. It is not a stress simulation or a tested retention force.
"""

from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_platform import OUTPUT, build_scene, look_at  # noqa: E402


objects = build_scene("metal")
scene = bpy.context.scene
scene.render.resolution_x = 1200
scene.render.resolution_y = 750
scene.cycles.samples = 36
camera = scene.camera
camera.name = "Right connector same-camera macro"
camera.location = (.175, .105, .145)
camera.data.lens = 86
look_at(camera, (.0685, .006, -.014))

temple_parts = [obj for obj in objects if obj.name.startswith("right_") and
                any(word in obj.name for word in ("female_socket", "temple_body", "soft_tip"))]
bump = next(obj for obj in objects if obj.name == "right_spring_bump")
blade = next(obj for obj in objects if obj.name == "right_spring_blade")
assembled = {obj: obj.location.z for obj in temple_parts}
bump_y, blade_y = bump.location.y, blade.location.y

for state, slide_m, press_m in (
    ("locked", 0, 0),
    ("released", -.0035, -.00165),
    ("separated", -.023, 0),
):
    for obj in temple_parts:
        obj.location.z = assembled[obj] + slide_m
    bump.location.y = bump_y + press_m
    blade.location.y = blade_y + press_m * .55
    scene.render.filepath = str(OUTPUT / f"connector-{state}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED CONNECTOR", state, scene.render.filepath)

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "connector-states.blend"))
