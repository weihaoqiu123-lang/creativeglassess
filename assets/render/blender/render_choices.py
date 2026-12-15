"""Render catalog component thumbnails from the website GLB solids."""

from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_platform import area_light, hex_linear, import_module, material


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "apps/web/public/collection/platform/parts"
OUTPUT.mkdir(parents=True, exist_ok=True)
FRONTS = {
    "square": "#393f43", "round": "#553b2d", "btc": "#3a4144",
    "doge": "#b87837", "shib": "#c4482e", "bonk": "#b9741e",
}
TEMPLES = {
    "metal": "#818e92", "acetate": "#a26432", "btc": "#3a4144",
    "doge": "#b87837", "shib": "#c4482e", "bonk": "#f28b16",
}
ACCENTS = {
    "square": "#a9b5ad", "round": "#d1ad7e", "metal": "#434d50",
    "acetate": "#d1ad7e", "btc": "#c39254", "doge": "#ead6ae",
    "shib": "#f1d4b6", "bonk": "#f8d818",
}

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 360
scene.render.resolution_y = 150
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "WEBP"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.quality = 90
scene.render.film_transparent = True
scene.view_settings.view_transform = "AgX"

scene.world.use_nodes = True
background = scene.world.node_tree.nodes["Background"]
background.inputs["Color"].default_value = hex_linear("#899196")
background.inputs["Strength"].default_value = .36
area_light("Key", (.21, .22, .15), 5, (1, .92, .82), "RECTANGLE", .23, .10)
area_light("Edge", (.12, .13, -.22), 3, (.76, .87, 1), "RECTANGLE", .21, .08)
area_light("Front", (-.12, .02, .20), 2, (1, 1, 1), "RECTANGLE", .25, .14)

camera_data = bpy.data.cameras.new("Component view")
camera_data.type = "ORTHO"
camera = bpy.data.objects.new("Component view", camera_data)
bpy.context.collection.objects.link(camera)
scene.camera = camera


def aim_camera(target):
    back = (camera.location - Vector(target)).normalized()
    right = Vector((0, 1, 0)).cross(back).normalized()
    up = back.cross(right)
    camera.rotation_euler = Matrix((right, up, back)).transposed().to_euler()


optical = material("Neutral optical lens", "#e8eded", roughness=.04, transmission=1)
steel = material("Hardware", "#a9afb1", roughness=.26, metallic=.86)
symbol = material("Dark recessed symbol", "#3c2c22", roughness=.33)
rubber = material("Dark matte ear grip", "#252b2d", roughness=.63)

for kind, colors in (("front", FRONTS), ("temples", TEMPLES)):
    for style, color in colors.items():
        parts = import_module(f"{kind}-{style}")
        root_material = material(f"{style} finish", color, roughness=.24,
                                 metallic=.87 if style == "metal" else 0,
                                 transmission=.12 if style in ("acetate", "doge", "shib", "bonk") else 0,
                                 coat=.32)
        accent = material(f"{style} detail", ACCENTS[style], roughness=.26, metallic=.25)
        if kind == "front":
            camera.location = (.025, .038, .28)
            camera_data.ortho_scale = .18
            aim_camera((0, 0, -.003))
        else:
            camera.location = (.27, .053, -.058)
            camera_data.ortho_scale = .173
            aim_camera((.071, -.002, -.082))

        for part in parts:
            name = part.name
            if kind == "temples" and name.startswith("left_"):
                part.hide_render = True
            if "lens_edge_mark" in name:
                part.hide_render = True
            finish = root_material
            if "lens_blank" in name:
                finish = optical
            elif "soft_tip" in name:
                finish = rubber
            elif "coin_symbol" in name:
                finish = symbol
            elif any(label in name for label in ("pin", "tongue", "spring_", "metal_core")):
                finish = steel
            elif any(label in name for label in ("inlay", "coin_cameo", "stripe", "tail_line", "lower_line", "impact_corner")):
                finish = accent
            part.data.materials.clear()
            part.data.materials.append(finish)
            for polygon in part.data.polygons:
                polygon.use_smooth = True

        scene.render.filepath = str(OUTPUT / f"{kind}-{style}.webp")
        bpy.ops.render.render(write_still=True)
        print("RENDERED PART", kind, style)
        for part in parts:
            bpy.data.objects.remove(part, do_unlink=True)
