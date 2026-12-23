# DarkYneo T-037.A2 - helpers for procedural PBR textures inside GIMP 3.2 (PyGObject console).
# Usage: exec(open(path).read()). No numpy: everything is GEGL filters + layer modes.
import gi, math, random
gi.require_version('Gimp', '3.0'); gi.require_version('Gegl', '0.4')
from gi.repository import Gimp, Gegl, Gio, GLib

S = 2048
OUT = './game/assets/textures/'
SRC = './art/source/2d/textures/'
M = Gimp.LayerMode
CUR = [None]  # current group


def col(h):
    return Gegl.Color.new(h)


def setfg(h):
    Gimp.context_set_foreground(col(h))


def newimg(name):
    img = Gimp.Image.new_with_precision(S, S, Gimp.ImageBaseType.RGB, Gimp.Precision.U16_NON_LINEAR)
    return img


def group(img, name):
    g = Gimp.GroupLayer.new(img, name)
    img.insert_layer(g, None, 0)
    CUR[0] = g
    return g


def layer(img, name, fill=None, mode=M.NORMAL, op=100.0):
    l = Gimp.Layer.new(img, name, S, S, Gimp.ImageType.RGBA_IMAGE, op, mode)
    img.insert_layer(l, CUR[0], 0)
    if fill:
        setfg(fill)
        l.edit_fill(Gimp.FillType.FOREGROUND)
    else:
        l.fill(Gimp.FillType.TRANSPARENT)
    return l


def flt(d, op, **kw):
    f = Gimp.DrawableFilter.new(d, op, op)
    c = f.get_config()
    for k, v in kw.items():
        c.set_property(k.replace('_', '-'), v)
    d.merge_filter(f)


def levels(d, lo=0.0, hi=1.0, olo=0.0, ohi=1.0):
    flt(d, 'gegl:levels', in_low=lo, in_high=hi, out_low=olo, out_high=ohi)


def blur(d, r):
    flt(d, 'gegl:gaussian-blur', std_dev_x=float(r), std_dev_y=float(r), abyss_policy=Gegl.AbyssPolicy.LOOP)


def noise(img, name, xs, ys, detail=4, seed=1, turb=False, lo=0.0, hi=1.0, mode=M.NORMAL, op=100.0):
    l = layer(img, name, '#808080', mode, op)
    flt(l, 'gegl:noise-solid', x_size=float(xs), y_size=float(ys), detail=detail, tileable=True,
        turbulent=turb, seed=seed, width=S, height=S)
    if lo != 0.0 or hi != 1.0:
        levels(l, lo, hi)
    return l


def masked(img, name, color, xs, ys, detail, seed, lo, hi, mode=M.NORMAL, op=100.0, turb=False):
    """Layer of flat colour whose alpha mask is a tileable noise thresholded by levels(lo,hi)."""
    l = layer(img, name, color, mode, op)
    m = l.create_mask(Gimp.AddMaskType.WHITE)
    l.add_mask(m)
    flt(m, 'gegl:noise-solid', x_size=float(xs), y_size=float(ys), detail=detail, tileable=True,
        turbulent=turb, seed=seed, width=S, height=S)
    levels(m, lo, hi)
    return l


def rect(d, img, x, y, w, h, color, wrap=True):
    setfg(color)
    for dx in ((-S, 0, S) if wrap else (0,)):
        for dy in ((-S, 0, S) if wrap else (0,)):
            X, Y = x + dx, y + dy
            if X + w <= 0 or Y + h <= 0 or X >= S or Y >= S:
                continue
            img.select_rectangle(Gimp.ChannelOps.REPLACE, X, Y, w, h)
            d.edit_fill(Gimp.FillType.FOREGROUND)
    Gimp.Selection.none(img)


def ell(d, img, cx, cy, rx, ry, color, wrap=True, feather=0):
    setfg(color)
    for dx in ((-S, 0, S) if wrap else (0,)):
        for dy in ((-S, 0, S) if wrap else (0,)):
            X, Y = cx - rx + dx, cy - ry + dy
            if X + 2 * rx <= 0 or Y + 2 * ry <= 0 or X >= S or Y >= S:
                continue
            img.select_ellipse(Gimp.ChannelOps.REPLACE, X, Y, 2 * rx, 2 * ry)
            if feather:
                Gimp.Selection.feather(img, feather)
            d.edit_fill(Gimp.FillType.FOREGROUND)
    Gimp.Selection.none(img)


def poly(d, img, pts, color):
    setfg(color)
    flat = [float(v) for p in pts for v in p]
    img.select_polygon(Gimp.ChannelOps.REPLACE, flat)
    d.edit_fill(Gimp.FillType.FOREGROUND)
    Gimp.Selection.none(img)


def stroke(d, pts, size, color, hardness=True):
    setfg(color)
    Gimp.context_set_brush_size(float(size))
    Gimp.context_set_brush_hardness(1.0 if hardness else 0.5)
    flat = [float(v) for p in pts for v in p]
    Gimp.pencil(d, flat) if hardness else Gimp.paintbrush_default(d, flat)


def show_only(img, name):
    for l in img.get_layers():
        l.set_visible(l.get_name() == name)


def _save(dup, path):
    dup.convert_precision(Gimp.Precision.U8_NON_LINEAR)
    ok = Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, dup, Gio.File.new_for_path(path), None)
    return ok


def grab(dup, gname):
    show_only(dup, gname)
    return dup.merge_visible_layers(Gimp.MergeType.CLIP_TO_IMAGE)


def export_group(img, gname, path, post=None):
    dup = img.duplicate()
    l = grab(dup, gname)
    if post:
        post(l)
    r = _save(dup, path)
    dup.delete()
    return r


def normal_post(scale=6.0, pre_blur=1.0):
    def f(l):
        if pre_blur:
            blur(l, pre_blur)
        flt(l, 'gegl:normal-map', scale=scale, flip_x=False, flip_y=True, full_z=False, tileable=True)
    return f


def mixer(l, r=0, g=0, b=0):
    kw = dict(rr_gain=0.0, rg_gain=0.0, rb_gain=0.0, gr_gain=0.0, gg_gain=0.0, gb_gain=0.0,
              br_gain=0.0, bg_gain=0.0, bb_gain=0.0, preserve_luminosity=False)
    if r: kw['rr_gain'] = 1.0
    if g: kw['gg_gain'] = 1.0
    if b: kw['bb_gain'] = 1.0
    flt(l, 'gegl:channel-mixer', **kw)


def export_orm(img, ao, rough, metal, path):
    """ao/rough: group names (gray); metal: group name or float constant."""
    dup = img.duplicate()
    a = grab(dup, ao); a.set_name('_R'); mixer(a, r=1); a.set_visible(False)
    g = grab(dup, rough); g.set_name('_G'); mixer(g, g=1); g.set_visible(False)
    if isinstance(metal, str):
        b = grab(dup, metal)
    else:
        for l in dup.get_layers(): l.set_visible(False)
        b = Gimp.Layer.new(dup, '_B', S, S, Gimp.ImageType.RGBA_IMAGE, 100.0, M.NORMAL)
        dup.insert_layer(b, None, 0)
        v = int(metal * 255)
        setfg('#%02x%02x%02x' % (v, v, v)); b.edit_fill(Gimp.FillType.FOREGROUND)
    b.set_name('_B'); mixer(b, b=1)
    a.set_mode(M.NORMAL); g.set_mode(M.ADDITION); b.set_mode(M.ADDITION)
    for l in (a, g, b): l.set_visible(True)
    dup.merge_visible_layers(Gimp.MergeType.CLIP_TO_IMAGE)
    r = _save(dup, path)
    dup.delete()
    return r


def mean_value(l):
    return l.histogram(Gimp.HistogramChannel.VALUE, 0.0, 1.0).mean


def fit_group(img, gname, target, iters=4):
    """Brighten/darken a whole group (levels white point) until its mean VALUE hits target (0..1, sRGB-ish)."""
    dup = img.duplicate()
    l = grab(dup, gname)
    gain = 1.0
    for i in range(iters):
        m = mean_value(l)
        k = target / max(m, 1e-4)
        if abs(k - 1.0) < 0.02:
            break
        flt(l, 'gegl:levels', in_high=min(1.0, 1.0 / k) if k > 1 else 1.0,
            out_high=1.0 if k > 1 else k)
        gain *= k
    print(gname, 'mean ->', mean_value(l), 'gain', gain)
    dup.delete()
    g = [x for x in img.get_layers() if x.get_name() == gname][0]
    k = gain
    flt(g, 'gegl:levels', in_high=min(1.0, 1.0 / k) if k > 1 else 1.0, out_high=1.0 if k > 1 else k)
    return gain


def save_xcf(img, path):
    return Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(path), None)

print('lib ok')
