exec(open('./art/source/2d/textures/_gen_lib.py').read())
# hydraulic tile: 2x2 tiles of 1024 px (0.95 m each => 1.9 m trapdoor). Pigments: base #B8AE9C, a #7A4A3A, b #5E6A66.
BASE, PA, PB = '#b8ae9c', '#7a4a3a', '#5e6a66'
T = 1024


def build(var, N, seed0):
    img = newimg(N)

    def sl(name, mode=M.NORMAL, op=100.0):
        return layer(img, name, None, mode, op)

    def motif(d, which):
        for i in range(2):
            for j in range(2):
                x0, y0 = i * T, j * T
                if which == 'A':
                    rect(d, img, x0 + 48, y0 + 48, 928, 928, PB, wrap=False)
                    rect(d, img, x0 + 66, y0 + 66, 892, 892, BASE, wrap=False)
                    sx = 1 if i == 0 else -1
                    sy = 1 if j == 0 else -1
                    cx = 64 if i == 0 else 1984
                    cy = 64 if j == 0 else 1984
                    # outer-corner triangle: orientation mirrors per quadrant, 4 meet at wrap point
                    poly(d, img, [(cx, cy), (cx + sx * 330, cy), (cx, cy + sy * 330)], PA)
                    poly(d, img, [(cx + sx * 90, cy + sy * 90), (cx + sx * 250, cy + sy * 90), (cx + sx * 90, cy + sy * 250)], BASE)
                else:
                    pig, pig2 = (PB, PA) if (i + j) % 2 == 0 else (PA, PB)
                    cx, cy = x0 + 512, y0 + 512
                    poly(d, img, [(cx, cy - 450), (cx + 450, cy), (cx, cy + 450), (cx - 450, cy)], pig)
                    poly(d, img, [(cx, cy - 380), (cx + 380, cy), (cx, cy + 380), (cx - 380, cy)], BASE)
                    poly(d, img, [(cx, cy - 280), (cx + 280, cy), (cx, cy + 280), (cx - 280, cy)], pig2)
                    poly(d, img, [(cx, cy - 190), (cx + 190, cy), (cx, cy + 190), (cx - 190, cy)], BASE)
                    for (qx, qy) in [(x0 + 70, y0 + 70), (x0 + 834, y0 + 70), (x0 + 70, y0 + 834), (x0 + 834, y0 + 834)]:
                        rect(d, img, qx, qy, 120, 120, pig2, wrap=False)
                        rect(d, img, qx + 20, qy + 20, 80, 80, BASE, wrap=False)
        if which == 'A':
            # central rosette over the four middle corners (1024,1024)
            for (r, c) in [(380, PA), (320, BASE), (250, PB), (190, BASE), (120, PA), (60, BASE)]:
                ell(d, img, 1024, 1024, r, r, c, wrap=False)
            for k in range(8):
                a = k * math.pi / 4
                ell(d, img, int(1024 + 285 * math.cos(a)), int(1024 + 285 * math.sin(a)), 26, 26, BASE, wrap=False)
            poly(d, img, [(1024, 700), (1060, 1024), (1024, 1348), (988, 1024)], PA)
            poly(d, img, [(700, 1024), (1024, 988), (1348, 1024), (1024, 1060)], PA)

    JOINTS = [0, T]

    def joints(d, c, w):
        for j in JOINTS:
            rect(d, img, j - w // 2, 0, w, S, c)
            rect(d, img, 0, j - w // 2, S, w, c)

    # ---- height
    group(img, 'height')
    layer(img, 'h_base', '#909090')
    s = sl('h_joint'); joints(s, '#202020', 16); blur(s, 4)
    noise(img, 'h_a', 7, 7, 6, seed0 + 1, lo=0.3, hi=0.7, mode=M.OVERLAY, op=40)
    noise(img, 'h_fine', 16, 16, 8, seed0 + 2, lo=0.3, hi=0.7, mode=M.OVERLAY, op=30)
    masked(img, 'h_chips', '#303030', 16, 16, 8, seed0 + 3, 0.665, 0.685)
    s = sl('h_corners')
    for (x, y) in [(0, 0), (T, 0), (0, T), (T, T), (700, 120), (260, 1300)]: ell(s, img, x, y, 60, 45, '#383838', feather=10)
    s = sl('h_cracks')
    for c in [[(300, 200), (340, 420), (300, 640), (380, 900)], [(1300, 1100), (1400, 1250), (1340, 1500), (1450, 1800)]]: stroke(s, c, 5, '#000000')
    blur(s, 1.5)

    # ---- albedo
    group(img, 'albedo')
    layer(img, 'a_base', BASE)
    p = sl('a_pigment'); motif(p, var)
    noise(img, 'a_mottle', 5, 5, 6, seed0 + 4, lo=0.25, hi=0.75, mode=M.OVERLAY, op=55)
    noise(img, 'a_fine', 16, 16, 8, seed0 + 2, lo=0.3, hi=0.7, mode=M.OVERLAY, op=30)
    masked(img, 'a_patina', '#6e6350', 4, 4, 6, seed0 + 5, 0.45, 0.75, M.NORMAL, 45)       # yellowed patina / wear
    masked(img, 'a_damp', '#4a4338', 3, 3, 5, seed0 + 6, 0.58, 0.80, M.NORMAL, 50)          # damp
    masked(img, 'a_coal', '#26221d', 6, 6, 7, seed0 + 7, 0.60, 0.78, M.NORMAL, 45)          # coal dust
    masked(img, 'a_chips', '#7d7870', 16, 16, 8, seed0 + 3, 0.665, 0.685)                    # glaze chipped, grey cement bed
    s = sl('a_joint_dirt', M.NORMAL, 70); joints(s, '#2c261e', 34); blur(s, 14)
    s = sl('a_joint'); joints(s, '#3b352c', 10); blur(s, 2)
    s = sl('a_lime', M.NORMAL, 35); joints(s, '#d9d3c4', 5); blur(s, 3)
    s = sl('a_corners')
    for (x, y) in [(0, 0), (T, 0), (0, T), (T, T), (700, 120), (260, 1300)]:
        ell(s, img, x, y, 62, 47, '#6b665e', feather=8)
        ell(s, img, x + 6, y + 6, 40, 28, '#3f3a33', feather=6)
    s = sl('a_cracks')
    for c in [[(300, 200), (340, 420), (300, 640), (380, 900)], [(1300, 1100), (1400, 1250), (1340, 1500), (1450, 1800)]]: stroke(s, c, 5, '#1c1814')
    blur(s, 1.0)
    noise(img, 'a_var', 6, 6, 6, seed0 + 8, lo=0.3, hi=0.7, mode=M.OVERLAY, op=25)

    # ---- roughness
    group(img, 'rough')
    r = noise(img, 'r_base', 5, 5, 6, seed0 + 9, lo=0.2, hi=0.8); levels(r, 0, 1, 0.45, 0.88)
    s = sl('r_joint'); joints(s, '#f0f0f0', 24); blur(s, 6)
    masked(img, 'r_polish', '#555555', 3, 3, 5, seed0 + 5, 0.45, 0.75, M.NORMAL, 60)        # foot-worn centres are smoother
    masked(img, 'r_damp', '#404040', 3, 3, 5, seed0 + 6, 0.58, 0.80, M.NORMAL, 50)
    masked(img, 'r_chips', '#f4f4f4', 16, 16, 8, seed0 + 3, 0.665, 0.685)

    # ---- ao
    group(img, 'ao')
    layer(img, 'ao_base', '#ffffff')
    s = sl('ao_joint'); joints(s, '#000000', 22); blur(s, 9)
    masked(img, 'ao_chips', '#202020', 16, 16, 8, seed0 + 3, 0.665, 0.685, M.NORMAL, 70)
    s = sl('ao_cracks')
    for c in [[(300, 200), (340, 420), (300, 640), (380, 900)], [(1300, 1100), (1400, 1250), (1340, 1500), (1450, 1800)]]: stroke(s, c, 8, '#000000')
    blur(s, 3)
    noise(img, 'ao_var', 6, 6, 6, seed0 + 10, lo=0.3, hi=0.7, mode=M.OVERLAY, op=20)

    fit_group(img, 'albedo', 0.62)
    print(save_xcf(img, SRC + N + '.xcf'))
    print(export_group(img, 'albedo', OUT + N + '_albedo.png'))
    print(export_group(img, 'height', OUT + N + '_normal.png', normal_post(4.0, 1.0)))
    print(export_orm(img, 'ao', 'rough', 0.0, OUT + N + '_orm.png'))
    return img
