# T-630.5d paso 4: pliegues de volumen en el pantalon (desplaza vertices hacia fuera, misma topologia/UV/pesos) y exporta el npz para las texturas
# (aux del npz viejo de 5a por vertice mas cercano; los tirantes nuevos traen su propio aux). Lee stage1.blend, escribe stage2.blend y t5d/t5_tris.npz. Reentrante.
import bpy, math, json, shutil, numpy as np
from mathutils import Vector, kdtree
M = 0.001; W = "C:/Users/usuario/humano_lab/t5d/"; OLD = "C:/Users/usuario/humano_lab/t5/"
bpy.ops.wm.open_mainfile(filepath=W + "stage1.blend")
rig = bpy.data.objects['TinyHuman_body.rig']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
O = lambda n: bpy.data.objects[n]
# ---- pliegues del pantalon (solo hacia fuera; amplitud en mm). Longitud de onda >= 3,5 mm: la arista es de 1,3 mm.
def g(z, c, w): return math.exp(-((z - c) / w) ** 2)
def fold(co, n):
    x, y, z = co[0] / M, co[1] / M, co[2] / M; sx = 1 if x > 0 else -1; ax = abs(x)
    back = max(0.0, n.y); front = max(0.0, -n.y); side = abs(n.x); inner = max(0.0, -n.x * sx)
    d = 0.0
    # detras de la rodilla: dos pliegues horizontales anchos y una arruga entre ellos
    d += 0.55 * back * (g(z, 25.6, 1.25) + 0.8 * g(z, 29.4, 1.3) + 0.35 * g(z, 27.5, 0.7))
    # a los lados de la rodilla: pliegues oblicuos
    d += 0.42 * side * (g(z + 0.9 * (y + 1), 27.2, 1.1) + g(z - 0.9 * (y + 1), 30.8, 1.1))
    # delante de la rodilla: una arruga suave de la tela estirada
    d += 0.25 * front * g(z, 28.3, 1.6)
    # entrepierna: arrugas que irradian en diagonal desde el cruce, solo en la cara interior/delante
    d += 0.50 * (0.6 * inner + 0.5 * front) * (g(z - 0.6 * (ax - 2.0), 45.5, 1.3) + 0.8 * g(z + 0.6 * (ax - 2.0), 41.5, 1.4))
    # holgura del muslo: abombado de tela suelta que se funde con la rodilla
    d += 0.42 * (0.5 + 0.5 * side) * g(z, 38.5, 5.0)
    # tela amontonada sobre la bota: dos aros bien marcados y un abombado general
    d += 0.62 * (g(z, 10.2, 1.1) + 0.9 * g(z, 13.4, 1.2) + 0.45 * g(z, 16.4, 1.3)) + 0.30 * g(z, 12.5, 4.0)
    # ruido de tela
    d += 0.10 * (math.sin(1.7 * x + 2.3 * z) * math.sin(2.1 * y - 1.3 * z)) * g(z, 24, 20)
    return max(0.0, d) * M
tr = O('outfit_trousers'); mw = tr.matrix_world; mi = mw.inverted(); me = tr.data; me.calculate_normals() if hasattr(me, 'calculate_normals') else None
mx = 0.0; sh = []
for v in me.vertices:
    p = mw @ v.co; n = (mw.to_3x3() @ v.normal).normalized(); dd = fold(p, n)
    if dd > 0: sh.append(dd)
    mx = max(mx, dd); v.co = mi @ (p + n * dd)
me.update(); print("pantalon: desplazamiento max %.2f mm, medio %.2f mm" % (mx / M, np.mean(sh) / M))
bpy.ops.wm.save_as_mainfile(filepath=W + "stage2.blend")
# ---- npz
oldD = np.load(OLD + "t5_tris.npz"); oldn = list(oldD['names']); GR = {0: ['outfit_jersey'], 1: ['outfit_trousers', 'outfit_boots', 'outfit_soles', 'outfit_lacing'],
    3: ['outfit_peto_front', 'outfit_peto_back', 'outfit_peto_ties', 'outfit_strap_L', 'outfit_strap_R', 'outfit_button', 'outfit_btnthread'],
    2: ['equip_hook', 'equip_lashing', 'equip_thimble', 'equip_thread', 'equip_winch']}
atl = {n: k for k, ns in GR.items() for n in ns}; objs = [O(n) for ns in GR.values() for n in ns]; names = sorted(o.name for o in objs)
P = []; U = []; N = []; X = []; I = []; A = []
for o in objs:
    me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active.data
    ax = np.zeros((len(me.vertices), 3), np.float32); newaux = 'aux' in me.attributes and o.name.startswith('outfit_strap')
    if newaux: me.attributes['aux'].data.foreach_get('vector', ax.reshape(-1))
    else:
        k = oldn.index(o.name); sel = np.where(oldD['I'] == k)[0]; pp = oldD['P'][sel].reshape(-1, 3); xx = oldD['X'][sel].reshape(-1, 3)
        kd = kdtree.KDTree(len(pp))
        for i, q in enumerate(pp): kd.insert(Vector(q), i)
        kd.balance(); far = 0.0
        for v in me.vertices:
            co, i, d = kd.find(v.co / M); ax[v.index] = xx[i]; far = max(far, d)
        print("aux", o.name, "dist max al vertice viejo %.2f mm" % far)
    for t in me.loop_triangles:
        P.append([me.vertices[v].co * 1000 for v in t.vertices]); N.append([me.vertices[v].normal.normalized() for v in t.vertices])
        U.append([uv[l].uv[:] for l in t.loops]); X.append([ax[v] for v in t.vertices]); I.append(names.index(o.name)); A.append(atl[o.name])
np.savez(W + "t5_tris.npz", P=np.array(P, np.float32), U=np.array(U, np.float32), N=np.array(N, np.float32), X=np.array(X, np.float32), I=np.array(I), A=np.array(A), names=np.array(names))
shutil.copy(OLD + "t5_joints.json", W + "t5_joints.json"); print("npz tris", len(P), [int((np.array(A) == k).sum()) for k in range(4)])
