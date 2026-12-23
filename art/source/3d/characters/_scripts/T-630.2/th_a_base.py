# T-630.2 fase A: cuerpo base del humano diminuto con MPFB (CC0) en perfil Blender aislado.
# Reentrante: siempre parte de una escena vacia y escribe WORK/th_a.blend.
# Uso: BLENDER_USER_RESOURCES=C:/Users/usuario/humano_lab/profile blender.exe -b --python th_a_base.py
import bpy, sys, os, random, math
from mathutils import Vector

WORK = r"C:/Users/usuario/humano_lab/work"
def log(*a):
    print("[A]", *a, flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=False)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

macro = TargetService.get_default_macro_info_dict()
macro.update(gender=1.0, age=0.70, muscle=0.30, weight=0.22, proportions=0.45, height=0.50)
macro["race"] = {"asian": 0.0, "caucasian": 1.0, "african": 0.0}
body = HumanService.create_human(mask_helpers=False, detailed_helpers=False, extra_vertex_groups=True,
                                 feet_on_ground=False, scale=0.1, macro_detail_dict=macro)
body.name = "TinyHuman_body"
log("verts", len(body.data.vertices), "height", body.dimensions.z)

# Rasgos del rostro y el cuerpo (nombre del target -> peso). Asimetria deliberada izquierda/derecha.
T = {
 "head-age-incr": 0.9, "head-scale-horiz-decr": 0.25, "head-scale-vert-incr": 0.15,
 "head-rectangular": 0.25,
 "nose-hump-incr": 0.55, "nose-scale-vert-incr": 0.35, "nose-point-down": 0.35, "nose-flaring-incr": 0.2,
 "nose-septumangle-incr": 0.3, "nose-width2-decr": 0.2, "nose-volume-incr": 0.2,
 "l-eye-bag-incr": 0.9, "r-eye-bag-incr": 0.65, "l-eye-bag-height-incr": 0.4, "r-eye-bag-height-incr": 0.25,
 "l-eye-eyefold-down": 0.6, "r-eye-eyefold-down": 0.35, "l-eye-corner2-down": 0.4, "r-eye-corner2-down": 0.25,
 "l-eye-push1-in": 0.35, "r-eye-push1-in": 0.35,
 "eyebrows-angle-down": 0.3, "eyebrows-trans-down": 0.2,
 "l-cheek-volume-decr": 0.85, "r-cheek-volume-decr": 0.7, "l-cheek-bones-incr": 0.45, "r-cheek-bones-incr": 0.45,
 "l-cheek-inner-decr": 0.4, "r-cheek-inner-decr": 0.3,
 "mouth-angles-down": 0.45, "mouth-upperlip-height-decr": 0.4, "mouth-lowerlip-volume-decr": 0.5,
 "mouth-laugh-lines-in": 0.55, "mouth-scale-horiz-incr": 0.15,
 "chin-prominent-incr": 0.3, "chin-width-decr": 0.3, "chin-cleft-incr": 0.2,
 "neck-scale-horiz-decr": 0.3, "neck-double-decr": 0.5,
 "forehead-temple-decr": 0.5, "forehead-scale-vert-incr": 0.2,
 "l-ear-scale-incr": 0.25, "r-ear-scale-incr": 0.1, "l-ear-wing-incr": 0.4,
 "asym-jaw-1-l": 0.45, "asym-nose-2-r": 0.5, "asym-eye-3-l": 0.35, "asym-brown-1-r": 0.4,
 "asym-cheek-1-l": 0.35, "asym-mouth-1-r": 0.4, "asym-temple-1-l": 0.3,
 "torso-vshape-decr": 0.15, "torso-scale-depth-decr": 0.15, "stomach-tone-incr": 0.2,
 "l-upperarm-fat-decr": 0.4, "r-upperarm-fat-decr": 0.4, "l-lowerarm-fat-decr": 0.3, "r-lowerarm-fat-decr": 0.3,
 "l-upperleg-fat-decr": 0.4, "r-upperleg-fat-decr": 0.4, "l-lowerleg-fat-decr": 0.4, "r-lowerleg-fat-decr": 0.4,
 "l-hand-fingers-length-incr": 0.2, "r-hand-fingers-length-incr": 0.2,
}
missing = []
for name, w in T.items():
    p = TargetService.target_full_path(name)
    if not p:
        missing.append(name); continue
    TargetService.load_target(body, p, weight=w, name="x_" + name)
log("targets faltan:", missing)

# Hornea la mezcla de shape keys en la malla.
bpy.context.view_layer.objects.active = body
body.select_set(True)
bpy.ops.object.shape_key_remove(all=True, apply_mix=True)

# El rig se crea ANTES de borrar los helpers (necesita los cubos de articulacion y los indices originales).
arm = HumanService.add_builtin_rig(body, "game_engine", import_weights=True)
log("rig", arm.name, len(arm.data.bones), "foot", tuple(arm.matrix_world @ arm.data.bones["foot_l"].head_local), "head", tuple(arm.matrix_world @ arm.data.bones["head"].head_local), "body loc/scale", tuple(body.location), tuple(body.scale))

# Pies al suelo: el mesh y los huesos se desplazan juntos (el rig se ajusto con el cuerpo centrado).
mz = min(v.co.z for v in body.data.vertices)
for v in body.data.vertices: v.co.z -= mz
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for eb in arm.data.edit_bones:
    eb.head.z -= mz; eb.tail.z -= mz
bpy.ops.object.mode_set(mode='OBJECT')
log("desplazo", -mz, "foot", tuple(arm.data.bones["foot_l"].head_local), "head", tuple(arm.data.bones["head"].head_local))

# Quita geometria auxiliar (helpers) y deja solo el grupo "body".
import bmesh
vg = body.vertex_groups.get("body")
log("grupos", len(body.vertex_groups))
bm = bmesh.new(); bm.from_mesh(body.data)
dl = bm.verts.layers.deform.verify()
kill = [v for v in bm.verts if not (vg.index in v[dl] and v[dl][vg.index] > 0.5)]
bmesh.ops.delete(bm, geom=kill, context='VERTS')
bm.to_mesh(body.data); bm.free()
log("tras limpiar:", len(body.data.vertices), "verts", len(body.data.polygons), "caras")

bpy.ops.wm.save_as_mainfile(filepath=WORK + "/th_a.blend")
log("OK dims", tuple(round(x, 3) for x in body.dimensions))
