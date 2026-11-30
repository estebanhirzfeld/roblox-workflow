"""make_prop.py: headless Blender prop generator for Roblox (1 Blender unit == 1 stud).

Run:  blender -b --python make_prop.py -- --name Crate --size 4 3 4 --bevel 0.15 --max-tris 300 --out out/
Writes <out>/<name>.fbx and <out>/<name>.report.json (bbox in studs, triangle count, budget verdict).
Exit code 1 if the triangle budget or the requested size is violated, so a pipeline can gate on it.
The parametric shape is a placeholder: replace build_shape() with the prop's real geometry; keep the rest.
Roblox import scale is NOT assumed: run once with --calibrate and measure the imported cube in Studio.
"""
import argparse
import json
import os
import sys

import bpy
import bmesh


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--name", default="Prop")
    p.add_argument("--size", type=float, nargs=3, default=[4.0, 4.0, 4.0], help="X Y Z in studs")
    p.add_argument("--bevel", type=float, default=0.0, help="bevel width in studs (0 = none)")
    p.add_argument("--max-tris", type=int, default=500)
    p.add_argument("--out", default="out")
    p.add_argument("--calibrate", action="store_true", help="export a 10x10x10 cube named Calibration10")
    return p.parse_args(argv)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "NONE"  # no metric conversion: units are studs


def build_shape(name, size, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    obj = bpy.context.active_object
    obj.name = name
    # size is in Roblox axes (X, Y=up, Z=depth); Blender is Z-up, so swap Y and Z.
    obj.scale = (size[0], size[2], size[1])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier="Bevel")
    return obj


def triangulate(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    # Pivot at the base centre so the prop sits on the ground when placed at Y = 0.
    xs = [v.co.x for v in obj.data.vertices]
    ys = [v.co.y for v in obj.data.vertices]
    zs = [v.co.z for v in obj.data.vertices]
    cx, cy, cz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)
    for v in obj.data.vertices:
        v.co.x -= cx
        v.co.y -= cy
        v.co.z -= cz


def measure(obj):
    xs = [v.co.x for v in obj.data.vertices]
    ys = [v.co.y for v in obj.data.vertices]
    zs = [v.co.z for v in obj.data.vertices]
    return [max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)], len(obj.data.polygons)


def export_fbx(path):
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_NONE",
        axis_forward="-Z",
        axis_up="Y",  # Roblox is Y-up
        mesh_smooth_type="FACE",
        add_leaf_bones=False,
    )


def main():
    a = parse()
    os.makedirs(a.out, exist_ok=True)
    reset_scene()
    name, size, bevel = (("Calibration10", [10.0, 10.0, 10.0], 0.0) if a.calibrate else (a.name, a.size, a.bevel))
    obj = build_shape(name, size, bevel)
    triangulate(obj)
    dims, tris = measure(obj)
    # Blender is Z-up: report the Roblox-axis size (X, Y=up, Z=depth).
    got = [round(dims[0], 4), round(dims[2], 4), round(dims[1], 4)]
    problems = []
    if tris > a.max_tris:
        problems.append(f"tris {tris} > budget {a.max_tris}")
    # Note: build_shape() applies the requested size itself, so this only guards a replaced shape or a modifier that grows it.
    if not a.calibrate and any(abs(g - w) > 0.01 for g, w in zip(got, size)):
        problems.append(f"size {got} != requested {size}")
    fbx = os.path.join(a.out, f"{name}.fbx")
    if not problems:  # never leave a file behind that failed its own gate
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        export_fbx(fbx)
    elif os.path.exists(fbx):
        os.remove(fbx)
    report = {
        "name": name,
        "fbx": fbx if not problems else None,
        "bbox_studs_xyz_roblox": got,
        "bbox_blender_xyz": [round(dims[0], 4), round(dims[1], 4), round(dims[2], 4)],
        "tris": tris,
        "max_tris": a.max_tris,
        "requested_size_studs": size,
        "pivot": "base-centre",
        "uvs": "primitive default only (not edited or checked)",
        "import_scale_verified_in_studio": False,
        "problems": problems,
    }
    with open(os.path.join(a.out, f"{name}.report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("REPORT " + json.dumps(report))
    sys.exit(1 if problems else 0)


main()
