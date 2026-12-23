# T-145.4c - medidas de los retoques de Carla sobre orox_v2.blend (solo lectura, Blender sin interfaz)
# blender.exe -b art/source/3d/characters/orox_v2.blend --python orox_v2c_verify.py
import bpy, bmesh, math
from mathutils import Vector
ob = bpy.data.objects["Orox_body"]; me = ob.data
gi = {g.name: g.index for g in ob.vertex_groups}
def vg(v): return {ob.vertex_groups[g.group].name for g in v.groups}
# 1) mandibula: vertices solo de 'head' (y de sus partes: head hull) -> ancho por altura
head = [v for v in me.vertices if "head" in vg(v)]
def width_at(zlo, zhi, parts=None):
    xs = [v.co.x for v in head if zlo <= v.co.z <= zhi]; return (max(xs) - min(xs)) if xs else None
print("ANCHO_CABEZA z0,84-0,85 (menton):", round(width_at(0.839, 0.851), 3), " z0,91:", round(width_at(0.905, 0.915), 3), " z1,12:", round(width_at(1.115, 1.125), 3))
# angulo del chaflan: en vista frontal, pendiente del borde lateral entre z 0,84 y 0,91 (solo el hull de la cabeza)
w0 = max(v.co.x for v in head if abs(v.co.z - 0.84) < 1e-3); w1 = max(v.co.x for v in head if abs(v.co.z - 0.91) < 6e-3)
print("CHAFLAN x(0,84)=%.3f x(0,91)=%.3f alto 0,07 -> %.1f grados sobre la vertical" % (w0, w1, math.degrees(math.atan2(w1 - w0, 0.07))))
# chaflan por normales: caras laterales de la cabeza entre z 0,84 y 0,92 que miran hacia fuera y abajo
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.normal_update()
for f in bm0.faces:
    c = f.calc_center_median(); n = f.normal
    if 0.845 < c.z < 0.915 and c.x > 0.15 and n.x > 0.6 and n.z < -0.2 and len(f.verts) <= 6 and abs(n.y) < 0.5:
        print("  cara chaflan  centro z=%.3f  normal=(%.2f,%.2f,%.2f)  inclinacion sobre la vertical %.1f grados" % (c.z, n.x, n.y, n.z, math.degrees(math.atan2(-n.z, n.x))))
# cota del mentón en vista frontal (maximo |x| de la cabeza entre z 0,84 y 0,86)
print("ANCHO_MENTON z0,84-0,86:", round(width_at(0.839, 0.861), 3))
def sil_x(z):
    """maximo x de la cabeza (vertices del grupo head del hull, sin pico ni colas) cortando las aristas con el plano z"""
    best = -9
    for e in me.edges:
        va, vb = me.vertices[e.vertices[0]], me.vertices[e.vertices[1]]
        if va.co.y > 0.0 and vb.co.y > 0.0 and (va.co.y > 0.15 or vb.co.y > 0.15): continue
        if "head" not in vg(va) or "head" not in vg(vb): continue
        za, zb = va.co.z, vb.co.z
        if (za - z) * (zb - z) <= 0 and za != zb:
            t = (z - za) / (zb - za); x = va.co.x + (vb.co.x - va.co.x) * t
            if x > best and -0.34 < va.co.y < 0.16: best = x
    return best
sx = [(z, sil_x(z)) for z in (0.841, 0.85, 0.86, 0.87, 0.88, 0.89, 0.90, 0.909)]
print("SILUETA_FRONTAL semiancho por z:", [(round(z, 3), round(x, 3)) for z, x in sx])
print("CHAFLAN silueta 0,85->0,91: %.1f grados sobre la vertical; alto del chaflan 0,06-0,07" % math.degrees(math.atan2(sx[-1][1] - sx[1][1], sx[-1][0] - sx[1][0])))
# costura frontal por normales de las dos caras centrales (angulo de cada plano respecto a la cara plana)
fn = [(f.calc_center_median(), f.normal) for f in bm0.faces if f.calc_center_median().y < -0.28 and abs(f.calc_center_median().x) < 0.1 and 1.0 < f.calc_center_median().z < 1.35 and f.normal.y < -0.8 and len(f.verts) > 3]
print("COSTURA caras centrales (x, ang del plano hacia fuera):", [(round(c.x, 3), round(math.degrees(math.atan2(n.x, -n.y)), 1)) for c, n in fn])
# 2) costura frontal: angulo diedro de la arista central de la cara (x ~ 0, y < -0.25, z 1.0-1.12), en grados de pliegue
bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
best = []
for e in bm.edges:
    a, b = e.verts
    if abs(a.co.x) < 1e-4 and abs(b.co.x) < 1e-4 and a.co.y < -0.28 and b.co.y < -0.28 and len(e.link_faces) == 2 and 0.92 < a.co.z < 1.40 and 0.92 < b.co.z < 1.40:
        best.append(math.degrees(e.calc_face_angle()))
print("COSTURA_FRONTAL pliegue (grados, entre las dos caras):", [round(x, 1) for x in best], " por lado ~", [round(x / 2, 1) for x in best])
# 3) pico: alto de la base y del arranque de tiras; perfil aserrado (conteo de picos del borde inferior en perfil)
beak = [v for v in me.vertices if "head" in vg(v) and v.co.y > 0.06 and 0.85 < v.co.z < 1.0 and abs(v.co.x) < 0.11 and v.co.y > 0.062]
import numpy as np
ys = np.array([v.co.y for v in beak]); zs = np.array([v.co.z for v in beak])
print("PICO largo (y max - raiz en nuca 0,095):", round(ys.max() - 0.095, 3), " punta y=", round(ys.max(), 3))
for y in (0.07, 0.12, 0.17, 0.185, 0.20):
    sel = np.abs(ys - y) < 0.004
    if sel.any(): print("  alto del pico a y=%.3f: %.3f m (z %.3f..%.3f)" % (y, zs[sel].max() - zs[sel].min(), zs[sel].min(), zs[sel].max()))
# borde inferior en perfil: z minimo por rebanadas de 1 cm
prof = []
for y0 in np.arange(0.18, ys.max() + 0.005, 0.01):
    sel = (ys >= y0) & (ys < y0 + 0.01)
    if sel.any(): prof.append((round(float(y0), 3), round(float(zs[sel].min()), 3)))
print("PERFIL_BORDE_INFERIOR (y, zmin):", prof)
lo = [z for _, z in prof]; peaks = sum(1 for i in range(1, len(lo) - 1) if lo[i] < lo[i - 1] - 0.003 and lo[i] <= lo[i + 1] + 0.0)
print("DIENTES_VISIBLES_DE_PERFIL (minimos locales del borde inferior):", peaks)
# 4) tic ojo izquierdo
oL = bpy.data.objects["Orox_eye_L"]; oR = bpy.data.objects["Orox_eye_R"]
print("SHAPE_KEYS L:", [(k.name, k.value) for k in oL.data.shape_keys.key_blocks], " R:", [(k.name, k.value) for k in oR.data.shape_keys.key_blocks])
print("PROP eye_tic L:", oL.get("eye_tic"), " R:", oR.get("eye_tic"))
def emis(mn):
    b = next(n for n in bpy.data.materials[mn].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); return round(b.inputs["Emission Strength"].default_value, 3)
dg0 = bpy.context.evaluated_depsgraph_get()
print("REPOSO emision L/R nucleo:", emis("ms_orox_eye_L"), emis("ms_orox_eye_R"), " borde:", emis("ms_orox_eye_edge_L"), emis("ms_orox_eye_edge_R"))
def zext(o):
    d = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(d); m = e.to_mesh(); zz = [v.co.z for v in m.vertices]; r = max(zz) - min(zz); e.to_mesh_clear(); return round(r, 4)
print("REPOSO altura ojo L/R:", zext(oL), zext(oR))
oL["eye_tic"] = 1.0; oL.data.shape_keys.key_blocks["eye_tic"].value = 1.0; bpy.context.view_layer.update()
print("TIC=1 emision L nucleo/borde:", emis("ms_orox_eye_L"), emis("ms_orox_eye_edge_L"), " R:", emis("ms_orox_eye_R"), " altura ojo L:", zext(oL))
