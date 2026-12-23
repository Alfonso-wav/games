# Exporta triangulos, UV, posiciones y normales (REST, mm) para generar texturas con numpy. Reentrante.
import bpy, numpy as np, json
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/work/oc_b.blend")
objs = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith('outfit_') or o.name.startswith('equip_'))]
names = sorted(o.name for o in objs); print("objs", names)
P=[];U=[];N=[];I=[];A=[]
for o in objs:
    me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active.data
    mw = o.matrix_world; mn = mw.to_3x3()
    idx = names.index(o.name); atl = 0 if o.name.startswith('outfit_') else 1
    for t in me.loop_triangles:
        P.append([(mw @ me.vertices[v].co) * 1000 for v in t.vertices]); N.append([(mn @ me.vertices[v].normal).normalized() for v in t.vertices])
        U.append([uv[l].uv[:] for l in t.loops]); I.append(idx); A.append(atl)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
J = {}
for b in arm.data.bones:
    if any(k in b.name for k in ('lowerarm', 'calf', 'lowerleg')): J[b.name] = [c * 1000 for c in b.head_local]
print("joints", J)
np.savez("C:/Users/usuario/humano_lab/work/oc_tris.npz", P=np.array(P, dtype=np.float32), U=np.array(U, dtype=np.float32), N=np.array(N, dtype=np.float32), I=np.array(I), A=np.array(A), names=np.array(names))
json.dump(J, open("C:/Users/usuario/humano_lab/work/oc_joints.json", "w"))
print("tris", len(P))
