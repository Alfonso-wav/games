exec(open('./art/source/2d/textures/_gen_lib.py').read())
# cement_pit: raw dark cement of the open pit (ms_pit #34312C), worn. Tileable.
img = newimg('cement_pit')


def sl(name, mode=M.NORMAL, op=100.0):
    return layer(img, name, None, mode, op)


CR = [[(100, 200), (160, 420), (120, 700), (210, 980), (190, 1300)],
      [(1500, 1500), (1580, 1650), (1520, 1800), (1640, 2000)],
      [(900, 300), (1000, 380), (1090, 330), (1200, 450)]]
CHIPS = [(1700, 400, 60, 40), (300, 1500, 50, 70), (1100, 1100, 45, 35), (700, 1800, 80, 40), (1850, 1200, 35, 50)]
SCR = [[(200, 1100), (700, 1180), (1100, 1160)], [(1300, 600), (1700, 700), (1950, 640)], [(400, 300), (500, 520)], [(1500, 1900), (1900, 1850)]]

group(img, 'height')
layer(img, 'h_base', '#808080')
noise(img, 'h_a', 7, 7, 6, 51, lo=0.25, hi=0.75, mode=M.OVERLAY, op=60)
noise(img, 'h_fine', 16, 16, 8, 52, lo=0.3, hi=0.7, mode=M.OVERLAY, op=45)
masked(img, 'h_pores', '#202020', 16, 16, 6, 53, 0.66, 0.70)            # air bubbles / pitting
s = sl('h_chips')
for (x, y, rx, ry) in CHIPS: ell(s, img, x, y, rx, ry, '#4a4a4a', feather=10)
s = sl('h_cracks')
for c in CR: stroke(s, c, 6, '#000000')
blur(s, 1.5)
s = sl('h_scratch', M.NORMAL, 70)
for c in SCR: stroke(s, c, 3, '#585858')
blur(s, 1.0)

group(img, 'albedo')
layer(img, 'a_base', '#34312c')
noise(img, 'a_mottle', 5, 5, 6, 54, lo=0.2, hi=0.8, mode=M.OVERLAY, op=70)
noise(img, 'a_fine', 16, 16, 8, 52, lo=0.3, hi=0.7, mode=M.OVERLAY, op=45)
masked(img, 'a_coal', '#161412', 4, 4, 6, 55, 0.50, 0.78, M.NORMAL, 55)       # coal dust
masked(img, 'a_damp', '#1f1e1b', 3, 2, 5, 56, 0.55, 0.80, M.NORMAL, 60)       # damp
masked(img, 'a_efflo', '#6d6a62', 8, 8, 6, 57, 0.68, 0.76, M.NORMAL, 40)      # salt bloom
masked(img, 'a_rust_bleed', '#4a2e1c', 12, 2, 5, 58, 0.62, 0.78, M.NORMAL, 35)  # rust drip from the angle frame
masked(img, 'a_pores', '#0e0d0b', 16, 16, 6, 53, 0.66, 0.70)
s = sl('a_chips')
for (x, y, rx, ry) in CHIPS:
    ell(s, img, x, y, rx, ry, '#1c1a17', feather=10)
    ell(s, img, x - 8, y - 8, rx // 2, ry // 2, '#6a665d', feather=8)            # fresh grey aggregate
s = sl('a_cracks')
for c in CR: stroke(s, c, 7, '#0c0b0a')
blur(s, 1.2)
s = sl('a_scratch', M.NORMAL, 60)
for c in SCR: stroke(s, c, 3, '#77736a')
blur(s, 1.0)

group(img, 'rough')
r = noise(img, 'r_base', 5, 5, 6, 61, lo=0.2, hi=0.8)
levels(r, 0, 1, 0.55, 0.95)
masked(img, 'r_damp', '#303030', 3, 2, 5, 56, 0.55, 0.80, M.NORMAL, 80)      # wet patches smooth
masked(img, 'r_polish', '#707070', 8, 8, 5, 62, 0.62, 0.72, M.NORMAL, 50)     # scuffed shine
masked(img, 'r_coal', '#ececec', 4, 4, 6, 55, 0.50, 0.78, M.NORMAL, 40)

group(img, 'ao')
layer(img, 'ao_base', '#ffffff')
s = sl('ao_cracks')
for c in CR: stroke(s, c, 9, '#000000')
blur(s, 3)
masked(img, 'ao_pores', '#000000', 16, 16, 6, 53, 0.66, 0.70, M.NORMAL, 70)
s = sl('ao_chips', M.NORMAL, 70)
for (x, y, rx, ry) in CHIPS: ell(s, img, x, y, rx, ry, '#303030', feather=14)
noise(img, 'ao_var', 6, 6, 6, 63, lo=0.3, hi=0.7, mode=M.OVERLAY, op=25)

N = 'cement_pit'
fit_group(img, 'albedo', 0.204)
print(save_xcf(img, SRC + N + '.xcf'))
print(export_group(img, 'albedo', OUT + N + '_albedo.png'))
print(export_group(img, 'height', OUT + N + '_normal.png', normal_post(4.0, 1.0)))
print(export_orm(img, 'ao', 'rough', 0.0, OUT + N + '_orm.png'))
PIT_IMG = img
