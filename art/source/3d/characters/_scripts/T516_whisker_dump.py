# T-516: solo lectura. Geometria de bigotes (componentes, pesos a lo largo) y rango de animacion de huesos de cabeza.
import bpy, bmesh, math
from mathutils import Vector
arm = bpy.data.objects['Tento_rig']
ob = bpy.data.objects['Tento_whiskers']
vg = {g.index: g.name for g in ob.vertex_groups}
bm = bmesh.new(); bm.from_mesh(ob.data)
bm.verts.ensure_lookup_table()
seen = set(); comps = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; seen.add(v.index); c = []
    while st:
        x = st.pop(); c.append(x)
        for e in x.link_edges:
            o = e.other_vert(x)
            if o.index not in seen: seen.add(o.index); st.append(o)
    comps.append(c)
print('COMPONENTS', len(comps), 'tris', sum(len(f.verts) - 2 for f in bm.faces))
deform = ob.data
def w(vi):
    return {vg[g.group]: round(g.weight, 2) for g in ob.data.vertices[vi].groups}
snout = arm.data.bones['snout']
sm = arm.matrix_world @ snout.matrix_local
rows = []
for c in comps:
    pts = [ob.matrix_world @ v.co for v in c]
    cen = sum(pts, Vector()) / len(pts)
    # eje principal aprox: par de puntos mas lejanos
    a = max(pts, key=lambda p: (p - cen).length); b = max(pts, key=lambda p: (p - a).length)
    L = (a - b).length
    root, tip = (a, b) if (a - sm.translation).length < (b - sm.translation).length else (b, a)
    # coord a lo largo
    d = (tip - root).normalized()
    ts = [((p - root).dot(d)) / max(L, 1e-9) for p in pts]
    ws_root = [w(v.index) for v, t in zip(c, ts) if t < 0.2]
    ws_tip = [w(v.index) for v, t in zip(c, ts) if t > 0.8]
    def avg(lst, k): return sum(x.get(k, 0) for x in lst) / max(len(lst), 1)
    side = 'L' if cen.x > 0 else 'R'
    rows.append((side, cen, L, len(c), root, tip, avg(ws_root, 'snout'), avg(ws_root, 'whisker_' + side), avg(ws_tip, 'snout'), avg(ws_tip, 'whisker_' + side), len(set(round(t, 1) for t in ts))))
rows.sort(key=lambda r: (r[0], -r[1].z))
for r in rows:
    print(f'  strand {r[0]} cen=({r[1].x:.3f},{r[1].y:.3f},{r[1].z:.3f}) len={r[2]:.3f} verts={r[3]} root=({r[4].x:.3f},{r[4].y:.3f},{r[4].z:.3f}) tip=({r[5].x:.3f},{r[5].y:.3f},{r[5].z:.3f}) w_root[snout={r[6]:.2f},wh={r[7]:.2f}] w_tip[snout={r[8]:.2f},wh={r[9]:.2f}] rings~{r[10]}')
# animacion
print('ACTIONS vs huesos de cara/cabeza')
watch = ['Neck', 'Head', 'snout', 'whisker_L', 'whisker_R', 'lid.L', 'lid.R']
for a in bpy.data.actions:
    info = {}
    fcs = []
    try:
        for fc in a.fcurves: fcs.append(fc)
    except Exception:
        for lay in a.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    fcs.extend(cb.fcurves)
    for fc in fcs:
        dp = fc.data_path
        for bn in watch:
            if dp.startswith(f'pose.bones["{bn}"].'):
                vals = [k.co[1] for k in fc.keyframe_points]
                if not vals: continue
                prop = dp.split('.')[-1]
                s = info.setdefault(bn, {}).setdefault(prop, [1e9, -1e9, 0])
                s[0] = min(s[0], min(vals)); s[1] = max(s[1], max(vals)); s[2] += len(vals)
    print(' ', a.name, 'frames', tuple(int(x) for x in a.frame_range), 'fcurves', len(fcs))
    for bn in watch:
        if bn in info:
            if 'rotation_quaternion' in info[bn]:
                # rango angular aprox del quaternion: 2*acos(|w|) de w min
                wmin = info[bn]['rotation_quaternion'][0]
                print(f'     {bn}: quat w_min={wmin:.4f} (max ang~{math.degrees(2*math.acos(min(1, abs(wmin)))):.1f} deg) keys={sum(v[2] for v in info[bn].values())}')
            else:
                print(f'     {bn}: {{ {", ".join(k + "[" + format(v[0], ".3f") + ".." + format(v[1], ".3f") + "]" for k, v in info[bn].items())} }}')
print('rotation_mode', {bn: arm.pose.bones[bn].rotation_mode for bn in watch})
