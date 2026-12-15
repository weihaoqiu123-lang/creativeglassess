"""Export the BTC 200K interaction assets from the finished Blender scene."""

from pathlib import Path
import os
import sys

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TARGET = ROOT / "apps/web/public/models/btc-200k"
sys.path.insert(0, str(HERE))
from render_200k import MODELS, OUTPUT, temple_projector, text_mesh  # noqa: E402
from render_platform import material  # noqa: E402


def is_temple(obj):
    return any(key in obj.name for key in ("_temple_", "temple honeycomb", "temple Bitcoin",
                                            "button_bezel", "release_button", "_ear_tip", "_socket_"))


def export(name, originals):
    if not originals:
        raise ValueError(f"No geometry for {name}")
    bpy.ops.object.select_all(action="DESELECT")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    temporary = []
    for original in originals:
        mesh = bpy.data.meshes.new_from_object(original.evaluated_get(depsgraph))
        copy = bpy.data.objects.new(original.name, mesh)
        bpy.context.scene.collection.objects.link(copy)
        copy.matrix_world = original.matrix_world.copy()
        copy.select_set(True)
        temporary.append((copy, mesh))
    bpy.ops.export_scene.gltf(
        filepath=str(TARGET / f"{name}.glb"), export_format="GLB", use_selection=True,
        export_animations=False, export_yup=False, export_morph=False,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    )
    for obj, mesh in temporary:
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(mesh)


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUTPUT / "btc-200k-product.blend"))
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    meshes = [obj for obj in bpy.context.scene.objects if obj.type in {"MESH", "CURVE"}
              and obj.name not in {"Plane", "Press cue tip", "Press cue shaft"}
              and "button_coil" not in obj.name]
    right = [obj for obj in meshes if obj.name.startswith("right") and is_temple(obj)]
    right_body = next(obj for obj in right if obj.name.startswith("right_temple_wide"))
    temple_projector_on_right = temple_projector(right_body, 1)
    font_file = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "arial.ttf"
    font = bpy.data.fonts.load(str(font_file), check_existing=True)
    genesis = text_mesh("Genesis 21M inlay", "21M", (0, 0), .0034,
                        lambda u, v: temple_projector_on_right(-u - .010, v),
                        font, bpy.data.materials["Champagne bronze lettering"])
    genesis.location.x += .00008
    export("genesis-mark", [genesis])
    if "--genesis-mark" in sys.argv:
        return
    export("shield", [obj for obj in meshes if obj not in right])
    export("signature", right)

    previous = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "temples-slim.glb"))
    slim = [obj for obj in bpy.context.scene.objects if obj not in previous and obj.type == "MESH"
            and obj.name.startswith("right_") and "button_coil" not in obj.name]
    gunmetal = material("Brushed gunmetal", "#686c72", roughness=.32, metallic=.79)
    for obj in slim:
        obj.data.materials.clear()
        if "temple_slim" in obj.name:
            finish = gunmetal
        elif "release_button" in obj.name:
            finish = bpy.data.materials["Satin titanium-tone press pad"]
        else:
            finish = bpy.data.materials["Satin graphite"]
        obj.data.materials.append(finish)
        for face in obj.data.polygons:
            face.use_smooth = True
    export("gunmetal", slim)


if __name__ == "__main__":
    main()
