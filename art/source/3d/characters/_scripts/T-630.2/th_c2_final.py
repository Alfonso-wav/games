# T-630.2 fase C2: parpados, escala final a 0.100 m, pose en reposo (Action relaxed_pose), guardado y glb.
# Reentrante: lee work/th_c1.blend y escribe art/source/3d/characters/tiny_human_v0.blend y _export/tiny_human_v0.glb
import bpy, bmesh, math, json, struct, os
from mathutils import Vector, Matrix

WORK = "C:/Users/usuario/humano_lab/work"
CH = "./art/source/3d/characters"
def log(*a): print("[C2]", *a, flush=True)

bpy.ops.wm.open_mainfile(filepath=WORK + "/th_c1.blend")
sc = bpy.context.scene
lm = dict(sc["lm"])
body = bpy.data.objects["TinyHuman_body"]
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
hair = bpy.data.objects["hair_cap"]

# ---- parpados: casquetes de piel sobre cada ojo (superior cubre 1/4 del iris, inferior tapa el borde) ----
lidm = bpy.data.materials.new("tiny_human_lid"); lidm.use_nodes = True
b = lidm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.30, 0.19, 0.15, 1); b.inputs["Roughness"].default_value = 0.6
for e in [o for o in bpy.data.objects if o.name.startswith("eye_")]:
    R = 0.0118; c = e.data.vertices[0].co * 0
    c = sum((v.co for v in e.data.vertices), Vector()) / len(e.data.vertices)
    droop = 0.10 * R if e.name.endswith("R") else 0.0          # el parpado derecho (suyo) cae 0.1 mm mas (a escala 1.75 m)
    bm = bmesh.new(); bm.from_mesh(e.data)
    for v in bm.verts: v.co = c + (v.co - c) * 1.07
    kill = [f for f in bm.faces if not (any((v.co.z - c.z) > 0.12 * R - droop for v in f.verts) or all((v.co.z - c.z) < -0.55 * R for v in f.verts))]
    kill = [f for f in kill if True]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f in kill or (f.calc_center_median().y > c.y + 0.1 * R)], context='FACES')
    me = bpy.data.meshes.new(e.name + "_lid"); bm.to_mesh(me); bm.free()
    me.materials.append(lidm)
    lo = bpy.data.objects.new(e.name + "_lid", me); sc.collection.objects.link(lo)
    hv = lo.vertex_groups.new(name="head"); hv.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    for p in me.polygons: p.use_smooth = True
    lo.parent = arm; m = lo.modifiers.new("Armature", 'ARMATURE'); m.object = arm
log("parpados", [o.name for o in bpy.data.objects if o.name.endswith("_lid")])

bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(body.data); bm.free()
# ---- escala final: cuerpo sin pelo = 0.100 m ----
bz = max(v.co.z for v in body.data.vertices); bmn = min(v.co.z for v in body.data.vertices)
s = 0.100 / (bz - bmn)
log("alto cuerpo antes", bz - bmn, "factor", s)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for eb in arm.data.edit_bones:
    eb.head *= s; eb.tail *= s
bpy.ops.object.mode_set(mode='OBJECT')
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.data.transform(Matrix.Scale(s, 4)); o.data.update()
        o.matrix_parent_inverse = Matrix.Identity(4)
for o in bpy.data.objects: o.location = (0, 0, 0)
# origen en la base, mirando a -Y (ya lo hace el cuerpo MPFB)

# ---- simetria del esqueleto (criterio 4) ----
mx = 0.0
for bn in arm.data.bones:
    if bn.name.endswith("_l"):
        r = arm.data.bones.get(bn.name[:-2] + "_r")
        d = max(abs(bn.head_local.x + r.head_local.x), abs(bn.head_local.y - r.head_local.y), abs(bn.head_local.z - r.head_local.z))
        mx = max(mx, d)
log("asimetria max de huesos (mm)", mx * 1000)

# ---- pose en reposo como Action ----
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
pb = arm.pose.bones
def rot(name, axis, deg):
    p = pb[name]; h = p.head.copy()
    R = Matrix.Rotation(math.radians(deg), 4, axis)
    p.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ p.matrix
    bpy.context.view_layer.update()
foot0 = min(pb[n].tail.z for n in ("foot_l", "foot_r", "ball_l", "ball_r"))
for side in ("_l", "_r"):
    rot("thigh" + side, 'X', -12); rot("calf" + side, 'X', 24); rot("foot" + side, 'X', -12)
rot("spine_01", 'X', -2); rot("spine_02", 'X', -2)
rot("neck_01", 'Z', 8); rot("head", 'Z', 10); rot("head", 'Y', 5)
foot1 = min(pb[n].tail.z for n in ("foot_l", "foot_r", "ball_l", "ball_r"))
pm = pb["pelvis"]; pm.matrix = Matrix.Translation((0, 0, foot0 - foot1)) @ pm.matrix
bpy.context.view_layer.update()
log("pose: bajada de pelvis (mm)", (foot0 - foot1) * 1000, "pie minimo", min(pb[n].tail.z for n in ("foot_l", "foot_r", "ball_l", "ball_r")) * 1000)
dg0 = bpy.context.evaluated_depsgraph_get(); bo = body.evaluated_get(dg0)
mz0 = min((bo.matrix_world @ v.co).z for v in bo.data.vertices)
pm.matrix = Matrix.Translation((0, 0, -mz0)) @ pm.matrix; bpy.context.view_layer.update()
log('ajuste de suelo (mm)', -mz0 * 1000)
act = bpy.data.actions.new("relaxed_pose")
arm.animation_data_create(); arm.animation_data.action = act
for p in pb:
    p.keyframe_insert("location", frame=1); p.keyframe_insert("rotation_quaternion", frame=1)
    p.keyframe_insert("location", frame=2); p.keyframe_insert("rotation_quaternion", frame=2)
bpy.ops.object.mode_set(mode='OBJECT')
sc.frame_start = 1; sc.frame_end = 2; sc.render.fps = 30; sc.frame_set(1)

# ---- medidas ----
dg = bpy.context.evaluated_depsgraph_get()
def bbox(o):
    ob = o.evaluated_get(dg); ps = [ob.matrix_world @ v.co for v in ob.data.vertices]
    return min(p.z for p in ps), max(p.z for p in ps)
log("cuerpo posado z (mm)", [round(x * 1000, 2) for x in bbox(body)], "pelo", [round(x * 1000, 2) for x in bbox(hair)])
tot = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        t = sum(len(p.vertices) - 2 for p in o.data.polygons); ng = sum(1 for p in o.data.polygons if len(p.vertices) > 4)
        tot += t; log(o.name, "tris", t, "ngons", ng)
log("total tris", tot, "huesos", len(arm.data.bones))
for n in ("head",):
    pass
os.makedirs(CH + "/_export", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=CH + "/tiny_human_v0.blend")
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=CH + "/_export/tiny_human_v0.glb", export_format='GLB', use_selection=False,
                          export_animations=True, export_skins=True, export_yup=True, export_image_format='AUTO')
f = open(CH + "/_export/tiny_human_v0.glb", "rb"); f.read(12); L, _ = struct.unpack("<II", f.read(8)); j = json.loads(f.read(L))
log("glb bytes", os.path.getsize(CH + "/_export/tiny_human_v0.glb"), "imgs", len(j.get("images", [])), "anims", [a["name"] for a in j.get("animations", [])],
    "mats", [m["name"] for m in j["materials"]], "occ", ["occlusionTexture" in m for m in j["materials"]])
log("OK")
