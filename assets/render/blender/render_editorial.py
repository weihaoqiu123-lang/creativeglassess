"""Render the collection in one studio setup using the configurator's meshes."""

import json
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_platform import area_light, hex_linear, import_module, look_at, material, ROOT


FINISHES = json.loads((ROOT / "apps/web/components/studio/platform-finishes.json").read_text())
TEMPLES = {"square": "metal", "round": "acetate", "btc": "btc", "doge": "doge",
           "shib": "shib", "bonk": "bonk"}
OUTPUT = Path(__file__).resolve().parent / "out/editorial"


def configure_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.transmission_bounces = 6
    cycles = bpy.context.preferences.addons["cycles"].preferences
    try:
        cycles.compute_device_type = "OPTIX"
        cycles.refresh_devices()
        for device in cycles.devices:
            device.use = device.type == "OPTIX"
        if any(device.use for device in cycles.devices):
            scene.cycles.device = "GPU"
    except (RuntimeError, TypeError):
        pass

    scene.render.resolution_x = 1120
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = hex_linear("#c2bab0")
    background.inputs["Strength"].default_value = .42

    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, .05, -.026))
    floor = bpy.context.object
    floor.name = "Warm plaster"
    floor.data.materials.append(material(floor.name, "#a69d90", roughness=.88))
    area_light("Key softbox", (-.18, -.21, .30), 3.8, (1, .94, .90), "RECTANGLE", .40, .27)
    area_light("Rear strip", (.20, .18, .15), 2.5, (1, .94, .86), "RECTANGLE", .30, .09)
    area_light("Front fill", (.12, -.26, .16), 1.2, (.93, .96, 1), "RECTANGLE", .31, .23)
    for name in ("Key softbox", "Rear strip", "Front fill"):
        look_at(bpy.data.objects[name], (0, .055, -.003))

    camera_data = bpy.data.cameras.new("Collection camera")
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = (.148, -.274, .103)
    camera.data.lens = 62
    look_at(camera, (0, .064, -.007))
    scene.camera = camera
    return scene


def finish_module(objects, finish, metal_arm=False):
    body = material("Solid color acetate", finish["body"], roughness=.33, coat=.12)
    body.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .25
    lens = material("Uniform tinted lens", finish["lens"], roughness=.034,
                    transmission=.98, coat=.12)
    steel = material("Satin steel", "#90928f", roughness=.33, metallic=.83)
    tip = material("Ear tip", "#282726", roughness=.43)
    accent = material("Inlay", finish["accent"], roughness=.34, metallic=.45)
    for item in objects:
        name = item.name
        if "lens_edge_mark" in name or "metal_core" in name:
            item.hide_render = True
        if "lens_blank" in name:
            surface = lens
        elif "soft_tip" in name or "spring" in name:
            surface = tip
        elif "pin" in name or "tongue" in name or (metal_arm and "temple_body" in name):
            surface = steel
        elif any(token in name for token in ("inlay", "emblem", "coin_")):
            surface = accent
        else:
            surface = body
        item.data.materials.clear()
        item.data.materials.append(surface)


def render_collection():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    scene = configure_scene()
    for style, finish in FINISHES.items():
        front = import_module(f"front-{style}")
        arms = import_module(f"temples-{TEMPLES[style]}")
        upright = Matrix.Rotation(radians(90), 4, "X")
        world = [(item, upright @ item.matrix_world) for item in front + arms]
        for item, transform in world:
            item.matrix_world = transform
        finish_module(front, finish)
        finish_module(arms, finish, metal_arm=style == "square")
        scene.render.filepath = str(OUTPUT / f"{style}.png")
        bpy.ops.render.render(write_still=True)
        for item in front + arms:
            bpy.data.objects.remove(item, do_unlink=True)


if __name__ == "__main__":
    render_collection()
