"""Render three interchangeable temple looks from the exact platform GLBs.

Run with Blender 4.5 LTS from the repository root:
  blender --background --factory-startup --python assets/render/blender/render_platform.py

This creates editable .blend files and same-camera product stills. It does not
claim a manufactured sample or validate optical performance.
"""

from math import radians
import os
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[3]
MODELS = ROOT / "apps/web/public/models/platform"
OUTPUT = ROOT / "assets/render/blender/out"
OUTPUT.mkdir(parents=True, exist_ok=True)
DRAFT = os.environ.get("CG_RENDER_DRAFT") == "1"
STYLES = tuple(os.environ.get("CG_RENDER_STYLES", "metal,acetate,btc").split(","))


def hex_linear(value):
    rgb = [int(value[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb) + (1,)


def material(name, color, *, roughness=.24, metallic=0, transmission=0, coat=0, noise=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_linear(color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Transmission Weight"].default_value = transmission
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = .10
    if noise:
        tex = mat.node_tree.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 170
        tex.inputs["Detail"].default_value = 2
        tex.inputs["Roughness"].default_value = .72
        mapping = mat.node_tree.nodes.new("ShaderNodeMapRange")
        mapping.inputs["From Min"].default_value = .1
        mapping.inputs["From Max"].default_value = .9
        mapping.inputs["To Min"].default_value = roughness - .035
        mapping.inputs["To Max"].default_value = roughness + .045
        mat.node_tree.links.new(tex.outputs["Fac"], mapping.inputs["Value"])
        mat.node_tree.links.new(mapping.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def look_at(obj, point):
    direction = Vector(point) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def area_light(name, location, power, color, shape, size, size_y=None):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = shape
    data.size = size
    if size_y is not None:
        data.size_y = size_y
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    look_at(obj, (0, -.003, -.055))


def import_module(stem):
    existing = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / f"{stem}.glb"))
    return [obj for obj in bpy.context.scene.objects if obj not in existing and obj.type == "MESH"]


def set_materials(objects, style):
    smoke = material("Smoke acetate | polished edge", "#253037", roughness=.19,
                     transmission=.035, coat=.42, noise=True)
    silver = material("Fine brushed silver", "#aab6b7", roughness=.29, metallic=.93, noise=True)
    amber = material("Tea amber acetate | optical depth", "#9b6034", roughness=.18,
                     transmission=.48, coat=.75, noise=True)
    graphite = material("Graphite acetate | satin", "#252b2e", roughness=.25,
                        transmission=.08, coat=.38, noise=True)
    copper = material("Dark bronze inlay", "#866044", roughness=.26, metallic=.78)
    spring = material("Spring steel", "#555f62", roughness=.27, metallic=.82)
    tip = material("Soft tip", "#33393c", roughness=.47)
    lens = material("Clear coated optical lens", "#f6fbf9", roughness=.025,
                    transmission=.96, coat=.22)
    for obj in objects:
        name = obj.name
        if "lens_blank" in name:
            target = lens
        elif "spring" in name or "flat_tongue" in name or "hinge_pin" in name or "metal_core" in name:
            target = spring if "spring" in name else silver
        elif "soft_tip" in name:
            target = tip
        elif "inlay" in name or "coin_" in name or "double_brow" in name:
            target = copper
        elif name.startswith("left_") or name.startswith("right_"):
            target = smoke if "temple" not in name and "socket" not in name else (
                silver if style == "metal" else amber if style == "acetate" else graphite
            )
        else:
            target = smoke
        obj.data.materials.clear()
        obj.data.materials.append(target)
        for polygon in obj.data.polygons:
            polygon.use_smooth = True


def build_scene(style):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    objects = import_module("front-square") + import_module(f"temples-{style}")
    set_materials(objects, style)

    stone = material("Warm graphite stone", "#131b20", roughness=.88, noise=True)
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, -.026, -.025), rotation=(radians(-90), 0, 0))
    floor = bpy.context.object
    floor.name = "Matte graphite studio floor"
    floor.data.materials.append(stone)

    world = bpy.context.scene.world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = hex_linear("#3d525a")
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .14

    area_light("Large silk key", (.02, .27, .20), 3.8, (1.0, .94, .85), "RECTANGLE", .36, .23)
    area_light("Long temple strip", (.29, .14, -.11), 2.5, (.65, .83, 1.0), "RECTANGLE", .38, .07)
    area_light("Soft rim", (-.20, .17, -.20), 2.6, (1.0, .70, .43), "RECTANGLE", .30, .10)
    area_light("Front bounce", (-.14, .06, .28), 1.5, (1.0, 1.0, 1.0), "RECTANGLE", .26, .18)

    camera_data = bpy.data.cameras.new("Same-camera 3/4 product view")
    camera = bpy.data.objects.new("Same-camera 3/4 product view", camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = (.105, .135, .28)
    camera.data.lens = 47
    camera.data.sensor_width = 36
    look_at(camera, (0, -.004, -.054))
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12 if DRAFT else 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 720 if DRAFT else 1440
    scene.render.resolution_y = 450 if DRAFT else 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    return objects


if __name__ == "__main__":
    for temple_style in STYLES:
        build_scene(temple_style)
        if not DRAFT:
            bpy.context.preferences.filepaths.save_version = 0
            blend_path = OUTPUT / f"smoke-{temple_style}-master.blend"
            bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        suffix = "-draft" if DRAFT else ""
        bpy.context.scene.render.filepath = str(OUTPUT / f"smoke-{temple_style}-master{suffix}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", temple_style, bpy.context.scene.render.filepath)
