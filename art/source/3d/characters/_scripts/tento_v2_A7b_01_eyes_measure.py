# Tento v2 - T-021.A7b - M1: mide la pupila en la captura FC (cuentagotas por mascara de material, L-056).
# Requiere haber ejecutado antes tento_v2_A7_03_preview.py. Uso: print(measure_eyes())
import bpy, numpy as np
from bpy_extras.object_utils import world_to_camera_view


def _lin(c):
    c = np.asarray(c, dtype=float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _lum(rgb):
    r, g, b = _lin(rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _hex(rgb):
    return '#%02X%02X%02X' % tuple(int(round(float(x) * 255)) for x in rgb)


def render_front_pair(size=512):
    """Devuelve (color, mascara) de la vista frontal de FC: color con luz del preview, mascara con material plano."""
    _world(); _cfg_eevee(size, size, samples=32); _add_sun()
    cam = _add_cam('c_ff', (0, -6, 1.13), (0, -0.16, 1.11), ortho=0.62)
    pc = _render(cam, PREV + '_tmp_m1c.png'); col = _load_px(pc); os.remove(pc)
    mats = {n: bpy.data.materials[n].diffuse_color[:] for n in ('pal_cream_gloss', 'pal_mole_eye')}
    bpy.data.materials['pal_cream_gloss'].diffuse_color = (0, 1, 0, 1)
    bpy.data.materials['pal_mole_eye'].diffuse_color = (1, 0, 0, 1)
    others = {m.name: m.diffuse_color[:] for m in bpy.data.materials if m.name not in mats}
    for n in others:
        bpy.data.materials[n].diffuse_color = (0, 0, 1, 1)
    _cfg_workbench(size, size, light='FLAT', color='MATERIAL')
    bpy.context.scene.display.render_aa = 'OFF'
    pm = _render(cam, PREV + '_tmp_m1m.png'); msk = _load_px(pm); os.remove(pm)
    for n, c in {**mats, **others}.items():
        bpy.data.materials[n].diffuse_color = c
    _clear_cams()
    return col, msk, cam


def measure_eyes(size=512):
    col, msk, cam = render_front_pair(size)
    red = (msk[..., 0] > 0.8) & (msk[..., 1] < 0.2) & (msk[..., 2] < 0.2)
    grn = (msk[..., 1] > 0.8) & (msk[..., 0] < 0.2) & (msk[..., 2] < 0.2)
    h, w = red.shape
    res = {}
    for side, x0, x1 in (('L(x>0, derecha de imagen)', w // 2, w), ('R', 0, w // 2)):
        r = np.zeros_like(red); r[:, x0:x1] = red[:, x0:x1]
        g = np.zeros_like(grn); g[:, x0:x1] = grn[:, x0:x1]
        ys, xs = np.where(r)
        if len(ys) == 0:
            res[side] = 'sin pupila visible'; continue
        # brillo = verde dentro del recuadro de la pupila
        bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
        pup_med = np.median(col[r][:, :3], axis=0)
        # blanco = verde fuera del recuadro de la pupila
        wmask = g.copy(); wmask[by0:by1 + 1, bx0:bx1 + 1] = False
        white_med = np.median(col[wmask][:, :3], axis=0)
        hl = g & ~wmask
        hy, hx = np.where(hl)
        # convertir a sRGB 8 bit: la captura ya sale en Standard (sRGB), los pixeles de Blender son lineales
        def srgb(c):
            c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
        ps, ws = srgb(pup_med), srgb(white_med)
        lp, lw = _lum(ps), _lum(ws)
        ratio = (max(lp, lw) + 0.05) / (min(lp, lw) + 0.05)
        # altura media del blanco visible: union pupila + blanco en su columna
        uy, ux = np.where(r | g)
        res[side] = dict(
            pupila_px=int(r.sum()), pupila_mediana=_hex(ps), blanco_mediana=_hex(ws), contraste=round(float(ratio), 2),
            brillo_px=int(hl.sum()),
            brillo_en_mitad_superior=bool(len(hy) and hy.mean() > (by0 + by1) / 2),
            pupila_centro_y_frac=round(float((ys.mean() - uy.min()) / (uy.max() - uy.min())), 3),
            pupila_dx_px=round(float(xs.mean() - ux.mean()), 1))
    return res
