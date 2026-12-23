# Tento v2 - T-021.A7b - R2: angulo maximo entre tramos consecutivos del contorno de perfil (cuerpo solo, z 0.28-0.62).
# Requiere tento_v2_A7_03_preview.py cargado. Uso: print(profile_angles())
import bpy, numpy as np


def _contours(res=1600, ortho=1.6, zc=0.62, zmin=0.28):
    keep = [o for o in bpy.data.objects if o.name.startswith('tento_')]
    hid = {}
    for o in keep:
        hid[o] = o.hide_render
        o.hide_render = (o.name != 'tento_body')
    sc = bpy.context.scene
    _cfg_workbench(res, res, light='FLAT', color='SINGLE')
    sc.render.film_transparent = True
    sc.display.shading.single_color = (1, 1, 1)
    cam = _add_cam('c_prof', (8, 0, 0.75), (0, 0, 0.75), ortho=ortho)
    p = PREV + '_tmp_prof.png'
    _render(cam, p); a = _load_px(p); os.remove(p)
    _clear_cams()
    sc.render.film_transparent = False
    for o, v in hid.items():
        o.hide_render = v
    m = a[..., 3] > 0.5
    mm = ortho / res                      # metros por pixel
    front, back = [], []
    for row in range(res):
        z = 0.75 + (row + 0.5 - res / 2) * mm
        if z < zmin or z > zc:
            continue
        cols = np.where(m[row])[0]
        if len(cols) == 0:
            continue
        front.append(((cols.min() - res / 2) * mm, z)); back.append(((cols.max() + 1 - res / 2) * mm, z))
    return np.array(front), np.array(back)


def _turn_angles(pts, chord=0.03):
    # suavizado minimo del escalon de pixel (media de 5 filas) y remuestreo por longitud de arco
    k = 5
    ker = np.ones(k) / k
    pts = np.stack([np.convolve(np.pad(pts[:, 0], k // 2, mode='edge'), ker, 'valid'), pts[:, 1]], axis=1)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    s = np.arange(0, d[-1], chord)
    q = np.stack([np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])], axis=1)
    v = np.diff(q, axis=0)
    ang = np.degrees(np.abs(np.arctan2(v[:-1, 0] * v[1:, 1] - v[:-1, 1] * v[1:, 0], (v[:-1] * v[1:]).sum(axis=1))))
    return ang, q


def profile_angles(chord=0.03):
    f, b = _contours()
    af, qf = _turn_angles(f, chord); ab, qb = _turn_angles(b, chord)
    return dict(frente_max=round(float(af.max()), 1), frente_z=round(float(qf[1 + int(af.argmax())][1]), 3),
                espalda_max=round(float(ab.max()), 1), espalda_z=round(float(qb[1 + int(ab.argmax())][1]), 3),
                frente_p90=round(float(np.percentile(af, 90)), 1), espalda_p90=round(float(np.percentile(ab, 90)), 1))
