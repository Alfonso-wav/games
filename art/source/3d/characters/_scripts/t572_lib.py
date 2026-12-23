"""T-572 (Paco): utilidades de pose/medida/render para los clips defeat y defeat_loop de Tento. Blender sin interfaz."""
import bpy, math, mathutils, os
from mathutils import Vector, Quaternion, Matrix

BLEND = "./art/source/3d/characters/tento_v31_flag_throw_base.blend"

def arm():
    return bpy.data.objects["Tento_rig"]

def set_action(name):
    a = bpy.data.actions[name]
    o = arm(); o.animation_data_create(); o.animation_data.action = a
    try: o.animation_data.action_slot = a.slots[0]
    except Exception: pass
    return a

def wpos(bn, which="head"):
    o = arm(); pb = o.pose.bones[bn]
    return o.matrix_world @ (pb.head if which == "head" else pb.tail)

def meshes():
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name != "A3ground"]

def verts_world(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    e = obj.evaluated_get(dg); me = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in me.vertices]
    e.to_mesh_clear(); return vs

def minz(name):
    return min(v.z for v in verts_world(bpy.data.objects[name]))

def snap(action, frame):
    set_action(action); bpy.context.scene.frame_set(frame); bpy.context.view_layer.update()

def pose_state():
    return {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy()) for pb in arm().pose.bones}

def render_setup(res=640):
    sc = bpy.context.scene
    try: sc.render.engine = "BLENDER_EEVEE"
    except Exception: sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.film_transparent = False
    w = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("w")
    sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.05, 0.05, 0.06, 1); bg.inputs[1].default_value = 0.8
    sun = bpy.data.objects["A3sun"]; sun.data.energy = 7
    sun.rotation_euler = (math.radians(55), 0, math.radians(35))
    g = bpy.data.objects["A3ground"]
    if not g.material_slots:
        m = bpy.data.materials.new("gnd"); m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.06, 0.055, 0.05, 1)
        g.data.materials.append(m)
    sc.view_settings.view_transform = "Standard"

def shot(path, eye, target, lens=50, res=640, ortho=None):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("T572cam")
    if cam is None:
        cd = bpy.data.cameras.new("T572cam"); cam = bpy.data.objects.new("T572cam", cd)
        sc.collection.objects.link(cam)
    cam.data.lens = lens; cam.data.clip_start = 0.01; cam.data.clip_end = 100
    if ortho: cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
    else: cam.data.type = "PERSP"
    cam.location = Vector(eye)
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam; sc.render.filepath = path
    sc.render.resolution_x = sc.render.resolution_y = res
    bpy.ops.render.render(write_still=True)

# ---------- helpers de pose en espacio de armature ----------
def upd(): bpy.context.view_layer.update()

def rotw(bn, axis, deg, pivot=None):
    pb = arm().pose.bones[bn]
    piv = Vector(pivot) if pivot is not None else pb.head.copy()
    R = Matrix.Rotation(math.radians(deg), 4, Vector(axis))
    T = Matrix.Translation(piv) @ R @ Matrix.Translation(-piv)
    pb.matrix = T @ pb.matrix; upd()

def movw(bn, delta):
    pb = arm().pose.bones[bn]
    pb.matrix = Matrix.Translation(Vector(delta)) @ pb.matrix; upd()

def capture():
    return {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.scale.copy()) for pb in arm().pose.bones}

def apply(st, names=None):
    for n, (l, q, s) in st.items():
        if names and n not in names: continue
        pb = arm().pose.bones[n]; pb.location = l; pb.rotation_quaternion = q; pb.scale = s
    upd()

def reset_pose():
    for pb in arm().pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    upd()

X = (1, 0, 0); Y = (0, 1, 0); Z = (0, 0, 1)
