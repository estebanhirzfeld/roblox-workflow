"""verify_fbx.py: re-import an exported FBX in a fresh Blender and print its bounding box and triangle count.
Run: blender -b --python verify_fbx.py -- path/to/Prop.fbx
Proves the file on disk (not the generator's memory) has the expected size. It cannot prove how Roblox Studio
scales the import: that needs one Studio measurement of the Calibration10 cube (see SKILL, Blender section).
"""
import json
import sys

import bpy

path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=path)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
xs, ys, zs, tris = [], [], [], 0
for o in objs:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
    tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
print("VERIFY " + json.dumps({"meshes": len(objs), "bbox_blender_xyz": [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)], "tris": tris}))
