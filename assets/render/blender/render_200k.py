"""Studio and connector views from the BTC 200K CAD exports.

Run in Blender 4.5 from the repository root. Set CG_200K_FILM=1 to render the
motion preview in addition to saving the editable scene.
"""

from math import cos, radians, sin, sqrt
from pathlib import Path
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODELS = ROOT / "assets/cad/x01/out/btc-200k-button"
OUTPUT = HERE / "out" / "btc-200k-product-en"
MOTION_OFFSET = 75
sys.path.insert(0, str(HERE))
from render_platform import area_light, hex_linear, material  # noqa: E402


def import_parts(stem):
    previous = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / f"{stem}.glb"))
    return [obj for obj in bpy.context.scene.objects if obj not in previous and obj.type == "MESH"]


def assign(obj, surface):
    obj.data.materials.clear()
    obj.data.materials.append(surface)
    for face in obj.data.polygons:
        face.use_smooth = True


def anchor(name, children=(), location=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.parent = parent
    bpy.context.view_layer.update()
    for child in children:
        transform = child.matrix_world.copy()
        child.parent = obj
        child.matrix_world = transform
    return obj


def camera(name, location, target, lens):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    data.lens = lens
    data.clip_start = .003
    forward = (Vector(target) - obj.location).normalized()
    right = forward.cross(Vector((0, 1, 0))).normalized()
    up = right.cross(forward)
    obj.rotation_euler = Matrix((right, up, -forward)).transposed().to_euler()
    return obj


def text_mesh(name, value, center, height, project, font, surface):
    data = bpy.data.curves.new(name, "FONT")
    data.body = value
    data.font = font
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    text = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(text)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(text.evaluated_get(depsgraph))
    bpy.data.objects.remove(text, do_unlink=True)
    ymin = min(vertex.co.y for vertex in mesh.vertices)
    ymax = max(vertex.co.y for vertex in mesh.vertices)
    scale = height / (ymax - ymin)
    for vertex in mesh.vertices:
        vertex.co = project(center[0] + vertex.co.x * scale,
                            center[1] + (vertex.co.y - (ymin + ymax) / 2) * scale)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    assign(obj, surface)
    return obj


def lattice(name, width, height, radius, project, is_inside, materials):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 1
    data.bevel_depth = radius * .048
    data.bevel_resolution = 1
    for surface in materials:
        data.materials.append(surface)
    edges = set()
    columns = int(width / (1.5 * radius)) + 2
    rows = int(height / (sqrt(3) * radius)) + 2
    for col in range(-columns // 2, columns // 2 + 1):
        for row in range(-rows // 2, rows // 2 + 1):
            center_x = 1.5 * radius * col
            center_y = sqrt(3) * radius * (row + .5 * (col % 2))
            points = [(center_x + radius * cos(radians(60 * i)),
                       center_y + radius * sin(radians(60 * i))) for i in range(6)]
            for index, start in enumerate(points):
                finish = points[(index + 1) % 6]
                if not (is_inside(*start) and is_inside(*finish)):
                    continue
                key = tuple(sorted((tuple(round(v, 7) for v in start), tuple(round(v, 7) for v in finish))))
                if key in edges:
                    continue
                edges.add(key)
                segment = data.splines.new("POLY")
                segment.points.add(2)
                mid = ((start[0] + finish[0]) / 2, (start[1] + finish[1]) / 2)
                for point, coord in zip(segment.points, (start, mid, finish)):
                    point.co = (*project(*coord), 1)
                segment.material_index = int((col * 3 + row + index) % 4 == 0)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def brow_point(x, y):
    return Vector((x, y, -.162 + sqrt(.164112 ** 2 - x ** 2)))


def temple_projector(body, side):
    transform = body.matrix_world.copy()
    inverse = transform.inverted()
    direction = inverse.to_3x3() @ Vector((-side, 0, 0))

    def point(u, v):
        z = -.061 + u
        y = .0178 + v
        origin = inverse @ Vector((side * .100, y, z))
        hit, local, _, _ = body.ray_cast(origin, direction)
        if not hit:
            raise RuntimeError(f"Temples surface could not be projected at y={y:.4f}, z={z:.4f}")
        return (transform @ local) + Vector((side * .000045, 0, 0))

    return point


def add_trim(wide, surfaces):
    font_root = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    font = bpy.data.fonts.load(str(font_root / "arial.ttf"), check_existing=True)
    for side, label, mark in ((-1, "left", "BTC"), (1, "right", "200K")):
        center = .055 * side
        text_mesh(f"{label} brow {mark}", mark, (center, .02125), .00152,
                  brow_point, font, surfaces["letter"])
        lattice(f"{label} brow honeycomb", .020, .003, .00062,
                lambda u, v: brow_point(center + u, .02125 + v),
                lambda u, v: .0038 < abs(u) < .0097 and abs(v) < .00119,
                (surfaces["warm"], surfaces["faint"]))

        temple = next(part for part in wide if part.name.startswith(f"{label}_temple_wide"))
        point = temple_projector(temple, side)
        badge = text_mesh(f"{label} temple Bitcoin inlay", "₿", (-side * .018, -.00015), .0042,
                          lambda u, v: point(-u * side, v), font, surfaces["letter"])
        texture = lattice(f"{label} temple honeycomb", .038, .010, .00165,
                          lambda u, v: point(u - .006, v),
                          lambda u, v: -.016 + .55 * v < u < .018 and abs(v) < .00385,
                          (surfaces["faint"], surfaces["warm"]))
        wide.extend([badge, texture])


def visibility(parts, frame, visible):
    for part in parts:
        part.hide_render = not visible
        part.keyframe_insert(data_path="hide_render", frame=frame)


def slide(group, values):
    for frame, gap in values:
        group.location.z = -.001 * gap
        group.keyframe_insert(data_path="location", index=2, frame=frame)


def vertical(group, values):
    for frame, height in values:
        group.location.y = .001 * height
        group.keyframe_insert(data_path="location", index=1, frame=frame)


def animate_latch(front, label, values, travel):
    bump = next(part for part in front if part.name.startswith(f"{label}_spring_bump"))
    blade = next(part for part in front if part.name.startswith(f"{label}_spring_blade"))
    button = anchor(f"{label} button vertical travel", (bump,))
    blade.shape_key_add(name="Rest")
    flex = blade.shape_key_add(name="Flex about fixed end")
    world = blade.matrix_world.copy()
    inverse = world.inverted()
    for vertex in flex.data:
        position = world @ vertex.co
        span = min(1, max(0, (-.0278 - position.z) / .00235))
        position.y -= travel * .001 * span ** 2
        vertex.co = inverse @ position
    for frame, depth in values:
        button.location.y = -.001 * depth
        button.keyframe_insert(data_path="location", index=1, frame=frame)
        flex.value = depth / travel
        flex.keyframe_insert(data_path="value", frame=frame)


def animate(front, wide):
    motion = json.loads((MODELS / "latch-motion.json").read_text(encoding="utf-8"))
    travel = motion["release_travel_mm"]
    label = "right"
    temple_parts = [part for part in wide if part.name.startswith(label)]
    temple = anchor("Right original BTC temple", temple_parts)
    plunger, bezel, coils = button_rig(temple_parts, temple, label, motion)
    withdrawal = [(
        63 + MOTION_OFFSET + (gap * 7 / 1.5 if gap <= 1.5 else 7 + (gap - 1.5) * 7 / 4.3),
        gap, button_depth, latch_depth,
    ) for gap, button_depth, latch_depth in motion["withdrawal_mm"]]
    press_start = 54 + MOTION_OFFSET
    press_end = 62 + MOTION_OFFSET
    button_keys = [(90, 0), (press_start, 0), (press_end, travel)]
    button_keys.extend((frame, depth) for frame, _, depth, _ in withdrawal)
    assembly = [(1, 0), (28, 0), (29, 12), (49, 12), (63, 0)]
    vertical(plunger, assembly + [(frame, -depth) for frame, depth in button_keys])
    vertical(bezel, [(1, 0), (28, 0), (29, 18), (64, 18), (83, 0)])
    for seat, coil in coils:
        vertical(seat, [(1, 0), (28, 0), (29, 6), (38, 6), (49, 0)])
        for frame, depth in [(1, 0), *button_keys]:
            coil.scale.y = 1 - .001 * depth / motion["coil_height_m"]
            coil.keyframe_insert(data_path="scale", index=1, frame=frame)

    # The same object remains on screen during the turnaround and reassembly.
    insertion = [(148 + MOTION_OFFSET + 20 * (1 - gap / 8.3), gap, depth)
                 for gap, depth in motion["insertion_mm"]]
    slide(temple, [(1, 0), *((frame, gap) for frame, gap, _, _ in withdrawal),
                   (94 + MOTION_OFFSET, 24), (122 + MOTION_OFFSET, 24),
                   *((frame, gap) for frame, gap, _ in insertion)])
    latch_keys = [(1, 0), (press_start, 0), (press_end, travel)]
    latch_keys.extend((frame, depth) for frame, _, _, depth in withdrawal)
    animate_latch(front, label, latch_keys + [(frame, depth) for frame, _, depth in insertion], travel)

    # Keep the insertion depth in step with the cam values near first contact.
    for action in bpy.data.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "CONSTANT" if curve.data_path == "hide_render" else "LINEAR"


def button_rig(parts, parent, label, motion):
    button = next(part for part in parts if "release_button" in part.name)
    bezel = next(part for part in parts if "button_bezel" in part.name)
    button_group = anchor(f"{label} user press pad", (button,), parent=parent)
    bezel_group = anchor(f"{label} captured bezel", (bezel,), parent=parent)
    coils = []
    for part in parts:
        if "button_coil" in part.name:
            seat = anchor(f"assembly {part.name}", parent=parent)
            compression = anchor(f"compression {part.name}", (part,),
                                 location=(0, motion["coil_base_m"], 0), parent=seat)
            coils.append((seat, compression))
    return button_group, bezel_group, coils


def add_press_arrow(surface):
    x, z = .073, -.030
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=.00097, radius2=0, depth=.00185,
                                    location=(x, .0268, z), rotation=(radians(90), 0, 0))
    tip = bpy.context.object
    tip.name = "Press cue tip"
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.00030, depth=.0026,
                                        location=(x, .02881, z), rotation=(radians(90), 0, 0))
    shaft = bpy.context.object
    shaft.name = "Press cue shaft"
    for obj in (tip, shaft):
        assign(obj, surface)
    group = anchor("Finger press direction", (tip, shaft))
    vertical(group, [(1, 1), (54 + MOTION_OFFSET, 1), (62 + MOTION_OFFSET, -.6)])
    visibility((tip, shaft), 1, False)
    visibility((tip, shaft), 51 + MOTION_OFFSET, True)
    visibility((tip, shaft), 66 + MOTION_OFFSET, False)


def configure_scene():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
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
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"
    scene.render.fps = 15
    scene.frame_end = 210 + MOTION_OFFSET
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = scene.world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = hex_linear("#82796d")
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .24

    floor = material("Warm studio surface", "#8c7e72", roughness=.74, noise=True)
    bpy.ops.mesh.primitive_plane_add(size=100, location=(0, -.026, -.05), rotation=(radians(-90), 0, 0))
    assign(bpy.context.object, floor)
    area_light("Broad warm key", (-.15, .27, .21), 7, (1, .94, .86), "RECTANGLE", .38, .23)
    area_light("Right texture light", (.28, .145, -.10), 3.5, (1, .89, .76), "RECTANGLE", .28, .095)
    area_light("Frontal silk", (.03, .11, .25), 2.5, (1, .97, .91), "RECTANGLE", .25, .14)
    area_light("Back fill", (-.15, .16, -.18), 3, (.94, .96, 1), "RECTANGLE", .30, .12)
    return scene


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = configure_scene()
    surfaces = {
        "graphite": material("Satin graphite", "#1c1d20", roughness=.35, coat=.02, noise=True),
        "shield": material("Neutral smoke shield", "#75777a", roughness=.055, transmission=.96, coat=.015),
        "hardware": material("Brushed dark steel", "#777578", roughness=.28, metallic=.78),
        "spring": material("Blued spring steel", "#56595f", roughness=.25, metallic=.74),
        "pad": material("Soft graphite", "#1d1e20", roughness=.5),
        "insert": material("Recessed graphite inlay", "#161617", roughness=.35),
        "button": material("Satin titanium-tone press pad", "#505156", roughness=.34, metallic=.64),
        "cue": material("Warm direction marker", "#c3833e", roughness=.36),
        "letter": material("Champagne bronze lettering", "#c19a62", roughness=.36, metallic=.68),
        "warm": material("Subdued bronze mesh", "#775737", roughness=.4, metallic=.45),
        "faint": material("Dark amber mesh", "#534033", roughness=.46, metallic=.32),
    }
    surfaces["graphite"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .16
    lens_nodes = surfaces["shield"].node_tree
    absorption = lens_nodes.nodes.new("ShaderNodeVolumeAbsorption")
    absorption.inputs["Color"].default_value = hex_linear("#50545a")
    absorption.inputs["Density"].default_value = 285
    lens_nodes.links.new(absorption.outputs["Volume"], lens_nodes.nodes["Material Output"].inputs["Volume"])
    front, wide = (import_parts(stem) for stem in ("front", "temples-wide"))
    for obj in front + wide:
        name = obj.name
        if "lens" in name:
            finish = "shield"
        elif "brow_insert" in name:
            finish = "insert"
        elif "release_button" in name:
            finish = "button"
        elif "pin" in name or "tongue" in name or "button_coil" in name:
            finish = "hardware"
        elif "spring" in name:
            finish = "spring"
        elif "pad" in name or "tip" in name:
            finish = "pad"
        else:
            finish = "graphite"
        assign(obj, surfaces[finish])
    bpy.context.view_layer.update()
    add_trim(wide, surfaces)
    bpy.context.view_layer.update()
    animate(front, wide)
    add_press_arrow(surfaces["cue"])

    wide_camera = camera("Studio three-quarter", (.187, .064, .236), (.003, .001, -.050), 55)
    macro_camera = camera("Right-side fixed macro", (.156, .103, .018), (.0715, .018, -.039), 87)
    assembly_camera = camera("Button cap assembly", (.151, .118, .026), (.073, .030, -.034), 70)
    for frame, point_of_view in [(1, wide_camera), (29, assembly_camera),
                                 (100, macro_camera), (185 + MOTION_OFFSET, wide_camera)]:
        scene.timeline_markers.new(point_of_view.name, frame=frame).camera = point_of_view
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "btc-200k-product.blend"))

    if os.environ.get("CG_200K_FILM") == "1":
        scene.render.resolution_percentage = 75
        scene.render.use_persistent_data = True
        scene.cycles.samples = 9
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.filepath = str(OUTPUT / "btc-200k-product-")
        bpy.ops.render.render(animation=True)
        return

    for label, frame in [("hero-opening", 1), ("macro-separated", 103 + MOTION_OFFSET),
                         ("macro-reassembled", 180 + MOTION_OFFSET), ("hero-closing", 280)]:
        scene.frame_set(frame)
        scene.render.filepath = str(OUTPUT / f"{label}.png")
        bpy.ops.render.render(write_still=True)
        print(f"BTC 200K: rendered {label}")


if __name__ == "__main__":
    main()
