exec(open('./art/source/2d/textures/_gen_lib.py').read())
# concrete_wet: floor concrete (dy_concrete #5E5C58) + puddle mask (white = puddle). Tileable.
img = newimg('concrete_wet')


def sl(name, mode=M.NORMAL, op=100.0):
    return layer(img, name, None, mode, op)


PUD = dict(xs=3, ys=3, detail=4, seed=71, lo=0.52, hi=0.57)
CR = [[(120, 300), (230, 520), (180, 800), (320, 1100), (300, 1400), (420, 1700)],
      [(1400, 200), (1500, 400), (1480, 600), (1620, 900)],
      [(1000, 1500), (1100, 1600), (1050, 1800), (1200, 1950)]]
JOINT = 1024        # saw-cut expansion joints
CHIPS = [(1700, 1200, 60, 45), (500, 600, 40, 55), (1300, 1700, 55, 35), (800, 1300, 45, 40)]

group(img, 'height')
layer(img, 'h_base', '#808080')
noise(img, 'h_a', 6, 6, 6, 72, lo=0.25, hi=0.75, mode=M.OVERLAY, op=55)
noise(img, 'h_fine', 16, 16, 8, 73, lo=0.3, hi=0.7, mode=M.OVERLAY, op=50)
masked(img, 'h_pores', '#202020', 16, 16, 6, 74, 0.66, 0.70)
s = sl('h_joint'); rect(s, img, JOINT - 5, 0, 10, S, '#101010'); rect(s, img, 0, JOINT - 5, S, 10, '#101010'); blur(s, 2)
s = sl('h_chips')
for (x, y, rx, ry) in CHIPS: ell(s, img, x, y, rx, ry, '#454545', feather=10)
s = sl('h_cracks')
for c in CR: stroke(s, c, 6, '#000000')
blur(s, 1.5)
masked(img, 'h_puddle_flat', '#808080', PUD['xs'], PUD['ys'], PUD['detail'], PUD['seed'], PUD['lo'], PUD['hi'], M.NORMAL, 90)

group(img, 'albedo')
layer(img, 'a_base', '#5e5c58')
noise(img, 'a_mottle', 5, 5, 6, 75, lo=0.25, hi=0.75, mode=M.OVERLAY, op=50)
noise(img, 'a_fine', 16, 16, 8, 73, lo=0.3, hi=0.7, mode=M.OVERLAY, op=40)
masked(img, 'a_dirt', '#3a352e', 4, 4, 6, 76, 0.5, 0.78, M.NORMAL, 45)
masked(img, 'a_efflo', '#9a968b', 8, 8, 6, 77, 0.68, 0.76, M.NORMAL, 30)
masked(img, 'a_oil', '#1a1816', 8, 3, 5, 78, 0.64, 0.75, M.NORMAL, 55)
masked(img, 'a_pores', '#161513', 16, 16, 6, 74, 0.66, 0.70, M.NORMAL, 80)
s = sl('a_joint'); rect(s, img, JOINT - 5, 0, 10, S, '#262421'); rect(s, img, 0, JOINT - 5, S, 10, '#262421'); blur(s, 2)
s = sl('a_chips')
for (x, y, rx, ry) in CHIPS: ell(s, img, x, y, rx, ry, '#3a3835', feather=10)
s = sl('a_cracks')
for c in CR: stroke(s, c, 6, '#141311')
blur(s, 1.2)
masked(img, 'a_wet', '#3a3936', PUD['xs'], PUD['ys'], PUD['detail'], PUD['seed'], PUD['lo'], PUD['hi'], M.NORMAL, 85)   # wet = dy_concrete_wet

group(img, 'rough')
r = noise(img, 'r_base', 5, 5, 6, 79, lo=0.2, hi=0.8); levels(r, 0, 1, 0.55, 0.95)
masked(img, 'r_oil', '#606060', 8, 3, 5, 78, 0.64, 0.75, M.NORMAL, 60)
masked(img, 'r_puddle', '#0d0d0d', PUD['xs'], PUD['ys'], PUD['detail'], PUD['seed'], PUD['lo'], PUD['hi'], M.NORMAL, 100)   # still water ~0.05

group(img, 'ao')
layer(img, 'ao_base', '#ffffff')
s = sl('ao_cracks')
for c in CR: stroke(s, c, 9, '#000000')
blur(s, 3)
masked(img, 'ao_pores', '#000000', 16, 16, 6, 74, 0.66, 0.70, M.NORMAL, 70)
noise(img, 'ao_var', 6, 6, 6, 80, lo=0.3, hi=0.7, mode=M.OVERLAY, op=25)

group(img, 'puddle')
layer(img, 'p_black', '#000000')
masked(img, 'p_white', '#ffffff', PUD['xs'], PUD['ys'], PUD['detail'], PUD['seed'], PUD['lo'], PUD['hi'])

N = 'concrete_wet'
fit_group(img, 'albedo', 0.30)
print(save_xcf(img, SRC + N + '.xcf'))
print(export_group(img, 'albedo', OUT + N + '_albedo.png'))
print(export_group(img, 'height', OUT + N + '_normal.png', normal_post(4.0, 1.0)))
print(export_orm(img, 'ao', 'rough', 0.0, OUT + N + '_orm.png'))
print(export_group(img, 'puddle', OUT + N + '_puddle_mask.png'))
CONC_IMG = img
