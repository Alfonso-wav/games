# T-630.6c1 d06: agujeros de la coraza en los flancos, caras de mangas en el torso, geometria bufanda
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/_scripts/T-630.6b2/_work_common.blend")
ob = lambda n: bpy.data.objects[n]
for n in ('v4_coraza', 'v4_mangas', 'v4_rodete'):
    o = ob(n); bm = bmesh.new(); bm.from_mesh(o.data)
    bnd = [e for e in bm.edges if e.is_boundary]
    # componentes de borde
    seen = set(); comps = []
    for e in bnd:
        if e in seen: continue
        st = [e]; comp = []; seen.add(e)
        while st:
            x = st.pop(); comp.append(x)
            for v in x.verts:
                for e2 in v.link_edges:
                    if e2.is_boundary and e2 not in seen: seen.add(e2); st.append(e2)
        comps.append(comp)
    print("[B]", n, "faces", len(bm.faces), "bordes", len(bnd), "lazos", len(comps))
    for c in comps:
        ps = [v.co / MM for e in c for v in e.verts]
        print("   lazo n", len(c), "bbox", tuple(round(min(p[i] for p in ps), 1) for i in range(3)), tuple(round(max(p[i] for p in ps), 1) for i in range(3)))
    bm.free()
# caras de mangas dentro del torso
o = ob('v4_mangas'); me = o.data
cs = [(p.center / MM) for p in me.polygons]
inn = [c for c in cs if abs(c.x) < 12.0 and c.z < 60]
print("[M] caras mangas en torso (|x|<12,z<60)", len(inn), "de", len(cs))
if inn: print("   bbox", tuple(round(min(c[i] for c in inn), 1) for i in range(3)), tuple(round(max(c[i] for c in inn), 1) for i in range(3)))
# huesos: pose de reposo?
rig = ob('TinyHuman_body.rig')
print("[M] pose_position", rig.data.pose_position, "accion", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
for ph in ('thumb_01_l', 'hand_l', 'lowerarm_l', 'hand_r'):
    pb = rig.pose.bones[ph]; print("[M]", ph, tuple(round(c, 1) for c in (rig.matrix_world @ pb.head) / MM))
