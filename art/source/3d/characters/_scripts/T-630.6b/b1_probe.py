# T-630.6b b1: sondeo del cuerpo v3d: cabeza, jersey por clases, y render de cuerpo desnudo (huecos)
import bpy, sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6b")
from rlib import *
bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v3d.blend")
sc = bpy.context.scene
body = bpy.data.objects['TinyHuman_body']
rig = bpy.data.objects['TinyHuman_body.rig']
# suelas a z=0
foot = zmin_group([bpy.data.objects['outfit_soles'], bpy.data.objects['outfit_boots']])
print("[P] suela zmin mm", round(foot * 1000, 3))
dg = bpy.context.evaluated_depsgraph_get()
def wverts(o, names, thr=0.5):
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    gi = {g.index: g.name for g in o.vertex_groups}
    out = []
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if gi.get(g.group) in names)
        if w > thr: out.append((oe.matrix_world @ v.co) * 1000)
    oe.to_mesh_clear()
    return out
head = wverts(body, ['head'])
print("[P] head verts", len(head))
for z in range(84, 104, 2):
    pts = [p for p in head if abs(p.z - foot * 1000 - (z - 1.6)) < 1.0 or abs(p.z - z) < 1.0]
    pts = [p for p in head if abs(p.z - z) < 1.0]
    if pts: print("[P] head z", z, "x", round(min(p.x for p in pts), 1), round(max(p.x for p in pts), 1), "y", round(min(p.y for p in pts), 1), round(max(p.y for p in pts), 1), "n", len(pts))
print("[P] head zmax", round(max(p.z for p in head), 2), "zmin", round(min(p.z for p in head), 2))
hc = bpy.data.objects['hair_cards']; he = hc.evaluated_get(dg); hm = he.to_mesh()
print("[P] hair zmax", round(max(v.co.z for v in hm.vertices) * 1000, 2))
# clases del jersey
j = bpy.data.objects['outfit_jersey']; je = j.evaluated_get(dg); jm = je.to_mesh(); gi = {g.index: g.name for g in j.vertex_groups}
from collections import Counter
cls = Counter()
for p in jm.polygons:
    ws = Counter()
    for vi in p.vertices:
        for g in jm.vertices[vi].groups: ws[gi[g.group].split('_')[0]] += g.weight
    cls[ws.most_common(1)[0][0] if ws else 'none'] += 1
print("[P] jersey faces por grupo", dict(cls))
# render cuerpo desnudo
for o in list(bpy.data.objects):
    if o.name.startswith(('outfit_', 'equip_')): o.hide_render = True
rig.location.z -= foot
setup_render(32, 600, 800); stage_studio(); cam = make_cam()
for k in ("front", "back", "side_L"):
    d, t, lens, dist = VIEWS[k]; t = Vector(t); shoot(cam, f"/tmp/p6b_nude_{k}.png", t + Vector(d).normalized() * dist, t, lens)
