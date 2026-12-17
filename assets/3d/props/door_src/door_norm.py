import bpy, os, sys
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
NAME, HEIGHT, RES = "Door", 3.0, 1024
TEXDIR = os.path.join(ROOT, "textures")
OUT = os.path.join(ROOT, "props", f"SM_Prop_{NAME}.fbx")
SRC = os.path.join(HERE, "SM_Prop_Door_textures")


def px(name):
    img = bpy.data.images.load(os.path.join(SRC, name))
    img.scale(RES, RES)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(RES, RES, 4)
    bpy.data.images.remove(img)
    return a


def save(a, name):
    img = bpy.data.images.new("out", RES, RES, alpha=False)
    img.pixels[:] = a.ravel()
    img.filepath_raw = os.path.join(TEXDIR, name)
    img.file_format = "JPEG"
    img.save()
    bpy.data.images.remove(img)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "SM_Prop_Door.glb"))
ms = [o for o in bpy.data.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="SELECT")
bpy.context.view_layer.objects.active = ms[0]
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in [o for o in bpy.data.objects if o.type != "MESH"]:
    bpy.data.objects.remove(o)
pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
d = hi - lo
assert d.z > 0, "no geometry"
k = HEIGHT / d.z
pivot = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
for o in ms:
    o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-pivot))
    o.matrix_world = Matrix.Identity(4)
print("DOOR size m: %.2f x %.2f x %.2f" % tuple(d * k))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, apply_unit_scale=True,
                         mesh_smooth_type="FACE", object_types={"MESH"}, path_mode="STRIP")
save(px("base_color.png"), f"T_{NAME}_BC.jpg")
save(px("normal.png"), f"T_{NAME}_N.jpg")
rm = np.ones((RES, RES, 4), dtype=np.float32)
rm[..., 1], rm[..., 2] = px("roughness.png")[..., 0], px("metallic.png")[..., 0]
save(rm, f"T_{NAME}_RM.jpg")
print("OK", OUT)
