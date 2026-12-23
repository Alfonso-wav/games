s = open('b10_common.py', encoding='utf-8').read()
# 1 rodete solo alrededor del cuello; el resto del yugo va a la coraza
s = s.replace("""    elif cz > 81.6:
        rod_f.append(p.index)
    elif cz >= 45.5:
        cor_f.append(p.index)""", """    elif cz > 81.6:
        cx, cy = (je.matrix_world @ p.center).x / MM, (je.matrix_world @ p.center).y / MM
        if math.hypot(cx - 0.3, cy - 0.8) < 6.6:
            rod_f.append(p.index)
        else:
            cor_f.append(p.index)
    elif cz >= 45.5:
        cor_f.append(p.index)""")
# 2 rodilleras curvas
a = s.index("# ---- rodilleras ----"); b = s.index("# ---- hombrera derecha ----")
knee = '''# ---- rodilleras (placas curvas pegadas a la pierna) ----
def wrap_plate(bm, tree, cfun, zc, hh, uw, off, thick, nu=7, nv=4, r0=8.0):
    outer, inner = [], []
    for i in range(nv + 1):
        z = zc + hh * (i / nv - 0.5) * 2 / 2 * 1.0
        z = zc - hh / 2 + hh * i / nv
        c = Vector(cfun(z)); c.z = z
        dist, pt = ray(tree, c + Vector((0, -r0, 0)), Vector((0, 1, 0)), r0 + 20)
        rho = (r0 - dist) if dist is not None else 4.5
        ro, ri = [], []
        for j in range(nu + 1):
            u = -uw / 2 + uw * j / nu
            ph = u / max(rho, 2.0)
            d = Vector((math.sin(ph), -math.cos(ph), 0))
            dd, pp = ray(tree, c + d * r0, -d, r0 + 20)
            rr = (r0 - dd) if dd is not None else rho
            ro.append(bm.verts.new(c + d * (rr + off + thick))); ri.append(bm.verts.new(c + d * (rr + off)))
        outer.append(ro); inner.append(ri)
    for i in range(nv):
        for j in range(nu):
            bm.faces.new((outer[i][j], outer[i][j + 1], outer[i + 1][j + 1], outer[i + 1][j]))
            bm.faces.new((inner[i][j], inner[i + 1][j], inner[i + 1][j + 1], inner[i][j + 1]))
    for i in range(nv):
        bm.faces.new((outer[i][0], outer[i + 1][0], inner[i + 1][0], inner[i][0]))
        bm.faces.new((outer[i][nu], inner[i][nu], inner[i + 1][nu], outer[i + 1][nu]))
    for j in range(nu):
        bm.faces.new((outer[0][j], inner[0][j], inner[0][j + 1], outer[0][j + 1]))
        bm.faces.new((outer[nv][j], outer[nv][j + 1], inner[nv][j + 1], inner[nv][j]))

bm = bmesh.new(); bs = bmesh.new(); bt = bmesh.new()
for s_, sx in (('l', 1), ('r', -1)):
    kn = bpos('calf_' + s_)
    cf = leg_c(s_)
    zc = kn.z + 0.5
    wrap_plate(bm, T_LEG, cf, zc, 13.0, 12.0, 0.25, 2.0, nu=8, nv=5)
    for j in (-1, 0, 1):
        wrap_plate(bt, T_LEG, cf, zc + j * 4.4, 3.0, 10.0, 2.2, 0.9, nu=6, nv=1)
    for dz in (-8.6, 8.6):
        cz = zc + dz
        loop_band(bs, T_LEG, cf(cz), (0, 0, 1), 0.5, 0.4, n=22, seg=6, ellip=2.5, r0=8)
new_obj('v4_rodilleras', bm, Mx['rubber'], C_COM, smooth=False)
new_obj('v4_rodilleras_tacos', bt, Mx['rubber_wear'], C_COM, smooth=False)
new_obj('v4_rodilleras_tiras', bs, Mx['leather'], C_COM)

'''
s = s[:a] + knee + s[b:]
# 3 hombrera
s = s.replace("dist, hit, nrm_h = ray_n(T_ALL, Vector((-7.5, 0.5, 115)), Vector((0, 0, -1)), 60)", "T_SH, _ = bvh_of([ob('TinyHuman_body'), coraza, mangas])\ndist, hit, nrm_h = ray_n(T_SH, Vector((-9.0, 0.5, 115)), Vector((0, 0, -1)), 60)")
# 4 hebilla marco
s = s.replace("box(bm, p + d * 1.4, (10, 8, 1.4), frame_from(d, (0, 0, 1)))", """fr_ = frame_from(d, (0, 0, 1))
for off_, sz_ in (((0, 3.5, 0), (10, 1.2, 1.4)), ((0, -3.5, 0), (10, 1.2, 1.4)), ((-4.4, 0, 0), (1.2, 8, 1.4)), ((4.4, 0, 0), (1.2, 8, 1.4)), ((0, 0, 0), (1.0, 6, 1.4))):
    box(bm, p + d * 1.4 + fr_ @ Vector(off_), sz_, fr_)""")
open('b10_common.py', 'w', encoding='utf-8').write(s)
