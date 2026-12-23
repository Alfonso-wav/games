exec(open('./art/source/2d/textures/_gen_lib.py').read())
# trapdoor_planks: 4 vertical planks of 512 px, gaps on x = 0/512/1024/1536 (wrap-safe). 2048 px ~ 1.9 m.
img = newimg('trapdoor_planks')
PX = [256, 768, 1280, 1792]
GAPX = [0, 512, 1024, 1536]


def shape_layer(name, mode=M.NORMAL, op=100.0):
    return layer(img, name, None, mode, op)


# ---------------- height (built first so it sits at the bottom of the stack) ----------------
group(img, 'height')
h = layer(img, 'h_base', '#808080')
rect(h, img, 524, 0, 488, S, '#6a6a6a')           # plank 2 sunk (~uneven plank)
rect(h, img, 1036, 0, 488, S, '#767676')          # plank 3 slightly low
noise(img, 'h_grain', 16, 1, 6, 11, lo=0.30, hi=0.70, mode=M.OVERLAY, op=55)
noise(img, 'h_grain2', 16, 2, 8, 12, turb=True, lo=0.35, hi=0.65, mode=M.OVERLAY, op=40)
noise(img, 'h_warp', 3, 3, 5, 13, lo=0.2, hi=0.8, mode=M.OVERLAY, op=30)
s = shape_layer('h_gaps')
for gx in GAPX: rect(s, img, gx - 7, 0, 14, S, '#101010')
blur(s, 3)
s = shape_layer('h_dents')
for (x, y, rx, ry) in [(330, 1210, 55, 38), (880, 560, 40, 70), (1400, 300, 70, 30), (1700, 1500, 45, 45), (470, 1650, 30, 60), (1120, 1750, 80, 28)]:
    ell(s, img, x, y, rx, ry, '#303030', feather=14)
s = shape_layer('h_knots')
for (x, y) in [(250, 700), (1300, 1500), (1770, 300)]:
    ell(s, img, x, y, 46, 70, '#9a9a9a', feather=10)
    ell(s, img, x, y, 22, 34, '#404040', feather=6)
s = shape_layer('h_cracks')
stroke(s, [(1190, 100), (1196, 400), (1184, 700), (1200, 1100), (1190, 1500), (1205, 1900)], 6, '#000000')
stroke(s, [(690, 800), (700, 1000), (688, 1180)], 5, '#000000')
stroke(s, [(260, 1500), (300, 1560), (350, 1590)], 4, '#000000')
blur(s, 1.5)
s = shape_layer('h_nails')
NAILS = [(cx + d, y) for cx in PX for d in (-95, 95) for y in (130, 1920)]
NAILS.remove((PX[1] - 95, 130))                     # one nail missing
for (x, y) in NAILS: ell(s, img, x, y, 11, 11, '#d8d8d8', wrap=False)
for (x, y) in [(PX[0] + 95, 1920)]: ell(s, img, x, y, 11, 11, '#1a1a1a', wrap=False)   # nail sunk in hole
blur(s, 1.0)

# ---------------- albedo ----------------
group(img, 'albedo')
layer(img, 'a_base', '#4a3a2c')
t = layer(img, 'a_plank_tone', None, M.NORMAL, 65)
for gx, c in zip(GAPX, ['#55402f', '#3a2c22', '#4e3b29', '#413226']):
    rect(t, img, gx + 8, 0, 496, S, c)
noise(img, 'a_grain', 16, 1, 6, 11, lo=0.25, hi=0.75, mode=M.OVERLAY, op=80)
noise(img, 'a_grain2', 16, 2, 8, 12, turb=True, lo=0.3, hi=0.7, mode=M.OVERLAY, op=55)
noise(img, 'a_fine', 16, 16, 4, 14, lo=0.3, hi=0.7, mode=M.OVERLAY, op=25)
noise(img, 'a_mottle', 3, 3, 5, 15, lo=0.15, hi=0.85, mode=M.OVERLAY, op=45)
masked(img, 'a_gray_weather', '#6a645a', 4, 4, 5, 21, 0.50, 0.75, M.NORMAL, 45)      # silvered, sun-dried wood
masked(img, 'a_damp_dark', '#2a2019', 2, 3, 5, 22, 0.55, 0.80, M.NORMAL, 55)         # damp patches
s = shape_layer('a_edge_wear', M.NORMAL, 45)
for gx in GAPX: rect(s, img, gx + 8, 0, 8, S, '#7a6347'); rect(s, img, gx - 16, 0, 8, S, '#7a6347')
blur(s, 3)
s = shape_layer('a_gaps')
for gx in GAPX: rect(s, img, gx - 7, 0, 14, S, '#251b13')
blur(s, 3)
s = shape_layer('a_dust', M.NORMAL, 35)
for gx in GAPX: rect(s, img, gx - 11, 0, 4, S, '#6b5c4a'); rect(s, img, gx + 7, 0, 4, S, '#6b5c4a')
blur(s, 2)
s = shape_layer('a_dents')
for (x, y, rx, ry) in [(330, 1210, 55, 38), (880, 560, 40, 70), (1400, 300, 70, 30), (1700, 1500, 45, 45), (470, 1650, 30, 60), (1120, 1750, 80, 28)]:
    ell(s, img, x, y, rx, ry, '#2a1f17', feather=14)
    ell(s, img, x - 6, y - 6, rx // 3, ry // 3, '#6f5638', feather=6)       # exposed fresh wood at the crown
s = shape_layer('a_knots')
for (x, y) in [(250, 700), (1300, 1500), (1770, 300)]:
    ell(s, img, x, y, 52, 78, '#33261b', feather=12)
    ell(s, img, x, y, 24, 38, '#1f1610', feather=6)
s = shape_layer('a_cracks')
stroke(s, [(1190, 100), (1196, 400), (1184, 700), (1200, 1100), (1190, 1500), (1205, 1900)], 7, '#150f0a')
stroke(s, [(690, 800), (700, 1000), (688, 1180)], 6, '#150f0a')
stroke(s, [(260, 1500), (300, 1560), (350, 1590)], 5, '#150f0a')
blur(s, 1.2)
s = shape_layer('a_rust_streaks', M.NORMAL, 70)
for (x, y) in NAILS: ell(s, img, x, y + 70, 11, 85, '#4a2a18', wrap=False, feather=10)
s = shape_layer('a_nails')
for (x, y) in NAILS:
    ell(s, img, x, y, 14, 14, '#2e190d', wrap=False)
    ell(s, img, x - 3, y - 3, 6, 6, '#7a4524', wrap=False, feather=3)
ell(s, img, PX[0] + 95, 1920, 12, 12, '#120c08', wrap=False)
noise(img, 'a_final_var', 6, 6, 6, 16, lo=0.3, hi=0.7, mode=M.OVERLAY, op=30)

# ---------------- roughness ----------------
group(img, 'rough')
r = noise(img, 'r_base', 5, 5, 5, 31, lo=0.2, hi=0.8)
levels(r, 0, 1, 0.52, 0.90)                                  # 0.52..0.90 -> spread >= +-0.15
noise(img, 'r_grain', 16, 1, 6, 11, lo=0.3, hi=0.7, mode=M.OVERLAY, op=35)
s = shape_layer('r_polish', M.NORMAL, 60)
for gx in GAPX: rect(s, img, gx + 8, 0, 14, S, '#7a7a7a'); rect(s, img, gx - 22, 0, 14, S, '#7a7a7a')
blur(s, 5)
s = shape_layer('r_nails')
for (x, y) in NAILS: ell(s, img, x, y, 12, 12, '#a0a0a0', wrap=False)
s = shape_layer('r_damp', M.NORMAL, 55)
masked(img, 'r_damp_m', '#505050', 2, 3, 5, 22, 0.55, 0.80, M.NORMAL, 70)

# ---------------- ao ----------------
group(img, 'ao')
layer(img, 'ao_base', '#ffffff')
s = shape_layer('ao_gaps')
for gx in GAPX: rect(s, img, gx - 10, 0, 20, S, '#000000')
blur(s, 8)
s = shape_layer('ao_dents', M.NORMAL, 80)
for (x, y, rx, ry) in [(330, 1210, 55, 38), (880, 560, 40, 70), (1400, 300, 70, 30), (1700, 1500, 45, 45), (470, 1650, 30, 60), (1120, 1750, 80, 28)]:
    ell(s, img, x, y, rx, ry, '#303030', feather=14)
s = shape_layer('ao_cracks')
stroke(s, [(1190, 100), (1196, 400), (1184, 700), (1200, 1100), (1190, 1500), (1205, 1900)], 8, '#000000')
blur(s, 3)
s = shape_layer('ao_nails')
for (x, y) in NAILS: ell(s, img, x, y, 18, 18, '#1a1a1a', wrap=False, feather=6)
noise(img, 'ao_var', 8, 8, 6, 41, lo=0.3, hi=0.7, mode=M.OVERLAY, op=20)

N = 'trapdoor_planks'
print(save_xcf(img, SRC + N + '.xcf'))
print(export_group(img, 'albedo', OUT + N + '_albedo.png'))
print(export_group(img, 'height', OUT + N + '_normal.png', normal_post(5.0, 1.2)))
print(export_orm(img, 'ao', 'rough', 0.0, OUT + N + '_orm.png'))
WOOD_IMG = img
