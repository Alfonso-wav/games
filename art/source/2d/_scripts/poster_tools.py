# Herramientas de carteles (T-051b). Se ejecuta dentro del Python de GIMP:
#   exec(open(r'.\art\source\2d\_scripts\poster_tools.py', encoding='utf8').read())
# Todo con DrawableFilter + merge_filter; sin numpy. Llamadas pequenas.
from gi.repository import Gegl, Gio
import random

IMG = None
W = H = 0
NORMAL = Gimp.LayerMode.NORMAL


def init(img):
    global IMG, W, H
    IMG = img
    W, H = img.get_width(), img.get_height()


def col(h):
    return Gegl.Color.new(h)


def lay(name):
    for l in IMG.get_layers():
        if l.get_name() == name:
            return l
    return None


def F(d, op, **kw):
    f = Gimp.DrawableFilter.new(d, op, '')
    c = f.get_config()
    for k, v in kw.items():
        c.set_property(k, v)
    d.merge_filter(f)


def newL(name, above=None, fill='#000000', mode=NORMAL, op=100):
    L = Gimp.Layer.new(IMG, name, W, H, Gimp.ImageType.RGBA_IMAGE, op, mode)
    pos = 0
    if above is not None:
        pos = IMG.get_layers().index(above)
    IMG.insert_layer(L, None, pos)
    if fill:
        Gimp.context_set_foreground(col(fill))
        L.edit_fill(Gimp.FillType.FOREGROUND)
    else:
        L.edit_clear()
    return L


def noise(L, size, seed, detail=5):
    F(L, 'gegl:noise-solid', x_size=float(size), y_size=float(size), detail=detail,
      seed=seed, tileable=False, width=W, height=H)


def blur(L, s):
    F(L, 'gegl:gaussian-blur', std_dev_x=float(s), std_dev_y=float(s))


def thr(L, v):
    F(L, 'gimp:threshold', low=float(v), high=1.0)


def mean(L):
    return L.histogram(Gimp.HistogramChannel.VALUE, 0.0, 1.0)[1]


def fillsel(L, color):
    Gimp.context_set_foreground(col(color))
    L.edit_fill(Gimp.FillType.FOREGROUND)


def blobmask(name, above, cx, cy, rx, ry, seed, nsize=6, rough=0.5, soft=0.35, t=0.5,
             clean=0.0, ct=0.6):
    """Mancha irregular b/n (blanco = mancha) alrededor de una elipse: elipse difuminada
    mezclada con ruido fractal y umbral. Borde duro y fractal."""
    G = newL(name, above, '#000000')
    IMG.select_ellipse(Gimp.ChannelOps.REPLACE, cx - rx, cy - ry, 2 * rx, 2 * ry)
    fillsel(G, '#ffffff')
    Gimp.Selection.none(IMG)
    blur(G, min(rx, ry) * soft)
    N = newL(name + '_n', G, '#000000', op=rough * 100)
    noise(N, nsize, seed)
    G = IMG.merge_down(N, Gimp.MergeType.EXPAND_AS_NECESSARY)
    thr(G, t)
    if clean > 0:  # quita motas sueltas: desenfoca y vuelve a umbralizar
        blur(G, clean)
        thr(G, ct)
    G.set_name(name)
    return G


def tint(G, color, name=None):
    """Capa b/n (blanco sobre negro) -> capa de color con alfa = blanco."""
    F(G, 'gegl:color-to-alpha', color=col('#000000'))
    F(G, 'gegl:color-overlay', value=col(color))
    if name:
        G.set_name(name)
    return G


def ring_of(B, name, sigma=7, e=0.82):
    """Cerco: contorno de la mancha B (b/n) = B - B erosionada. Devuelve capa b/n."""
    Bc = B.copy()
    IMG.insert_layer(Bc, None, IMG.get_layers().index(B))
    E = B.copy()
    IMG.insert_layer(E, None, IMG.get_layers().index(Bc))
    blur(E, sigma)
    thr(E, e)
    E.set_mode(Gimp.LayerMode.SUBTRACT)
    R = IMG.merge_down(E, Gimp.MergeType.CLIP_TO_BOTTOM_LAYER)  # R = Bc - E
    R.set_name(name)
    return R


def make_stain(tag, above, cx, cy, rx, ry, seed, ring_col, ring_op, fill_col, fill_op,
               nsize=7, rough=0.5, sigma=7, e=0.82, soft=0.35, clean=0.0, ct=0.6):
    """Mancha de humedad con cerco duro: crea 'hum_<tag>' (relleno claro) y 'cerco_<tag>' (anillo)."""
    B = blobmask('b_' + tag, above, cx, cy, rx, ry, seed, nsize, rough, soft, 0.5, clean, ct)
    R = ring_of(B, 'cerco_' + tag, sigma, e)
    tint(R, ring_col)
    R.set_opacity(ring_op)
    tint(B, fill_col, 'hum_' + tag)
    B.set_opacity(fill_op)
    return B, R


def drips(tag, above, specs, color, op, head_color, head_op):
    """specs = [(x, y0, largo, ancho)]: goterones verticales con cabeza oscura y leve ondulacion."""
    S = newL('goteo_' + tag, above, '#000000')
    Hh = newL('goteo_cab_' + tag, S, '#000000')
    rnd = random.Random(len(specs) * 7 + specs[0][0])
    for (x, y0, ln, w) in specs:
        xx = float(x)
        y = float(y0)
        seg = 55
        while y < y0 + ln:
            nxt = min(y + seg, y0 + ln)
            IMG.select_rectangle(Gimp.ChannelOps.REPLACE, xx - w / 2, y, w, nxt - y + 2)
            fillsel(S, '#ffffff')
            xx += rnd.uniform(-1.6, 1.6)
            y = nxt
        IMG.select_ellipse(Gimp.ChannelOps.REPLACE, xx - w * 0.95, y0 + ln - w * 0.9, w * 1.9, w * 2.3)
        fillsel(S, '#ffffff')
        fillsel(Hh, '#ffffff')
    Gimp.Selection.none(IMG)
    blur(S, 1.1)
    blur(Hh, 1.1)
    tint(S, color, 'goteo_' + tag)
    S.set_opacity(op)
    tint(Hh, head_color, 'goteo_cab_' + tag)
    Hh.set_opacity(head_op)


def clip_to(L, ref):
    """Borra de L lo que queda fuera del alfa de ref."""
    IMG.select_item(Gimp.ChannelOps.REPLACE, ref)
    Gimp.Selection.invert(IMG)
    L.edit_clear()
    Gimp.Selection.none(IMG)


def save_xcf(path):
    f = Gio.File.new_for_path(path)
    return Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, IMG, f, None)
