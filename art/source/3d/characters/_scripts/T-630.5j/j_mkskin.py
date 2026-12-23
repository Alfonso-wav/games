# genera j_skin.py (piel de head3) a partir de e_skin.py: parte de head2, cordones de quemadura en rayas tensas
D = "./art/source/3d/characters/_scripts/T-630.5j/"
s = open(D + "e_skin.py", encoding="utf8").read()
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old, s.count(old))
    s = s.replace(old, new)
rep('sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5e2")', 'sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5j")')
rep('bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v3d_head.blend")', 'bpy.ops.wm.open_mainfile(filepath=CH + "/tiny_human_v3d_head2.blend")')
rep('"tiny_human_v3d_head2_albedo"', '"tiny_human_v3d_head3_albedo"'); rep('"tiny_human_v3d_head2_normal"', '"tiny_human_v3d_head3_normal"'); rep('"tiny_human_v3d_head2_orm"', '"tiny_human_v3d_head3_orm"')
# --- campo de cordones: meridianos alrededor de un eje casi vertical que pasa por dentro de la cabeza (longitud de arco = espaciado uniforme sobre la piel)
pre = '''
MM = 1e-3 / S            # 1 mm en unidades viejas
_dv = np.array([0.10, 0.25, -1.0]); _dv /= np.linalg.norm(_dv)
_u = np.cross(_dv, [0.0, 1.0, 0.0]); _u /= np.linalg.norm(_u); _v = np.cross(_dv, _u)
_sub = P[::24, ::24].reshape(-1, 3).astype(np.float64); _bm = burn_disp(_sub[:, 0], _sub[:, 1], _sub[:, 2]) > 0.5
_cen = _sub[_bm].mean(0); AXC = np.array([0.0, _cen[1] + 0.0 * MM, _cen[2]])      # eje por dentro de la cabeza (x=0)
log("quemadura centroide mm", (_cen * S * 1e3).round(2), "texels", int(_bm.sum()))
def arcs(X, Y, Z):
    qx, qy, qz = X - AXC[0], Y - AXC[1], Z - AXC[2]
    a = qx * _u[0] + qy * _u[1] + qz * _u[2]; b = qx * _v[0] + qy * _v[1] + qz * _v[2]; t = qx * _dv[0] + qy * _dv[1] + qz * _dv[2]
    R = np.hypot(a, b); th = np.arctan2(b, a); return R * th, t, R
def stripe(ph, w): return np.exp(-((ph - np.floor(ph) - 0.5) / w) ** 2)
'''
rep("def paint(r0, r1):", pre + "def paint(r0, r1):")
old_start = s.index("    def ridge(f, off, w)")
old_end = s.index("    cord_h = cord *")
new = '''    arc, tt, RR = arcs(X, Y, Z)
    wp = 0.30 * (fb(X, Y, Z, 1.0 / (5.0 * MM), 2, 31.0) - 0.5) * 2 + 0.12 * (fb(X, Y, Z, 1.0 / (2.2 * MM), 1, 33.0) - 0.5) * 2      # ondulacion suave: gradiente < base, sin lazos cerrados
    sp1 = 1.15 * MM; sp2 = 1.9 * MM
    str1 = sm(0.30, 0.62, vn(arc / (1.6 * MM) + 2.0, tt / (7.0 * MM) + 5.0, 3.3)) * (0.55 + 0.45 * sm(0.3, 0.7, fb(X, Y, Z, 1.0 / (3.0 * MM), 2, 35.0)))    # tramos largos a lo largo de d
    c1 = stripe(arc / sp1 + wp, 0.15) * str1
    ang2 = math.radians(25.0); ph2 = (arc * math.cos(ang2) + tt * math.sin(ang2)) / sp2 + 0.8 * wp + 0.37
    str2 = sm(0.50, 0.75, vn(arc / (1.8 * MM) - 4.0, tt / (5.0 * MM), 8.1))
    c2 = 0.40 * stripe(ph2, 0.14) * str2
    zone_c = 1 - sm(0.55, 0.70, fb(X, Y, Z, 46, 2, 51.0))
    cord = np.clip(c1 + c2, 0, 1) * (0.15 + 0.85 * zone_c)
'''
s = s[:old_start] + new + s[old_end:]
rep("h += burn * (0.040 * cord_h", "h += burn * (0.045 * cord_h")
rep("(0.37 + 0.07 * cord + 0.03 * (fb(X, Y, Z, 90, 2, 4.4) - 0.5) * 2) * burn", "(0.37 + 0.05 * cord + 0.02 * (fb(X, Y, Z, 90, 2, 4.4) - 0.5) * 2) * burn")
open(D + "j_skin.py", "w", encoding="utf8").write(s); print("ok")
s = open(D + "j_skin.py", encoding="utf8").read()
rep('mix(scar, hexc("#9C786C"), cord * 0.50)', 'mix(scar, hexc("#9C786C"), cord * 0.80)')
open(D + "j_skin.py", "w", encoding="utf8").write(s); print("ok2")
