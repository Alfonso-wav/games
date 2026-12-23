# T-630.6b b30: A con la barrena en uso: IK de brazos y curvado de dedos hasta el contacto. Guarda _work_A_pose.blend
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
from mathutils import Euler
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, '_work_A.blend'))
ob = lambda n: bpy.data.objects[n]
rig = ob('TinyHuman_body.rig'); body = ob('TinyHuman_body')
CU = get_coll('A_uso')
st = ob('v4A_barrena_guardada')
uso = st.copy(); uso.data = st.data.copy(); uso.name = 'v4A_barrena_uso'
for c in list(uso.users_collection): c.objects.unlink(uso)
CU.objects.link(uso); st.hide_render = True; st.hide_viewport = True
for o in bpy.data.objects:
    if o.name.startswith('v4A_') and o.name != 'v4A_barrena_uso' and o.type == 'MESH' and 'barrena' not in o.name: pass
s20, c20 = math.sin(math.radians(20)), math.cos(math.radians(20))
XL, YL, ZL = Vector((1, 0, 0)), Vector((0, c20, s20)), Vector((0, -s20, c20))
Rm = Matrix((XL, YL, ZL)).transposed()
G = Vector((float(os.environ.get('GX', -4.0)), float(os.environ.get('GY', -16.0)), float(os.environ.get('GZ', 58.0))))
uso.matrix_world = Matrix.Translation(G * MM) @ Rm.to_4x4()
W = lambda l: G + Rm @ Vector(l)
# varillas de agarre (mm, mundo)
HR = (W((0, 0, -5)), W((0, 0, 5))); HL = (W((8, -1, 2.5)), W((8, -1, 11.5)))
def tmp_tree(p0, p1):
    bm = bmesh.new(); tube(bm, [p0, p1], 1.25, seg=12, cap=True); o = new_obj('tmp_h', bm, None, CU); t, _ = bvh_of([o]); bpy.data.objects.remove(o); return t
# IK
def mk_empty(n, p):
    e = bpy.data.objects.new(n, None); e.location = Vector(p) * MM; bpy.context.scene.collection.objects.link(e); return e
side_sgn = {'l': 1, 'r': -1}
tg = {}
for sd, Hc in (('l', (HL[0] + HL[1]) / 2), ('r', (HR[0] + HR[1]) / 2)):
    sg = side_sgn[sd]
    wr = Hc + Rm @ Vector((sg * 3.2, 3.4, 4.0 if sd == 'l' else 0.5)) if False else Hc + Vector((sg * float(os.environ.get('WX', 3.4)), float(os.environ.get('WY', 3.6)), float(os.environ.get('WZ', 4.5))))
    e = mk_empty('ik_' + sd, wr); tg[sd] = (e, Hc, sg); po = mk_empty('pole_' + sd, (sg * 30, 14, 62))
    pb = rig.pose.bones['lowerarm_' + sd]
    c = pb.constraints.new('IK'); c.target = e; c.pole_target = po; c.pole_angle = math.radians(float(os.environ.get('PA', -90)) * sg if True else 0); c.chain_count = 2; c.use_tail = True
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get
dom = {}
for v in body.data.vertices:
    gs = [g for g in v.groups if body.vertex_groups[g.group].name in rig.data.bones]
    if gs:
        g = max(gs, key=lambda x: x.weight); dom[v.index] = body.vertex_groups[g.group].name
print("[P] grupos mano", sorted(set(n for n in dom.values() if 'hand' in n or 'thumb' in n or 'index' in n or 'middle' in n)))
def finger_dist(prefix, side, tree):
    oe = body.evaluated_get(dg()); me = oe.to_mesh(); mw = oe.matrix_world
    md = 1e9
    for v in me.vertices:
        nm = dom.get(v.index, '')
        if prefix in nm and nm.endswith('_' + side):
            p = mw @ v.co * 1000
            loc, n, i, d = tree.find_nearest(p * MM) if False else tree.find_nearest(p)
            md = min(md, d - 0.0)
    oe.to_mesh_clear(); return md
# arboles en mm (bvh_of trabaja en metros: rehacer en mm)
def tree_mm(p0, p1):
    bm = bmesh.new(); tube(bm, [p0, p1], 1.25, seg=12, cap=True)
    bm2 = bmesh.new()
    for v in bm.verts: bm2.verts.new(v.co * (1.0 / 1.0))
    bm2.verts.ensure_lookup_table()
    return bm
def tt(p0, p1):
    bm = bmesh.new(); tube(bm, [p0, p1], 1.25, seg=12, cap=True)   # tube escribe en mm (new_obj escala); bm en mm
    bmesh.ops.triangulate(bm, faces=bm.faces); t = BVHTree.FromBMesh(bm); return t
TLm, TRm = tt(*HL), tt(*HR)
def setcurl(side, fing, t, sgn):
    for k, f in enumerate(('01', '02', '03')):
        pb = rig.pose.bones[f'{fing}_{f}_{side}']; pb.rotation_mode = 'XYZ'
        pb.rotation_euler = Euler((sgn * t * (1.0, 1.15, 0.9)[k] * (0.6 if fing == 'thumb' else 1.0), 0, 0))
    bpy.context.view_layer.update()
def closed_obj(sd, Tm):
    tot = 0
    for fing in ('thumb', 'index', 'middle'):
        bd = 1e9
        for sgn in (1, -1):
            setcurl(sd, fing, 1.5, sgn); bd = min(bd, finger_dist(fing, sd, Tm))
        setcurl(sd, fing, 0.0, 1); tot += bd
    return tot
import itertools
for sd, Tm in (('l', TLm), ('r', TRm)):
    e, Hc, sg = tg[sd]; bestv = (1e9, None)
    for wx, wy, wz in itertools.product((1.5, 3.0, 4.5), (0.0, 2.5, 5.0), (-2.0, 1.0, 4.0, 7.0)):
        off = Vector((sg * wx, wy, wz)); e.location = (Hc + off) * MM; bpy.context.view_layer.update()
        o = closed_obj(sd, Tm)
        if o < bestv[0]: bestv = (o, off)
    e.location = (Hc + bestv[1]) * MM; bpy.context.view_layer.update()
    print("[P] mejor desplazamiento muñeca", sd, tuple(round(c, 2) for c in bestv[1]), "suma", round(bestv[0], 2))
res = {}
for sd, Tm in (('l', TLm), ('r', TRm)):
    for fing in ('thumb', 'index', 'middle'):
        best = None
        for sgn in (1, -1):
            setcurl(sd, fing, 0.0, sgn); d0 = finger_dist(fing, sd, Tm)
            setcurl(sd, fing, 1.5, sgn); d1 = finger_dist(fing, sd, Tm)
            dm = min(d0, d1)
            if best is None or d1 < best[1]: best = (sgn, d1, d0)
        sgn = best[0]; lo, hi = 0.0, 1.5
        for _ in range(14):
            mid = (lo + hi) / 2; setcurl(sd, fing, mid, sgn)
            if finger_dist(fing, sd, Tm) > 0.2: lo = mid
            else: hi = mid
        setcurl(sd, fing, hi, sgn); gdist = finger_dist(fing, sd, Tm)
        res[(sd, fing)] = (sgn, round(hi, 3), round(gdist, 3), round(best[2], 2))
        print("[P]", sd, fing, res[(sd, fing)])
for sd in ('l', 'r'):
    for bn in ('upperarm', 'lowerarm', 'hand'):
        pb = rig.pose.bones[f'{bn}_{sd}']; print("[P] hueso", bn, sd, "head", [round(x * 1000, 1) for x in (rig.matrix_world @ pb.head)], "tail", [round(x * 1000, 1) for x in (rig.matrix_world @ pb.tail)])
print("[P] HL", HL, "HR", HR)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, '_work_A_pose.blend'))
