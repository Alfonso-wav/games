"""T-149: fixtures de sockets. blender.exe -b --python make_fixtures.py -- <out_dir>"""
import bpy, sys, bmesh
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
SOCKETS = {  # nombre: (padre, cabeza, cola) en espacio armature, Blender Z arriba, frente -Y
    # T-153: socket_<zona>[_L|_R], cola a 0,05 m, use_deform falso
    "socket_temple_R": ("head", (-0.15, 0, 1.75), (-0.20, 0, 1.75)),
    "socket_back": ("spine", (0, 0.12, 1.2), (0, 0.17, 1.2)),
    "socket_forearm_L": ("spine", (0.25, 0, 1.4), (0.30, 0, 1.4)),
}

def build(variant):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm_d = bpy.data.armatures.new("Armature")
    arm = bpy.data.objects.new("Armature", arm_d)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_d.edit_bones
    def bone(n, h, t, p=None):
        b = eb.new(n); b.head = h; b.tail = t
        b.use_deform = not n.startswith("socket_")
        if p: b.parent = eb[p]
        return b
    bone("root", (0, 0, 0), (0, 0, 0.1))
    bone("spine", (0, 0, 0.9), (0, 0, 1.5), "root")
    bone("head", (0, 0, 1.5), (0, 0, 1.9), "spine")
    if variant == "A":
        for n, (p, h, t) in SOCKETS.items():
            bone(n, h, t, p)
    bpy.ops.object.mode_set(mode="OBJECT")
    if variant == "B":
        for n, (p, h, t) in SOCKETS.items():
            e = bpy.data.objects.new(n, None)
            bpy.context.scene.collection.objects.link(e)
            e.parent = arm; e.parent_type = "BONE"; e.parent_bone = p
            # parent-to-bone: origen en la COLA del hueso padre; compensar
            e.matrix_world = __import__("mathutils").Matrix.Translation(h)
    # cuerpo: 3 cubos ligados a root/spine/head (sockets sin pesos)
    me = bpy.data.meshes.new("Body"); bm = bmesh.new()
    parts = [("root", (0, 0, 0.45), (0.3, 0.2, 0.45)), ("spine", (0, 0, 1.2), (0.3, 0.2, 0.3)), ("head", (0, 0, 1.7), (0.15, 0.15, 0.15))]
    groups = []
    for bn, c, s in parts:
        r = bmesh.ops.create_cube(bm, size=1.0)
        vs = r["verts"]
        bmesh.ops.scale(bm, vec=Vector(s) * 2, verts=vs)
        bmesh.ops.translate(bm, vec=Vector(c), verts=vs)
        groups.append((bn, [v.index for v in vs]))
    bm.to_mesh(me); bm.free()
    body = bpy.data.objects.new("Body", me)
    bpy.context.scene.collection.objects.link(body)
    for bn, idx in groups:
        vg = body.vertex_groups.new(name=bn); vg.add(idx, 1.0, "REPLACE")
    body.parent = arm
    m = body.modifiers.new("Armature", "ARMATURE"); m.object = arm
    return arm, body

def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True,
        export_apply=True, export_def_bones=False, use_selection=False, export_cameras=False, export_lights=False)

for v in ("A", "B"):
    build(v)
    export(f"{out}/orox_sockets_{v}.glb")
    print("EXPORTED", v)

# modulo: origen en el punto de acople, 0.2 m de lado, eje +Y local (sube) y -Y frente en Blender
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("Module"); bm = bmesh.new()
r = bmesh.ops.create_cube(bm, size=0.2)
bmesh.ops.translate(bm, vec=Vector((0, 0.1, 0)), verts=r["verts"])  # apoyado en +Y, no hunde origen
bm.to_mesh(me); bm.free()
o = bpy.data.objects.new("module_test", me)
bpy.context.scene.collection.objects.link(o)
export(f"{out}/module_test.glb")
print("EXPORTED module")
