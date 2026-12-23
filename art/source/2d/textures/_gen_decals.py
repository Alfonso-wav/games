exec(open('./art/source/2d/textures/_gen_lib.py').read())
# decals_v1 atlas 2048x2048, 4x4 cells of 512. Row0: damp x2, drips x2. Row1: cracks x3, oil. Row2: 4 text stencils. Row3 reserved (A18).
img = newimg('decals_v1')
C = 512


def sl(name, mode=M.NORMAL, op=100.0):
    return layer(img, name, None, mode, op)


def nmask(l, xs, ys, detail, seed, lo, hi):
    m = l.create_mask(Gimp.AddMaskType.WHITE)
    l.add_mask(m)
    flt(m, 'gegl:noise-solid', x_size=float(xs), y_size=float(ys), detail=detail, tileable=True, turbulent=False,
        seed=seed, width=S, height=S)
    levels(m, lo * 0.3, hi * 0.45)       # noise-solid mean is low: keep decals mostly opaque, eroded edges only


def o(c, r):
    return (c * C, r * C)


CRACKS = {
    (0, 1): [[(40, 40), (120, 160), (200, 220), (260, 330), (330, 380), (470, 480)], [(200, 220), (280, 190), (360, 120)], [(260, 330), (230, 430), (240, 490)]],
    (1, 1): [[(256, 40), (240, 150), (270, 250), (250, 350), (270, 470)], [(270, 250), (370, 230), (470, 280)], [(250, 350), (150, 380), (60, 450)], [(240, 150), (160, 120), (90, 60)]],
    (2, 1): [[(60, 100), (140, 90), (210, 140), (300, 120), (400, 170), (470, 150)], [(210, 140), (200, 240), (260, 300)], [(400, 170), (420, 280), (380, 380)], [(200, 240), (120, 300), (90, 400)]],
}

group(img, 'height')
layer(img, 'h_base', '#808080')
s = sl('h_cracks')
for (cx, cy), lines in CRACKS.items():
    for ln in lines: stroke(s, [(cx * C + x, cy * C + y) for x, y in ln], 5, '#000000')
blur(s, 1.5)

group(img, 'albedo')
# damp (cell 0,0 and 1,0)
l = sl('damp_a')
for (x, y, rx, ry) in [(256, 430, 240, 140), (150, 300, 120, 120), (380, 330, 120, 150), (256, 200, 80, 100)]: ell(l, img, x, y, rx, ry, '#1d1b18', wrap=False, feather=45)
nmask(l, 8, 8, 6, 91, 0.25, 0.7)
l = sl('damp_b')
for (x, y, rx, ry, c) in [(768, 256, 215, 215, '#1c1a17'), (768, 256, 120, 120, '#8f8b7f'), (700, 300, 60, 40, '#a9a597')]: ell(l, img, x, y, rx, ry, c, wrap=False, feather=40)
nmask(l, 10, 10, 6, 92, 0.3, 0.7)
# drips (2,0) rust, (3,0) wet-dark
l = sl('drips_a')
for (x, ln, w) in [(1100, 420, 10), (1180, 300, 16), (1260, 480, 8), (1340, 360, 12), (1420, 200, 9)]:
    ell(l, img, x - 0, ln // 2 + 10, w, ln // 2, '#4a2e1c', wrap=False, feather=8)
    ell(l, img, x, ln + 14, w + 6, w + 8, '#5b3720', wrap=False, feather=5)
nmask(l, 12, 3, 5, 93, 0.3, 0.8)
l = sl('drips_b')
for (x, ln, w) in [(1560, 380, 9), (1640, 480, 14), (1720, 300, 8), (1800, 440, 11), (1880, 260, 16)]:
    ell(l, img, x, ln // 2 + 10, w, ln // 2, '#12100e', wrap=False, feather=8)
    ell(l, img, x, ln + 14, w + 5, w + 7, '#12100e', wrap=False, feather=4)
nmask(l, 12, 3, 5, 94, 0.3, 0.8)
# cracks
l = sl('cracks')
for (cx, cy), lines in CRACKS.items():
    for ln in lines: stroke(l, [(cx * C + x, cy * C + y) for x, y in ln], 6, '#0c0b0a')
blur(l, 1.0)
# oil (3,1)
l = sl('oil')
for (x, y, rx, ry) in [(1792, 768, 190, 150), (1700, 700, 90, 80), (1900, 850, 100, 70)]: ell(l, img, x, y, rx, ry, '#0f0e0d', wrap=False, feather=22)
nmask(l, 6, 6, 6, 95, 0.25, 0.6)
# text stencils (row 2) - invented texts
TXT = [('SECTOR\n4-C', 0), ('NO\nPISAR', 1), ('CUADRILLA 3\n> > >', 2), ('N 0482\nREV 7', 3)]
font = Gimp.Font.get_by_name('Bahnschrift Bold Condensed')
for i, (t, c) in enumerate(TXT):
    base = sl('text_%d' % (i + 1))
    tl = Gimp.TextLayer.new(img, t, font, 120.0, Gimp.Unit.pixel())
    img.insert_layer(tl, CUR[0], 0)
    tl.set_color(col('#d8d2b0'))
    tl.set_justification(Gimp.TextJustification.CENTER)
    w, h = tl.get_width(), tl.get_height()
    tl.set_offsets(c * C + (C - w) // 2, 2 * C + (C - h) // 2)
    m = img.merge_down(tl, Gimp.MergeType.EXPAND_AS_NECESSARY)
    nmask(m, 16, 16, 8, 96 + i, 0.30, 0.58)           # worn paint / spray gaps

group(img, 'rough')
layer(img, 'r_base', '#d0d0d0')
noise(img, 'r_n', 8, 8, 6, 101, lo=0.3, hi=0.7, mode=M.OVERLAY, op=70)
for (x, y, rx, ry) in [(1792, 768, 190, 150)]: pass
s = sl('r_oil'); ell(s, img, 1792, 768, 190, 150, '#303030', wrap=False, feather=22)
s = sl('r_damp'); ell(s, img, 256, 400, 200, 120, '#404040', wrap=False, feather=40)

group(img, 'ao')
layer(img, 'ao_base', '#ffffff')
s = sl('ao_cracks')
for (cx, cy), lines in CRACKS.items():
    for ln in lines: stroke(s, [(cx * C + x, cy * C + y) for x, y in ln], 8, '#000000')
blur(s, 3)

N = 'decals_v1'
print(save_xcf(img, SRC + N + '.xcf'))
print(export_group(img, 'albedo', OUT + N + '_albedo.png'))
print(export_group(img, 'height', OUT + N + '_normal.png', normal_post(4.0, 1.0)))
print(export_orm(img, 'ao', 'rough', 0.0, OUT + N + '_orm.png'))
DEC_IMG = img
