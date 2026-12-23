# Tento v2 - T-021.A1c - paso 2: piezas rigidas retocadas (parpado fino, casco de 36 lados, bigotes,
# banderitas dentro de 0,50 m). Requiere haber ejecutado antes, en la misma llamada:
#   A1b_01_body.py (get_mats, SOCKET...), A1b_02_parts.py (new_obj, lathe, xform, frame_from_z, quiver_frame...)
#   A1c_01_cheeks.py (EYE_FRAMES)
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

# ------------------------------------------------------------------ parpado fino (cambio 2)
LID = dict(cover=0.11,      # 11 % del ojo tapado (pedido: 10-15 %)
           shell=0.0015,    # grosor de la capa sobre el ojo (A1b: 0,0035)
           tilt=4.0)        # esquina exterior 4 grados mas baja, nunca la interior


def make_lids():
    out = []
    for s, (center, nrm) in EYE_FRAMES.items():
        S = 'L' if s > 0 else 'R'
        RL = EYE_R + LID['shell']
        h_cut = EYE_R - 2 * EYE_R * LID['cover']
        t_cut = math.degrees(math.acos(h_cut / RL))
        prof = [(0, RL), (RL * math.sin(math.radians(t_cut * 0.55)), RL * math.cos(math.radians(t_cut * 0.55))),
                (RL * math.sin(math.radians(t_cut)), h_cut)]
        bm = bmesh.new()
        lathe(bm, prof, 8, [0, 0])
        xform(bm, Matrix.Translation(center) @ Matrix.Rotation(math.radians(s * LID['tilt']), 4, 'Y'))
        out.append(new_obj(f'tento_lid.{S}', bm, ['pal_mole_fur']))
    return out


# ------------------------------------------------------------------ casco de 36 lados (cambio 3)
HELMET_SEGS = 36


def helmet_profile():
    dome = [(0.0, 0.172), (0.110, 0.160), (0.178, 0.122), (0.214, 0.076)]
    # franja (0,04) entre (0,224, 0,040) y (0,226, 0,002); el canto y el bajo se funden en un solo punto
    return dome + [(0.224, 0.040), (0.226, 0.002), (0.205, -0.006)]


HELMET_BANDS = [0, 0, 0, 0, 1, 0]      # cupula x3 + pared baja, FRANJA crema, canto


def make_helmet(bvh):
    HELMET['segs'] = HELMET_SEGS      # build_helmet_bm (A1b) usa HELMET, helmet_profile y HELMET_BANDS globales
    ob, z = place_helmet(bvh)
    return ob, z


# ------------------------------------------------------------------ bigotes (cambio 4)
WHISK = dict(r=0.0075, length=0.090, y=-0.400,           # a un tercio de la punta (el cono mide 0,30)
             # (altura sobre el centro del cono en y, abierto hacia atras (grados), inclinacion vertical)
             rows=((-0.016, 16.0, -3.0), (-0.040, 24.0, -9.0)), sides=6, sink=0.008)


def snout_at(y):
    """Centro z y semiejes (rx, rz) del cono del hocico en la coordenada y (interpolado de SNOUT)."""
    pts = [(-0.268, 1.057, 0.097, 0.088), (-0.400, 1.078, 0.064, 0.060), (-0.462, 1.088, 0.051, 0.048)]
    for a, b in zip(pts, pts[1:]):
        if b[0] <= y <= a[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in (1, 2, 3))
    raise ValueError(y)


def make_whiskers():
    bm = bmesh.new()
    zc, rx, rz = snout_at(WHISK['y'])
    for s in (1, -1):
        for dz, back, tilt in WHISK['rows']:
            # raiz sobre la superficie del cono (elipse) a la altura dz
            x = rx * math.sqrt(max(1 - (dz / rz) ** 2, 0.0))
            root = Vector((s * x, WHISK['y'], zc + dz))
            b, t = math.radians(back), math.radians(tilt)
            d = Vector((s * math.cos(b) * math.cos(t), math.sin(b) * math.cos(t), math.sin(t))).normalized()
            start = root - d * WHISK['sink']
            L = WHISK['length'] + WHISK['sink']
            ring0, ring1 = [], []
            side = d.cross(Vector((0, 0, 1))).normalized()
            up = side.cross(d).normalized()
            for k in range(WHISK['sides']):
                a = 2 * math.pi * k / WHISK['sides']
                off = (side * math.cos(a) + up * math.sin(a)) * WHISK['r']
                ring0.append(bm.verts.new(start + off))
                ring1.append(bm.verts.new(start + d * L + off))
            n = WHISK['sides']
            for k in range(n):
                bm.faces.new((ring0[k], ring0[(k + 1) % n], ring1[(k + 1) % n], ring1[k]))
            bm.faces.new(ring1[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj('tento_whiskers', bm, ['pal_mole_fur_light'])


# ------------------------------------------------------------------ banderitas dentro de 0,50 m (cambio 6)
def flag_reach():
    """Punta exterior de las banderitas medida desde el eje del cuerpo (|x| maximo en mundo) y por flag."""
    out = {}
    for k in (1, 2, 3):
        ob = bpy.data.objects[f'tento_flag_{k}']
        out[k] = max(abs((ob.matrix_world @ v.co).x) for v in ob.data.vertices)
    return out


def remake_flags(angles, tops, bvh=None):
    FLAGS['angles'] = tuple(angles); FLAGS['tops'] = tuple(tops)
    base, mouth, axis = quiver_frame(bvh or BVHTree.FromObject(bpy.data.objects['tento_body'],
                                                              bpy.context.evaluated_depsgraph_get()))
    return make_flags(mouth, axis)
