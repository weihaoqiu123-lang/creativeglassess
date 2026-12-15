"""Render a silent eight-second silver-to-BTC exchange from the platform CAD."""

from pathlib import Path
import os
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_platform import OUTPUT, build_scene, import_module, look_at, set_materials


objects = build_scene("metal")
scene = bpy.context.scene
wide = scene.camera
wide.name = "Whole product"

close = bpy.data.objects.new("Quick release", wide.data.copy())
bpy.context.collection.objects.link(close)
close.location = (.175, .105, .145)
close.data.lens = 86
look_at(close, (.0685, .006, -.014))

old_pair = [part for part in objects if any(
    label in part.name for label in ("female_socket", "temple_body", "soft_tip")
)]
new_pair = import_module("temples-btc")
set_materials(new_pair, "btc")


def key_slide(parts, position):
    assembled = {part: part.location.z for part in parts}
    for frame, z in position:
        for part in parts:
            part.location.z = assembled[part] + z
            part.keyframe_insert(data_path="location", index=2, frame=frame)


def key_visibility(parts, frame, visible):
    for part in parts:
        part.hide_render = not visible
        part.keyframe_insert(data_path="hide_render", frame=frame)


key_slide(old_pair, [(1, 0), (38, 0), (57, -.023), (60, -.023)])
key_visibility(old_pair, 1, True)
key_visibility(old_pair, 61, False)
key_slide(new_pair, [(1, -.023), (68, -.023), (87, 0), (120, 0)])
key_visibility(new_pair, 1, False)
key_visibility(new_pair, 65, True)

for part in objects:
    if "spring_bump" not in part.name and "spring_blade" not in part.name:
        continue
    rest = part.location.y
    deflection = -.00165 if "bump" in part.name else -.0009
    for frame, press in [(1, 0), (32, 0), (37, 1), (44, 1), (48, 0),
                         (78, 0), (82, 1), (86, 1), (89, 0)]:
        part.location.y = rest + deflection * press
        part.keyframe_insert(data_path="location", index=1, frame=frame)

for frame, camera in [(1, wide), (31, close), (91, wide)]:
    marker = scene.timeline_markers.new(camera.name, frame=frame)
    marker.camera = camera

scene.render.fps = 15
scene.frame_start = 1
scene.frame_end = 120
scene.frame_set(1)
scene.render.resolution_x = 720
scene.render.resolution_y = 450
scene.cycles.samples = 14
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.filepath = str(OUTPUT / "silver-to-btc")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "silver-to-btc.blend"))
if os.environ.get("CG_RENDER_FILM") == "1":
    bpy.ops.render.render(animation=True)
