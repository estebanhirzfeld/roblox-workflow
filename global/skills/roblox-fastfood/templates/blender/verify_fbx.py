"""verify_fbx.py: re-import an exported FBX in a fresh Blender and compare it with the generator's report.

Run: blender -b --python verify_fbx.py -- path/to/Prop.fbx path/to/Prop.report.json
Exit 1 when the re-imported triangle count or bounding box (Blender axes) differs from the report. This catches a truncated,
empty or mutated export. It CANNOT prove axis or unit metadata: Blender's importer undoes both, so a wrong Up axis or unit scale
re-imports identically. Only measuring the calibration cube in Studio proves how Roblox scales an import.
"""
import json
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
path, report_path = args[0], args[1]
report = json.load(open(report_path))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=path)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
xs, ys, zs, tris = [], [], [], 0
for o in objs:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
    tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
got = [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)] if xs else [0, 0, 0]
want = report["bbox_blender_xyz"]
problems = []
if len(objs) != 1:
    problems.append(f"expected 1 mesh, found {len(objs)}")
if tris != report["tris"]:
    problems.append(f"tris {tris} != report {report['tris']}")
if any(abs(g - w) > 0.01 for g, w in zip(got, want)):
    problems.append(f"bbox {got} != report {want}")
print("VERIFY " + json.dumps({"meshes": len(objs), "bbox_blender_xyz": got, "tris": tris, "problems": problems}))
sys.exit(1 if problems else 0)
