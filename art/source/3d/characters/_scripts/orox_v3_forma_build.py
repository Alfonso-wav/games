# T-209.0 - Orox v3, estudio de FORMA: 3 variantes de cabeza y torso (colecciones A, B, C).
# Uso: blender.exe -b --python orox_v3_forma_build.py -- [--save art/source/3d/characters/orox_v3_forma.blend]
# Proceso propio sin interfaz (L-077). Construye de cero con las cotas del brief v2 (T-145.1): cabeza 0,56 m de alto,
# 0,50 de ancho y 0,46 de fondo; hombros 0,42; torso 0,24 de fondo; hombro izquierdo (+X) 0,02 m mas bajo. Frente = -Y, 1 u = 1 m.
# (mole_v2.blend resulto ser la escena del Tento, no el Orox; no se toca. Las cotas salen del brief y de orox_v2.blend.)
# Tecnica: loft de anillos superelipticos (exponente 2,4-3,0 = punto intermedio entre ovalo y caja) + desplazamientos
# anatomicos (craneo, nariz, pomulos, mandibula) + pliegues/costuras + cuencas oculares reales + ojos esfericos incrustados.
import bpy, bmesh, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d): return argv[argv.index(k) + 1] if k in argv else d
SAVE = arg("--save", r"./art/source/3d/characters/orox_v3_forma.blend")
N = 144            # vertices por anillo
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- utilidades
def pchip(keys):
    zs = np.array([k[0] for k in keys], float); vs = np.array([k[1] for k in keys], float)
    h = np.diff(zs); d = np.diff(vs) / h; m = np.zeros_like(vs)
    m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / (d[:-1] + d[1:] + 1e-12), 0)
    m[0], m[-1] = d[0], d[-1]
    def f(z):
        z = np.clip(z, zs[0], zs[-1]); i = np.clip(np.searchsorted(zs, z) - 1, 0, len(h) - 1); t = (z - zs[i]) / h[i]
        return (2*t**3 - 3*t**2 + 1) * vs[i] + (t**3 - 2*t**2 + t) * h[i] * m[i] + (-2*t**3 + 3*t**2) * vs[i+1] + (t**3 - t**2) * h[i] * m[i+1]
    return f

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def gau(x, c, s): return np.exp(-((x - c) / s) ** 2)
def snoise(P, scale, seed, m=6):
    rs = np.random.RandomState(seed); out = np.zeros(len(P))
    for _ in range(m):
        k = rs.normal(size=3); k = k / np.linalg.norm(k) * scale * rs.uniform(0.7, 1.3)
        out += np.sin(P @ k + rs.uniform(0, 6.28))
    return out / np.sqrt(m / 2)

# ---------------------------------------------------------------- perfiles (z -> valor)
PROF = {
 "A": dict(  # tela tecnica ajustada: cuello fino, mandibula estrecha, hombros caidos suaves
  hw=[(.50,.085),(.53,.135),(.58,.152),(.66,.172),(.74,.203),(.77,.207),(.80,.196),(.83,.166),(.86,.130),(.89,.114),(.93,.130),(.98,.168),(1.06,.208),(1.14,.238),(1.20,.250),(1.30,.250)],
  yc=[(.50,0),(.66,0),(.74,-.005),(.80,-.02),(.84,-.045),(.88,-.07),(.93,-.085),(.98,-.09),(1.10,-.09),(1.20,-.08),(1.30,-.075)],
  ry=[(.50,.09),(.53,.115),(.58,.12),(.66,.123),(.74,.125),(.80,.12),(.84,.105),(.88,.092),(.91,.105),(.95,.15),(1.0,.185),(1.08,.213),(1.16,.226),(1.24,.226),(1.32,.22)],
  n=[(.50,3.0),(.80,3.0),(.86,2.5),(.90,2.4),(1.0,2.55),(1.1,2.7),(1.2,2.6),(1.3,2.5)], zd=1.20, p=2.3,
  ex=.088, ez=1.125, dmax=.050, ws=.55),
 "B": dict(  # neopreno con volumen de craneo: capucha-cuello corta y gruesa, hombros mas anchos y altos
  hw=[(.50,.09),(.53,.14),(.60,.16),(.70,.19),(.76,.212),(.80,.208),(.83,.188),(.86,.152),(.89,.134),(.93,.142),(.98,.176),(1.06,.212),(1.14,.238),(1.20,.250),(1.30,.250)],
  yc=[(.50,0),(.66,0),(.74,-.005),(.80,-.015),(.86,-.04),(.90,-.065),(.95,-.082),(1.0,-.09),(1.10,-.09),(1.20,-.08),(1.30,-.075)],
  ry=[(.50,.09),(.53,.115),(.60,.122),(.70,.125),(.78,.125),(.83,.115),(.87,.105),(.90,.115),(.95,.155),(1.0,.19),(1.08,.215),(1.16,.228),(1.24,.228),(1.32,.222)],
  n=[(.50,2.7),(.80,2.8),(.86,2.6),(.90,2.5),(1.0,2.6),(1.1,2.75),(1.2,2.7),(1.3,2.55)], zd=1.20, p=2.3,
  ex=.092, ez=1.130, dmax=.052, ws=1.0),
 "C": dict(  # hombros muy caidos, cuello marcado, cabeza adelantada y menos mandibula
  hw=[(.50,.085),(.53,.13),(.58,.148),(.66,.175),(.72,.200),(.745,.205),(.775,.18),(.80,.145),(.825,.112),(.85,.093),(.90,.087),(.94,.092),(.97,.118),(1.0,.15),(1.06,.19),(1.14,.226),(1.20,.238),(1.30,.238)],
  yc=[(.50,0),(.72,-.01),(.80,-.02),(.85,-.03),(.90,-.04),(.95,-.07),(1.0,-.09),(1.10,-.09),(1.20,-.08),(1.30,-.075)],
  ry=[(.50,.09),(.58,.115),(.66,.12),(.72,.12),(.78,.108),(.82,.092),(.85,.082),(.90,.08),(.94,.09),(.97,.125),(1.0,.17),(1.08,.205),(1.16,.22),(1.30,.215)],
  n=[(.50,3.0),(.78,3.0),(.85,2.3),(.92,2.3),(1.0,2.5),(1.1,2.6),(1.2,2.55),(1.3,2.5)], zd=1.20, p=2.3,
  ex=.085, ez=1.120, dmax=.050, ws=.45),
}
ZT = 1.40

def build_loft(pr):
    f_hw, f_yc, f_ry, f_n = (pchip(pr[k]) for k in ("hw", "yc", "ry", "n"))
    zd = pr["zd"]
    zs = list(np.arange(0.50, zd, 0.006)) + list(zd + (ZT - zd) * np.sin(np.linspace(0, math.pi / 2 * 0.985, 26)))
    th = np.arange(N) * 2 * math.pi / N; c, s = np.cos(th), np.sin(th)
    V = []
    for z in zs:
        dome = 1.0 if z <= zd else (1 - ((z - zd) / (ZT - zd)) ** pr["p"]) ** (1 / pr["p"])
        hw, yc, ry, n = float(f_hw(z)) * dome, float(f_yc(z)), float(f_ry(z)) * dome, float(f_n(z))
        e = 2.0 / n
        x = hw * np.sign(c) * np.abs(c) ** e; y = yc + ry * np.sign(s) * np.abs(s) ** e
        V.append(np.stack([x, y, np.full(N, z)], 1))
    V = np.concatenate(V); R = len(zs)
    V = np.vstack([V, [[0, 0, zs[0]], [0, float(f_yc(zd)), ZT]]]); cb, ca = R * N, R * N + 1
    F = []
    for i in range(R - 1):
        for k in range(N):
            k2 = (k + 1) % N
            F.append((i*N + k, i*N + k2, (i+1)*N + k2, (i+1)*N + k))
    for k in range(N):
        k2 = (k + 1) % N
        F.append((cb, k2, k)); F.append(((R-1)*N + k, (R-1)*N + k2, ca))
    return V, F

# ---------------------------------------------------------------- relieve: craneo, sockets, pliegues, costuras
def skull(P, ws):
    x, y, z = P.T; d = np.zeros(len(x))
    def b(c, s, a): return a * np.exp(-(((x - c[0]) / s[0]) ** 2 + ((y - c[1]) / s[1]) ** 2 + ((z - c[2]) / s[2]) ** 2))
    d += b((0, -.30, 1.12), (.020, .05, .05), .012) + b((0, -.30, 1.04), (.028, .05, .028), .022)       # puente y punta de la nariz
    d += b((0, -.28, .93), (.055, .06, .03), .018)                                                        # menton
    for sx in (1, -1):
        d += b((sx*.09, -.29, 1.195), (.085, .06, .022), .014)                                            # arco superciliar
        d += b((sx*.135, -.26, 1.035), (.05, .07, .04), .016)                                             # pomulo
        d += b((sx*.235, -.12, 1.19), (.04, .09, .07), -.011)                                             # sien
        d += b((sx*.175, -.08, .985), (.04, .08, .05), .011)                                              # maseteros
        d += b((sx*.20, .06, 1.05), (.05, .06, .06), -.006)                                               # detras de la oreja
    d += b((0, .13, 1.2), (.11, .06, .07), .012)                                                          # occipucio
    return d * ws

def sockets(P, ex, ez, dmax, tilt=math.radians(14), lip=.016):
    x, y, z = P.T; d = np.zeros(len(x)); wf = ss(-.05, -.15, y)
    for sx in (1, -1):
        u = (x - sx * ex) * sx; v = z - ez
        a = u * math.cos(tilt) + v * math.sin(tilt); bb = -u * math.sin(tilt) + v * math.cos(tilt)   # exterior mas alto: mirada dura
        rho = np.sqrt((a / .060) ** 2 + (bb / .046) ** 2)
        up = ss(-.2, .5, bb / .046)
        d += wf * (-dmax * np.exp(-rho ** 4) + lip * (0.55 + 0.45 * up) * np.exp(-((rho - 1.28) / .30) ** 2))
    return d

def seams_groove(s, w=.0045, depth=.006, tape=.003):
    return -depth * np.exp(-(s / w) ** 2) + tape * (np.exp(-((s - 2.3 * w) / w) ** 2) + np.exp(-((s + 2.3 * w) / w) ** 2))

def relief(name, P, Nn, pr):
    x, y, z = P.T; d = skull(P, pr["ws"]); wf = ss(-.05, -.15, y)
    n1, n2, n3 = snoise(P, 38, 11), snoise(P, 11, 12, 5), snoise(P, 90, 13, 8)
    d += 0.0016 * n3                                         # imperfeccion fina
    if name == "A":
        for sx in (1, -1):                                   # arrugas de tension radiales desde el ojo (tela tirante)
            dx, dz = x - sx * pr["ex"], z - pr["ez"]; dist = np.hypot(dx, dz); ang = np.arctan2(dz, dx * sx)
            d += wf * np.exp(-(dist / .21) ** 2) * ss(.06, .10, dist) * .0050 * np.sin(ang * 9 + 2.4 * n2)
        s1 = z - (1.062 - .10 * x)                           # borde del velo bajo los ojos (capa superpuesta)
        d += ss(0.14, -0.02, y) * (.011 * ss(.014, -.010, s1) + .004 * gau(s1, 0, .008)) * ss(.85, .95, z)
        s2 = z - (1.238 + .04 * x)                           # banda de frente envuelta alrededor de toda la cabeza
        d += .009 * ss(-.058, -.050, s2) * (1 - ss(-.004, 0.0, s2)) + .003 * gau(s2, -.002, .006)
        m = ss(.80, .84, z) * ss(.98, .93, z)                # tela acumulada en el cuello
        d += m * .0038 * np.sin(z * 2 * math.pi / .031 + 3.2 * n1) * (0.6 + 0.4 * n2)
        s3 = x * .55 + z * .83                               # pliegues diagonales de pecho
        d += ss(.5, .58, z) * ss(.82, .72, z) * ss(.06, -.04, y) * .0075 * np.sin(s3 * 2 * math.pi / .05 + 1.5 * n2)
        d += ss(.70, .76, z) * ss(.86, .80, z) * .006 * np.sin(np.arctan2(y + .03, x) * 12 + 2 * n2) * ss(.1, .17, np.hypot(x, y + .03))   # pliegues del hombro hacia el cuello
        d += .004 * n1 * ss(.6, .9, z)
    elif name == "B":
        crown = np.maximum(ss(1.20, 1.235, z), ss(-.02, .04, y) * ss(.92, .98, z))
        d += crown * seams_groove(x)                                                   # costura sagital
        sc = y - .02 - .30 * (z - 1.20)                                                # costura coronal que pasa tras la oreja
        d += ss(.95, 1.02, z) * ss(1.34, 1.30, z) * seams_groove(sc)
        sb = z - (1.248 + .05 * x)                                                     # costura de la frente
        d += ss(.1, -.02, y) * seams_groove(sb)
        d += ss(.88, .93, z) * (1 - ss(.0, .06, y)) * 0 + .011 * gau(z, .885, .018) + seams_groove(z - .855) * ss(.1, .0, y * 0 + 0.1)  # cuello: rollo y costura
        front = ss(.04, -.04, y) * ss(.50, .58, z) * ss(.80, .74, z)
        for sx in (1, -1): d += front * seams_groove(abs(x) - .075) * 1.0 * (1 if sx == 1 else 0)   # costuras verticales de pecho
        d += ss(.04, -.04, y) * ss(.52, .58, z) * seams_groove(z - (.78 - .10 * abs(x))) * ss(.9, .84, z)            # canesu de hombro
        d += seams_groove(abs(x) - .195) * ss(.52, .60, z) * ss(.80, .74, z) * (1 - front * 0)                   # costura lateral
        d += .003 * n1 * ss(.5, .9, z)
    else:
        d += .0045 * n1 * ss(.5, .9, z) + .0025 * n2                                    # sag suave de capucha holgada
        for z0, a in ((.832, .010), (.874, .009), (.914, .011)):                       # braga enrollada alrededor del cuello
            d += a * gau(z, z0 + .004 * n2, .012) * (1 + .35 * n1)
        sx_ = np.abs(x); m = ss(.72, .78, z) * ss(.86, .80, z) * ss(.05, .11, sx_)
        d += m * .007 * np.sin(sx_ * 70 + 2.5 * n2) * (1 - ss(.15, .2, sx_))           # cuerdas del trapecio hacia el hombro
        d += ss(.5, .58, z) * ss(.74, .66, z) * ss(.06, -.04, y) * .006 * np.sin((x * .5 + z * .85) * 2 * math.pi / .06 + 2 * n2)
    d += sockets(P, pr["ex"], pr["ez"], pr["dmax"])
    return d

def post(P, name):
    P = P.copy(); x, y, z = P.T
    z -= .02 * ss(.06, .20, x) * ss(.92, .80, z)                    # hombro izquierdo (+X) 2 cm mas bajo
    if name == "C":                                                  # cabeza adelantada 7 grados
        P = tilt(P, math.radians(7))
    return P
def tilt(P, ang):
    P = P.copy(); piv_y, piv_z = -.01, .86; w = ss(.84, .98, P[:, 2]) * ang
    dy, dz = P[:, 1] - piv_y, P[:, 2] - piv_z
    P[:, 1] = piv_y + dy * np.cos(w) - dz * np.sin(w); P[:, 2] = piv_z + dy * np.sin(w) + dz * np.cos(w)
    return P

# ---------------------------------------------------------------- materiales provisionales
def mat_cloth(name, kind):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nd = nt.nodes; L = nt.links.new
    b = next(n for n in nd if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.82; b.inputs["Specular IOR Level"].default_value = 0.12
    tc = nd.new("ShaderNodeTexCoord"); mp = nd.new("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs["Vector"])
    def noise(sc, det=6, rough=.6):
        n = nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = rough
        L(mp.outputs["Vector"], n.inputs["Vector"]); return n
    def wave(sc, direction, dist=1.0):
        w = nd.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = direction; w.inputs["Scale"].default_value = sc
        w.inputs["Distortion"].default_value = dist; w.inputs["Detail"].default_value = 2; L(mp.outputs["Vector"], w.inputs["Vector"]); return w
    def mix(a, bb, f):
        n = nd.new("ShaderNodeMath"); n.operation = "ADD"; L(a, n.inputs[0]); L(bb, n.inputs[1]); return n
    # color: albedo 0,03 con variacion de +-0,012 (manchas de uso)
    nv = noise(7, 4); cr = nd.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.022, .022, .024, 1); cr.color_ramp.elements[1].color = (.040, .040, .043, 1)
    L(nv.outputs["Fac"], cr.inputs["Fac"]); L(cr.outputs["Color"], b.inputs["Base Color"])
    bump = nd.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.002
    if kind == "weave":      # tela tecnica: trama cruzada
        wx, wy, nf = wave(240, "X", .6), wave(240, "Y", .6), noise(500, 2)
        h = mix(wx.outputs["Fac"], wy.outputs["Fac"], .5); h2 = mix(h.outputs[0], nf.outputs["Fac"], .5); L(h2.outputs[0], bump.inputs["Height"]); bump.inputs["Strength"].default_value = 0.55
    elif kind == "pores":    # neopreno: poro cerrado
        v = nd.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 330; L(mp.outputs["Vector"], v.inputs["Vector"])
        nf = noise(26, 3); h = mix(v.outputs["Distance"], nf.outputs["Fac"], .5); L(h.outputs[0], bump.inputs["Height"]); bump.inputs["Strength"].default_value = 0.6
    else:                    # punto: filas de malla + fibra
        w = wave(120, "Z", 2.5); nf = noise(380, 4); h = mix(w.outputs["Fac"], nf.outputs["Fac"], .5); L(h.outputs[0], bump.inputs["Height"]); bump.inputs["Strength"].default_value = 0.7
    L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def mat_eye(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nd = nt.nodes; L = nt.links.new
    b = next(n for n in nd if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0.01, 1); b.inputs["Roughness"].default_value = 0.10; b.inputs["Specular IOR Level"].default_value = 0.6
    lw = nd.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    cr = nd.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.03, 0.10, 1.25, 1)    # centro: azul neon compensado para AgX
    cr.color_ramp.elements[1].color = (0.0, 0.0, 0.35, 1)      # borde azul profundo: da volumen de esfera
    L(lw.outputs["Facing"], cr.inputs["Fac"]); L(cr.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.2
    m["token_color"] = "#2364FF (azul neon provisional; color de escena compensado para AgX)"
    return m

# ---------------------------------------------------------------- construccion
def mk_obj(name, V, F, coll, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update()
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons)); me.update()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); me.materials.append(mat); return o

def ribbon(p0, length, width, sway, side):
    u = np.linspace(0, 1, 18); V = []; F = []
    cx = p0[0] + side * (.03 + .09 * u + sway * np.sin(u * 2.4)); cy = p0[1] + .05 * u ** 1.5; cz = p0[2] - length * u
    w = width * (1 - .25 * u)
    for i in range(len(u)):
        for sx in (-1, 0, 1): V.append((cx[i] + sx * w[i] / 2, cy[i] - .004 * (1 - sx * sx) + .006 * u[i] * sx * side, cz[i]))
    for i in range(len(u) - 1):
        for j in range(2): F.append((i*3 + j, i*3 + j + 1, (i+1)*3 + j + 1, (i+1)*3 + j))
    return V, F

stats = {}
eye_sphere_R = 0.036
for name in ("A", "B", "C"):
    pr = PROF[name]; coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(coll)
    V0, F = build_loft(pr)
    me = bpy.data.meshes.new("tmp"); me.from_pydata([tuple(v) for v in V0], [], F); me.update()
    Nn = np.array([tuple(v.normal) for v in me.vertices]); bpy.data.meshes.remove(me)
    nS = len(V0)
    # 1) relieve sin sockets para raycast del ojo
    pr2 = dict(pr); pr2["dmax"] = 0
    # (sockets con dmax 0 y lip 0 no cambian nada; el lip se anula aparte)
    Pbase = V0.copy()
    d_nosock = relief(name, V0, Nn, dict(pr, dmax=0.0)) - sockets(V0, pr["ex"], pr["ez"], 0.0)
    P_pre = V0 + Nn * d_nosock[:, None]
    bvh = BVHTree.FromPolygons([tuple(v) for v in P_pre], [tuple(f) for f in F if len(f) == 4])
    d_all = relief(name, V0, Nn, pr)
    P_fin = post(V0 + Nn * d_all[:, None], name)
    mat_body = mat_cloth(f"ms_orox_v3_{name}_" + {"A": "fabric", "B": "neoprene", "C": "knit"}[name], {"A": "weave", "B": "pores", "C": "knit"}[name])
    body = mk_obj(f"Orox_v3_{name}_body", P_fin, F, coll, mat_body)
    # 2) ojos: esferas incrustadas, centro 0,036 por detras del plano de la cara => casquete a ras
    for side, sx in (("L", 1), ("R", -1)):
        hit = bvh.ray_cast(Vector((sx * pr["ex"], -1.0, pr["ez"])), Vector((0, 1, 0)))
        sy = hit[0].y if hit[0] is not None else -.30
        c = np.array([[sx * pr["ex"], sy + 0.036, pr["ez"]]]); c = post(c, name)[0]
        bm = bmesh.new(); r = bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=eye_sphere_R)
        for v in bm.verts: v.co += Vector(c)
        me2 = bpy.data.meshes.new(f"Orox_v3_{name}_eye_{side}"); bm.to_mesh(me2); bm.free()
        me2.polygons.foreach_set("use_smooth", [True] * len(me2.polygons)); me2.update()
        eo = bpy.data.objects.new(f"Orox_v3_{name}_eye_{side}", me2); coll.objects.link(eo); me2.materials.append(mat_eye(f"ms_orox_v3_eye_{name}_{side}"))
    extra = 0
    if False:                                                      # nudo y dos colas asimetricas (0,28 y 0,22 m) en la nuca
        k0 = np.array([0.0, 0.135, 1.00]); k0 = post(k0[None], name)[0]
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=.034)
        for v in bm.verts: v.co = Vector((v.co.x * 1.2, v.co.y * .9, v.co.z * .8)) + Vector(k0) + Vector((0, .02, 0))
        mk = bpy.data.meshes.new("Orox_v3_C_knot"); bm.to_mesh(mk); bm.free(); mk.polygons.foreach_set("use_smooth", [True]*len(mk.polygons))
        ko = bpy.data.objects.new("Orox_v3_C_knot", mk); coll.objects.link(ko); mk.materials.append(mat_body)
        for i, (ln, sd) in enumerate(((.28, 1), (.22, -1))):
            Vt, Ft = ribbon(k0 + np.array([0, .02, -.01]), ln, .055, .018, sd); to = mk_obj(f"Orox_v3_C_tail_{i+1}", Vt, Ft, coll, mat_body)
    bb = np.array(P_fin)
    stats[name] = dict(tris=sum(len(f) - 2 for f in F), verts=len(V0), bbox=[tuple(np.round(bb.min(0), 3)), tuple(np.round(bb.max(0), 3))])
    for o in coll.objects:
        for p in o.data.polygons: p.use_smooth = True
for k, v in stats.items(): print("STAT", k, v, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=SAVE)
print("SAVED", SAVE, flush=True)
