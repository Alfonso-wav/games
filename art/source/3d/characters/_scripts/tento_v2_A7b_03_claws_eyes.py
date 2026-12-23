# Tento v2 - T-021.A7b - R3 (garras romas) y limpieza de los ojos (normales y caras ocultas).
# Cada funcion es idempotente: comprueba el estado antes de actuar.
import bpy, bmesh
from mathutils import Vector

CLAW_LEN = 0.040
TIP_SCALE = 0.4


def _fit_sphere(pts):
    import numpy as np
    P = np.array([p[:] for p in pts])
    A = np.c_[2 * P, np.ones(len(P))]
    x = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]
    c = x[:3]
    return Vector(c), float((x[3] + c @ c) ** 0.5)


def fix_eyes():
    """Normales del casquete blanco hacia fuera (venian invertidas) y fuera las caras del anillo trasero,
    enterradas en el craneo (ahorra triangulos para las garras romas)."""
    out = {}
    for s in 'LR':
        o = bpy.data.objects['tento_eye.' + s]
        me = o.data
        if len(me.vertices) < 41:
            out[s] = 'ya limpio'; continue
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        ctr, r = _fit_sphere([v.co for v in bm.verts][11:41])
        flipped = 0
        for f in bm.faces:
            if len(f.verts) == 3 or f.index == 40:
                continue                       # pupila y brillo: ya miran hacia fuera
            if f.normal.dot(f.calc_center_median() - ctr) < 0:
                f.normal_flip(); flipped += 1
        back = [f for f in bm.faces if len(f.verts) == 4 and f.index != 40 and f.calc_center_median().y > ctr.y + 0.02]
        bmesh.ops.delete(bm, geom=back, context='FACES_ONLY')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(me); me.update(); bm.free()
        out[s] = dict(centro=tuple(round(x, 4) for x in ctr), r=round(r, 4), volteadas=flipped, borradas=len(back))
    return out


def blunt_claws(length=CLAW_LEN, scale=TIP_SCALE):
    """Cada garra (piramide de 4 caras) pasa a tronco con anillo final a `scale` y tapa: punta roma, largo `length`."""
    res = {}
    for n in ('tento_claws.L', 'tento_claws.R'):
        o = bpy.data.objects[n]
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
        apexes = [v for v in bm.verts if len(v.link_faces) == 4 and len(v.link_edges) == 4]
        if not apexes:
            res[n] = 'ya romas'; bm.free(); continue
        mat_idx = 0
        smooth = False
        for ap in apexes:
            faces = list(ap.link_faces)
            base = []
            for f in faces:
                for v in f.verts:
                    if v is not ap and v not in base:
                        base.append(v)
            bc = sum((v.co for v in base), Vector()) / 4
            axis = (ap.co - bc).normalized()
            # ordenar la base segun el giro de los triangulos originales (b_k -> b_k+1 -> apice)
            order = []
            f0 = faces[0]
            vs = [v for v in f0.verts if v is not ap]
            order = [vs[0], vs[1]]
            while len(order) < 4:
                for f in faces:
                    vv = [v for v in f.verts if v is not ap]
                    if vv[0] is order[-1] and vv[1] not in order:
                        order.append(vv[1]); break
                else:
                    break
            tip_c = bc + axis * length
            tips = [bm.verts.new(tip_c + (b.co - bc) * scale) for b in order]
            for f in faces:
                bm.faces.remove(f)
            bm.verts.remove(ap)
            for k in range(4):
                nf = bm.faces.new((order[k], order[(k + 1) % 4], tips[(k + 1) % 4], tips[k]))
                nf.material_index = mat_idx; nf.smooth = smooth
            cap = bm.faces.new(tips)
            cap.normal_update()
            if cap.normal.dot(axis) < 0:
                cap.normal_flip()
            cap.material_index = mat_idx; cap.smooth = smooth
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); o.data.update(); bm.free()
        res[n] = 'ok'
    return res
