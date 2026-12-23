"""T-159: rig de prueba con los sockets de T-153. Blender sin interfaz:
blender.exe -b --python make_rig.py -- <out_dir>   (escribe orox_rig_T159.glb, module_axes.glb, expected.json)
Sockets: (padre, cabeza, +Y, +Z) en Blender, Z arriba, frente -Y, lado L = +X. Cola = cabeza + Y*0.05."""
import bpy, bmesh, sys, json, math, struct
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
c15, s15, c30, s30 = math.cos(math.radians(15)), math.sin(math.radians(15)), math.cos(math.radians(30)), math.sin(math.radians(30))
SOCKETS = {
    "socket_back":      ("chest",     (0, 0.12, 1.35),     (0, 1, 0),           (0, 0, 1)),
    "socket_forearm_L": ("forearm_L", (0.58, 0, 1.45),     (0, 0, 1),           (-1, 0, 0)),
    "socket_forearm_R": ("forearm_R", (-0.58, 0, 1.45),    (0, 0, 1),           (1, 0, 0)),
    "socket_temple_R":  ("head",      (-0.15, 0, 1.75),    (-c15, s15, 0),      (0, 0, 1)),
    "socket_belt_L":    ("hips",      (0.2, 0, 0.95),      (1, 0, 0),           (0, 0, 1)),
    "socket_shin_L":    ("shin_L",    (0.1, -0.05, 0.3),   (s30, -c30, 0),      (0, 0, 1)),
    # extras espejo (no estan en la tabla T-153; cubren los 8 pedidos)
    "socket_temple_L":  ("head",      (0.15, 0, 1.75),     (c15, s15, 0),       (0, 0, 1)),
    "socket_shin_R":    ("shin_R",    (-0.1, -0.05, 0.3),  (-s30, -c30, 0),     (0, 0, 1)),
}
BONES = [  # nombre, head, tail, padre
    ("root", (0, 0, 0), (0, 0, 0.1), None), ("hips", (0, 0, 0.9), (0, 0, 1.0), "root"),
    ("spine", (0, 0, 1.0), (0, 0, 1.2), "hips"), ("chest", (0, 0, 1.2), (0, 0, 1.45), "spine"),
    ("head", (0, 0, 1.5), (0, 0, 1.9), "chest"),
    ("upper_arm_L", (0.2, 0, 1.4), (0.45, 0, 1.4), "chest"), ("forearm_L", (0.45, 0, 1.4), (0.7, 0, 1.4), "upper_arm_L"),
    ("upper_arm_R", (-0.2, 0, 1.4), (-0.45, 0, 1.4), "chest"), ("forearm_R", (-0.45, 0, 1.4), (-0.7, 0, 1.4), "upper_arm_R"),
    ("thigh_L", (0.1, 0, 0.9), (0.1, 0, 0.5), "hips"), ("shin_L", (0.1, 0, 0.5), (0.1, 0, 0.1), "thigh_L"),
    ("thigh_R", (-0.1, 0, 0.9), (-0.1, 0, 0.5), "hips"), ("shin_R", (-0.1, 0, 0.5), (-0.1, 0, 0.1), "thigh_R"),
]
bpy.ops.wm.read_factory_settings(use_empty=True)
ad = bpy.data.armatures.new("Armature"); arm = bpy.data.objects.new("Armature", ad)
bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT"); eb = ad.edit_bones
for n, h, t, p in BONES:
    b = eb.new(n); b.head = h; b.tail = t
    if p: b.parent = eb[p]
for n, (p, h, y, z) in SOCKETS.items():
    b = eb.new(n); b.head = Vector(h); b.tail = Vector(h) + Vector(y).normalized() * 0.05
    b.parent = eb[p]; b.use_deform = False; b.align_roll(Vector(z))
bpy.ops.object.mode_set(mode="OBJECT")
# ejes reales tras el roll (Blender, espacio armature) -> expected.json (convertidos a Godot: x, z, -y)
def g(v): return [v.x, v.z, -v.y]
exp = {}
for n, (p, h, y, z) in SOCKETS.items():
    m = ad.bones[n].matrix_local
    ax = [m.to_3x3().col[i].normalized() for i in range(3)]
    assert (ax[1] - Vector(y).normalized()).length < 1e-4, (n, "Y", ax[1])
    assert (ax[2] - Vector(z).normalized()).length < 1e-4, (n, "Z", ax[2], z)
    assert (ax[0] - ax[1].cross(ax[2])).length < 1e-4, (n, "X = Y x Z")
    assert abs(ad.bones[n].length - 0.05) < 1e-5 and not ad.bones[n].use_deform
    exp[n] = {"parent": p, "origin": g(m.translation), "x": g(ax[0]), "y": g(ax[1]), "z": g(ax[2])}
# cuerpo: cubo por hueso deformante
me = bpy.data.meshes.new("Body"); bm = bmesh.new(); groups = []
for n, h, t, p in BONES:
    if n == "root": continue
    r = bmesh.ops.create_cube(bm, size=0.08)
    bmesh.ops.translate(bm, vec=(Vector(h) + Vector(t)) / 2, verts=r["verts"])
    groups.append((n, [v.index for v in r["verts"]]))
bm.to_mesh(me); bm.free()
body = bpy.data.objects.new("Body", me); bpy.context.scene.collection.objects.link(body)
for n, idx in groups: body.vertex_groups.new(name=n).add(idx, 1.0, "REPLACE")
body.parent = arm; body.modifiers.new("Armature", "ARMATURE").object = arm
# _viz: colgados del objeto Armature (no de hueso) con Copy Transforms, en orox_viz, excluida del export
viz = bpy.data.collections.new("orox_viz"); bpy.context.scene.collection.children.link(viz)
for n in SOCKETS:
    e = bpy.data.objects.new(n + "_viz", None); viz.objects.link(e); e.parent = arm
    c = e.constraints.new("COPY_TRANSFORMS"); c.target = arm; c.subtarget = n
bpy.context.view_layer.layer_collection.children["orox_viz"].exclude = True
for o in viz.objects: o.hide_viewport = True  # el exportador arrastra hijos de Armature aunque la coleccion este excluida
bpy.ops.export_scene.gltf(filepath=f"{out}/orox_rig_T159.glb", export_format="GLB", export_yup=True,
    export_apply=True, export_def_bones=False, use_selection=False, use_visible=True, export_cameras=False, export_lights=False)
json.dump(exp, open(f"{out}/expected.json", "w"), indent=1)
# modulo de prueba: 3 marcadores en +X/+Y/+Z locales (0.1 m) bajo un empty
bpy.ops.wm.read_factory_settings(use_empty=True)
root = bpy.data.objects.new("module_axes", None); bpy.context.scene.collection.objects.link(root)
for nm, pos in (("mk_x", (0.1, 0, 0)), ("mk_y", (0, 0.1, 0)), ("mk_z", (0, 0, 0.1))):
    me = bpy.data.meshes.new(nm); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=0.03); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); o.parent = root; o.location = pos
bpy.ops.export_scene.gltf(filepath=f"{out}/module_axes.glb", export_format="GLB", export_yup=True, export_apply=True)
# verificacion del glb: sockets en skins[0].joints, ningun _viz
d = open(f"{out}/orox_rig_T159.glb", "rb").read()
jl = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20 + jl])
names = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
allnames = [n.get("name", "") for n in j["nodes"]]
miss = [n for n in SOCKETS if n not in names]
viz_in = [n for n in allnames if "_viz" in n]
assert not miss, ("sockets ausentes del skin", miss)
assert not viz_in, ("_viz en el glb", viz_in)
print("T159_EXPORT_OK joints=%d sockets=%d viz_in_glb=%d" % (len(names), len(SOCKETS), len(viz_in)))
