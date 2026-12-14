"""B00: non-destructive Blender local pipeline smoke test."""
from pathlib import Path
from datetime import datetime, timezone
import json
import math
import bpy
from mathutils import Vector

def repo_root():
    candidates = []
    space = getattr(bpy.context, "space_data", None)
    text = getattr(space, "text", None)
    if text and text.filepath:
        candidates.append(Path(bpy.path.abspath(text.filepath)).resolve())
    if "__file__" in globals():
        candidates.append(Path(__file__).resolve())
    candidates.append(Path.cwd())
    for candidate in candidates:
        for directory in (candidate, *candidate.parents):
            if (directory / "scripts" / "b00_smoke.py").is_file():
                return directory
    raise RuntimeError("Open the saved scripts/b00_smoke.py from the cloned repository.")

def link(scene, name, data):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    return obj

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def main():
    root = repo_root()
    if bpy.app.version < (4, 2, 0):
        raise RuntimeError("Blender 4.2 or newer required")
    output = root / "renders" / "B00" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output.mkdir(parents=True, exist_ok=False)
    scene = bpy.data.scenes.new("B00_Workspace")
    # EEVEE identifier differs across Blender releases.
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except (TypeError, ValueError):
            continue
    else:
        raise RuntimeError("No supported EEVEE render engine found.")
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.fps_base = 1.0
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.filepath = str(output / "preview.png")
    scene.world = bpy.data.worlds.new("B00_World")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.08, 0.08, 0.08, 1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4
    mesh = bpy.data.meshes.new("B00_Cube_Mesh")
    mesh.from_pydata(
        [(-1,-1,-1), (1,-1,-1), (1,1,-1), (-1,1,-1), (-1,-1,1), (1,-1,1), (1,1,1), (-1,1,1)],
        [], [(3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)])
    mesh.update()
    cube = link(scene, "B00_Test_Cube", mesh)
    cube.rotation_euler = tuple(math.radians(a) for a in (15, 20, 10))
    bevel = cube.modifiers.new("Edge highlight", "BEVEL")
    bevel.width = 0.06
    bevel.segments = 3
    mat = bpy.data.materials.new("B00_Blue")
    mat.diffuse_color = (0.04, 0.22, 0.8, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = 0.35
    cube.data.materials.append(mat)
    camera = link(scene, "B00_Camera", bpy.data.cameras.new("B00_Camera"))
    camera.location = (5, -8, 5)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 6
    aim(camera, (0, 0, 0))
    scene.camera = camera
    for name, pos, energy, size in [
        ("Key", (4,-4,6), 850, 4), ("Fill", (-4,-2,2), 350, 5), ("Rim", (0,4,5), 650, 3)]:
        data = bpy.data.lights.new("B00_" + name, "AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        light = link(scene, data.name, data)
        light.location = pos
        aim(light, (0,0,0))
    refs = sorted((root / "assets").rglob("A01_Huss.png"))
    reference_loaded = len(refs) == 1
    if reference_loaded:
        image = bpy.data.images.load(str(refs[0]), check_existing=True)
        image.pack()
        ref = link(scene, "REF_Huss_Approved", None)
        ref.empty_display_type = "IMAGE"
        ref.data = image
        ref.empty_display_size = 3.5
        ref.location = (3.5, 0, 0)
        ref.rotation_euler = (math.pi / 2, 0, 0)
        ref.hide_render = True
    if bpy.context.window:
        bpy.context.window.scene = scene
    bpy.ops.render.render(scene=scene.name, write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "workspace.blend"), copy=True)
    report = {"blender_version": bpy.app.version_string,
              "reference_loaded": reference_loaded, "reference_matches": len(refs),
              "resolution": [540,960], "fps": 30,
              "render_engine": scene.render.engine,
              "preview_created": (output / "preview.png").is_file(),
              "project_created": (output / "workspace.blend").is_file(),
              "visual_approval": "pending"}
    (output / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("B00 output:", output)
    print(json.dumps(report, indent=2))
    if not reference_loaded:
        print("B00 incomplete: extract exactly one A01_Huss.png under assets/ and rerun.")

if __name__ == "__main__":
    main()
