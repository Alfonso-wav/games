# T-630.4 fase 3: exporta triangulos, UV, normales y atributo aux (REST, mm) de t4_b.blend para generar texturas con numpy.
# Atlas: 0 = jersey, 1 = resto de prendas, 2 = equipo. Reentrante.
import bpy, numpy as np, json
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t4/t4_b.blend")
objs = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith('outfit_') or o.name.startswith('equip_'))]
names = sorted(o.name for o in objs); print("objs", names)
P = []; U = []; N = []; I = []; A = []; X = []
for o in objs:
    me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active.data
    ax = np.zeros((len(me.vertices), 3), np.float32)
    if 'aux' in me.attributes: me.attributes['aux'].data.foreach_get('vector', ax.reshape(-1))
    mw = o.matrix_world; mn = mw.to_3x3()
    idx = names.index(o.name); atl = 2 if o.name.startswith('equip_') else (0 if 'jersey' in o.name else 1)
    for t in me.loop_triangles:
        P.append([(mw @ me.vertices[v].co) * 1000 for v in t.vertices]); N.append([(mn @ me.vertices[v].normal).normalized() for v in t.vertices])
        U.append([uv[l].uv[:] for l in t.loops]); X.append([ax[v] for v in t.vertices]); I.append(idx); A.append(atl)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
J = {b.name: [c * 1000 for c in b.head_local] for b in arm.data.bones if any(k in b.name for k in ('lowerarm', 'calf'))}
np.savez("C:/Users/usuario/humano_lab/t4/t4_tris.npz", P=np.array(P, dtype=np.float32), U=np.array(U, dtype=np.float32), N=np.array(N, dtype=np.float32),
         X=np.array(X, dtype=np.float32), I=np.array(I), A=np.array(A), names=np.array(names))
json.dump(J, open("C:/Users/usuario/humano_lab/t4/t4_joints.json", "w"))
print("tris", len(P), "atlas", [int((np.array(A) == k).sum()) for k in range(3)])
