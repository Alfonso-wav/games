# tento_v2_A13_05_fixes.py - A13 fase 5 (cambios de A13r3): defeat f14-24 = defeat_loop f0 (D1), D2/D3 comprobaciones de defeat, W1 carcaj lateral en walk/run. Blender 5.3. Yumiko Abad (animador).
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_05_fixes.py", encoding="utf-8").read())
#   fix_defeat(); save()      # punto 1: defeat f14-24 con vara floja (T = dl_tip) y cadera a SIT_Z + DL_CZ[0]; compara con defeat_loop f0
#   d2_check(); d3_check()    # puntos 2 y 3
#   w1_measure()              # punto 4: banderitas en walk/run (max distancia al eje, subframes)
import bpy, math
from mathutils import Matrix, Quaternion, Vector

exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A13_04_defeatloop_sniff.py", encoding="utf-8").read())

_defeat_keys_orig = defeat_keys
DEF_CZ0 = None          # DL_CZ[0] de defeat_loop (cadera de f0)
DEF_TIP = None          # punta de la vara floja de defeat_loop


def defeat_keys():
    """defeat_keys original, con f14-24: vara floja (T = punta de defeat_loop) y cadera en SIT_Z + DL_CZ[0] (= f0 de defeat_loop). Cuerpo y mano derecha no cambian."""
    ks = []
    for f, st, ez in _defeat_keys_orig():
        if f == 12 and DEF_TIP is not None:             # L1: la vara empieza a aflojarse en f12 (45 %), para que f12-14 no sea un barrido de 2 f
            st = dict(st); t0 = st["T"]; st["T"] = tuple(a + (b - a) * 0.45 for a, b in zip(t0, DEF_TIP))
        if f >= 14 and DEF_TIP is not None:
            st = dict(st); st["T"] = DEF_TIP
            o = st["off"]; st["off"] = (o[0], o[1], SIT_Z + DEF_CZ0)
        ks.append((f, st, ez))
    return ks


def dl_base():
    """Estado de `defeat` f24 ORIGINAL (sin vara floja ni z ajustada): base de defeat_loop, para que dl_fit no se duplique."""
    return defeat_extra(frame_state(_defeat_keys_orig(), 24), 24)


def fix_defeat(rebuild_loop=True):
    global DEF_CZ0, DEF_TIP
    DEF_TIP = None
    r = dl_fit() if rebuild_loop else None          # reconstruye defeat_loop y deja DL_CZ / DL_TIP
    DEF_CZ0 = DL_CZ[0]; DEF_TIP = tuple(DL_TIP)
    build_defeat()
    return dict(cz0=round(DEF_CZ0, 5), tip=DEF_TIP, fit=r, diff24=diff_bones("defeat", 24, "defeat_loop", 0), cmp=compare_pose("defeat", 24, "defeat_loop", 0))


def d2_check(act="defeat", frames=(1.5, 2.0, 2.5, 3.0, 3.5)):
    """D2: vertices de garras L/R y dedos R dentro del torso/chaleco/carcaj/casco en subframes. Devuelve (dentro, hueco minimo cm) por frame."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]; out = {}
    for f in frames:
        bpy.context.scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); bpy.context.view_layer.update()
        r = pen_now()
        ins = sum(v[1] for v in r.values() if isinstance(v, tuple)) + r.get("bones>torso", 0) + r.get("bones>vest", 0)
        gap = min(v[0] for v in r.values() if isinstance(v, tuple))
        out[f] = (ins, round(gap, 2))
    arm.animation_data.action = None; clear_pose(arm)
    return out


def d3_check(act="defeat", bones=("Hips", "Spine", "Chest", "Head"), frames=range(5, 10)):
    """D3: salto de rotacion (grados) por frame de huesos de `defeat`, y si el cuaternio voltea (dot < 0) entre frames consecutivos."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]; prev = {}; out = {}
    for f in frames:
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        cur = {b: arm.pose.bones[b].matrix_basis.to_quaternion() for b in bones}
        if prev:
            out[f] = {b: (round(math.degrees(cur[b].rotation_difference(prev[b]).angle), 1), cur[b].dot(prev[b]) < 0) for b in bones}
        prev = cur
    arm.animation_data.action = None; clear_pose(arm)
    return out


# W1 aplicado (fase 5): Euler Z de quiver por clave (grados), X e Y de A4 intactos. walk (19 claves, f0-18): [0,0,0,0,0,1,2.5,3.5,3.5,3,2.5,1,0,0,0,0,0,0,0]; run (11 claves, f0-10): [0,0,0,3,2,0,0,0,0,0,0].
# Originales de A4 (z, grados): walk 3.01 .. -3.31 .. 3.36 (senoide +-3,3); run +-2,6. Los originales se guardaron en un json temporal (borrado): w1_apply/w1_solve ya no se pueden relanzar sin restaurarlos.
# --- W1: rebote lateral del carcaj en walk/run -----------------------------------------------------------------------------
# Metrica de la guia 7.3 (A13r3): |x| maximo de los vertices de las 3 banderitas (distancia lateral al eje del cuerpo, vista de espaldas). Reposo 0,492 m.
# Lateral del carcaj = Euler Y de `quiver` (rotacion quaternion en las claves). Se escala por k; k = 1 es el clip original de A4.
W1_ORIG = r"C:/Users/usuario/AppData/Local/Temp/claude/02bff579acb121c5/f840f448-9381-47c5-a859-2a9524fab17d/scratchpad/w1_orig.json"


def _quiver_q(act):
    a = bpy.data.actions[act]
    fcs = {fc.array_index: fc for fc in fcurves_of(a) if fc.data_path == 'pose.bones["quiver"].rotation_quaternion'}
    return fcs


def w1_save_orig():
    import json, os
    if os.path.exists(W1_ORIG):
        return "ya guardado"
    d = {a: [[fc.keyframe_points[i].co[1] for i in range(len(fc.keyframe_points))] for _, fc in sorted(_quiver_q(a).items())] for a in ("walk", "run")}
    json.dump(d, open(W1_ORIG, "w")); return "guardado"


def w1_apply(act, k, axis="y"):
    """Escala por k el Euler `axis` ('x', 'y' o 'z') de quiver sobre las claves ORIGINALES de A4 (guardadas en W1_ORIG). k = (kx, ky, kz) tambien vale."""
    import json
    o = json.load(open(W1_ORIG))[act]; fcs = _quiver_q(act)
    ks = tuple(k) if isinstance(k, (tuple, list)) else tuple(k if a == axis else 1.0 for a in "xyz")
    for i in range(len(o[0])):
        q = Quaternion((o[0][i], o[1][i], o[2][i], o[3][i])); e = q.to_euler("XYZ")
        e.x *= ks[0]; e.y *= ks[1]; e.z *= ks[2]
        qn = e.to_quaternion()
        for c in range(4):
            fcs[c].keyframe_points[i].co[1] = qn[c]
    for fc in fcs.values():
        fc.update()


def w1_set_z(act, zs):
    """Pone el Euler Z (lateral) de quiver en cada clave a zs[i] (grados); X e Y quedan como en A4 (claves originales)."""
    import json
    o = json.load(open(W1_ORIG))[act]; fcs = _quiver_q(act)
    for i in range(len(o[0])):
        e = Quaternion((o[0][i], o[1][i], o[2][i], o[3][i])).to_euler("XYZ"); e.z = math.radians(zs[i])
        qn = e.to_quaternion()
        for c in range(4):
            fcs[c].keyframe_points[i].co[1] = qn[c]
    for fc in fcs.values():
        fc.update()


def _flag_x(f):
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = 0.0
    for n in ("tento_flag_1", "tento_flag_2", "tento_flag_3"):
        o = bpy.data.objects[n]; ev = o.evaluated_get(dg); me = ev.to_mesh()
        m = max(m, max(abs((o.matrix_world @ v.co).x) for v in me.vertices)); ev.to_mesh_clear()
    return m


def w1_solve(act, target=0.515, cands=None):
    """Por clave: el Euler Z de quiver de menor |z| (A4 = original; 0 = sin lateral; negativo/positivo = contrarrotar) con el que las banderitas dan <= target en ese frame."""
    import json
    o = json.load(open(W1_ORIG))[act]; n = len(o[0]) - 1
    z0 = [math.degrees(Quaternion((o[0][i], o[1][i], o[2][i], o[3][i])).to_euler("XYZ").z) for i in range(n + 1)]
    cands = cands or [0.0] + [s * 0.5 * j for j in range(1, 17) for s in (-1, 1)]
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]
    zs = list(z0); xs = []
    for i in range(n):
        best = None
        for z in cands:
            zs[i] = z; w1_set_z(act, zs + [zs[0]] if False else zs)
            x = _flag_x(i)
            if best is None or x < best[1]:
                best = (z, x)
            if x <= target:
                best = (z, x); break
        zs[i] = best[0]; xs.append(round(best[1], 4))
    zs[n] = zs[0]; w1_set_z(act, zs)
    arm.animation_data.action = None; clear_pose(arm)
    return dict(z0=[round(z, 2) for z in z0], z=zs, x_at_keys=xs)


def w1_measure(act, step=0.25):
    """Max |x| de banderitas por banderita (m) en enteros y subframes de 0,25 f, a lo largo de un ciclo (18 f walk, 10 f run)."""
    import numpy as np
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act] if act else None
    N = {"walk": 18, "run": 10}.get(act, 1); out = {}
    nf = ("tento_flag_1", "tento_flag_2", "tento_flag_3"); mi = {n: 0.0 for n in nf}; mint = {n: 0.0 for n in nf}
    for j in range(int(N / step) + 1):
        f = j * step
        bpy.context.scene.frame_set(int(math.floor(f + 1e-9)), subframe=f - math.floor(f + 1e-9)); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for n in nf:
            ev = bpy.data.objects[n].evaluated_get(dg); me = ev.to_mesh()
            m = max(abs((bpy.data.objects[n].matrix_world @ v.co).x) for v in me.vertices); ev.to_mesh_clear()
            mi[n] = max(mi[n], m)
            if abs(f - round(f)) < 1e-9:
                mint[n] = max(mint[n], m)
    arm.animation_data.action = None; clear_pose(arm)
    return dict(sub={n: round(v, 4) for n, v in mi.items()}, max_sub=round(max(mi.values()), 4), max_int=round(max(mint.values()), 4))


def body_center(act, f):
    """Centro de la caja de todas las mallas de Tento (con vara y banderitas) en (act, f): la camara de la tira lo sigue en cada viñeta."""
    arm = arm_obj(); arm.animation_data.action = bpy.data.actions[act]; bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); lo = [9.0] * 3; hi = [-9.0] * 3
    for o in bpy.data.objects:
        if o.name.startswith("tento_") and o.type == "MESH":
            ev = o.evaluated_get(dg); me = ev.to_mesh()
            for v in me.vertices:
                p = o.matrix_world @ v.co
                for k in range(3):
                    lo[k] = min(lo[k], p[k]); hi[k] = max(hi[k], p[k])
            ev.to_mesh_clear()
    return tuple((a + b) / 2 for a, b in zip(lo, hi))


def strip_defeat_v2(name="T-021.A13_defeat_v2.png", frames=(10, 12, 14, 16, 18, 20, 21, 24), win=1.9, real_px=300):
    """Tira de `defeat` (frames) + `defeat_loop` f0 al final. 3 filas: perfil, camara de juego de espaldas y de frente, camara centrada en el cuerpo de cada viñeta, escala real (156 px/m, sin ampliar)."""
    global REAL_PX, UP, GAME_LENS
    REAL_PX, UP = real_px, 1
    GAME_LENS = 935.3 * 36.0 / REAL_PX
    _setup()
    items = [("defeat", f) for f in frames] + [("defeat_loop", 0)]
    rows = {"side": [], "gameB": [], "gameF": []}
    for act, f in items:
        c = body_center(act, f); mk = (act, f) in (("defeat", 24), ("defeat_loop", 0))
        VIEWS["side"] = ((c[0] + 4.2, c[1], c[2]), c, 4.2 * 36.0 / win)
        VIEWS["gameB"] = _gcam(0, tgt=c); VIEWS["gameF"] = _gcam(180, tgt=c)
        rows["side"].append(tile2(act, f, "side", real_px, mark=mk))
        for v in ("gameB", "gameF"):
            rows[v].append(tile_game_m(act, f, v, mark=mk))
    rr = [np.concatenate(rows[k], axis=1) for k in ("side", "gameB", "gameF")]
    w = max(r.shape[1] for r in rr)
    rr = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=1.0) for r in rr]
    dst = PREV + "/" + name
    save_img(np.concatenate(rr, axis=0), dst)
    arm_obj().animation_data.action = None; clear_pose()
    return dst


def save():
    bpy.ops.wm.save_mainfile()
    return bpy.data.filepath
