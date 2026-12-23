

# ============================================================================= GEOMETRIA: volumen principal
F0, F1, ZW = .6, 3.9, 7.45          # suelo planta baja, suelo planta 1, remate de muro
PITCH = 1.18                        # tg del tejado (49.8 grados)
EAVE_X, EAVE_Z = 5.7, 7.0
S_ = Face('S', 0, -1, -4.4)
N_ = Face('N', 0, 1, 4.4)
W_F = Face('W', -1, 0, -5.2)
E_ = Face('E', 1, 0, 5.2)
TS = Face('TS', 0, -1, -7.0)
TE = Face('TE', 1, 0, 5.8)
TW = Face('TW', -1, 0, 2.8)
TN = Face('TN', 0, 1, -4.0)


def zr(x):          # cota del plano del tejado principal
    return EAVE_Z + PITCH * (EAVE_X - abs(x))


def hw_gable(z):
    return max(0., min(5.2, EAVE_X - (z + .12 - EAVE_Z) / PITCH))


def clip_g(z):
    h = hw_gable(z)
    return (-h, h)


def W_(u0, u1, z0, z1, lit=0, m=.055, kind='win', **kw):
    return dict(u0=u0, u1=u1, z0=z0, z1=z1, lit=lit, m=m, kind=kind, **kw)


OPS = {
    'S': [W_(-4.4, -3.2, 1.6, 3.0), W_(.95, 2.15, 1.6, 3.0, real=True, plane=-4.3), W_(-4.4, -3.2, 4.9, 6.3),
          W_(-1.7, -.5, 4.9, 6.3, 2), W_(.9, 2.1, 4.9, 6.3),
          dict(u0=-1.85, u1=-.60, z0=F0, z1=2.7, lit=0, m=.1, kind='door'),
          W_(0.0, 1.2, 9.2, 10.8, 0, kind='hatch'),
          # T-628.3b: el interior de la torre es transitable: la pared sur de la casa se abre dentro de ella (hueco x 3.2..4.4 y pared del lado torre)
          dict(u0=2.8, u1=4.8, z0=F0, z1=3.88, lit=0, m=.02, kind='void')],
    'N': [W_(-3.15, -1.65, 1.6, 3.0, 1, real=True, plane=4.3), W_(-1.4, -.2, 9.4, 10.8, 0)],
    'W': [W_(1.9, 3.1, 4.9, 6.3, 1, real=True, plane=-5.1), W_(-2.9, -1.7, 1.6, 3.0), W_(-2.9, -1.7, 4.9, 6.3, 2)],
    'E': [W_(-2.9, -1.7, 1.6, 3.0, blind=True, plane=5.1), W_(-2.9, -1.7, 4.9, 6.3), W_(.5, 1.7, 4.9, 6.3)],
    'TS': [W_(3.85, 4.75, 1.6, 3.0, blind=True, plane=-7.0), W_(3.85, 4.75, 4.9, 6.3), W_(3.85, 4.75, 8.3, 9.9, 1)],
    'TW': [W_(-6.0, -5.1, 4.9, 6.3, 2)],
    'TE': [W_(-6.0, -5.1, 4.9, 6.3), W_(-6.0, -5.1, 8.3, 9.9)],
}
# T-628.3b: zonas donde detras de la pared hay una sala real del interior (plano = cara exterior de su pared)
THIN = {
    'S': [dict(u0=-2.8, u1=5.1, z0=.6, z1=3.88, plane=-4.3)],
    'N': [dict(u0=-5.1, u1=0.0, z0=.6, z1=7.1, plane=4.3), dict(u0=0.0, u1=0.3, z0=.6, z1=3.8, plane=4.3)],
    'W': [dict(u0=-.3, u1=4.3, z0=.6, z1=7.1, plane=-5.1), dict(u0=-.6, u1=-.3, z0=.6, z1=3.8, plane=-5.1)],
    'E': [dict(u0=-4.3, u1=-.4, z0=.6, z1=3.88, plane=5.1)],
    'TS': [dict(u0=2.8, u1=4.8, z0=.6, z1=5.0, plane=-7.0, nocore=True)],
    'TW': [dict(u0=-7.0, u1=-4.1, z0=.6, z1=5.0, plane=2.8, nocore=True)],
}
FACES = {'S': S_, 'N': N_, 'W': W_F, 'E': E_, 'TS': TS, 'TW': TW, 'TE': TE, 'TN': TN}
WINDOWS = []     # (cara, op) para medir y para luces


def hatch(M, F, o):
    a, b, z0, z1 = o['u0'], o['u1'], o['z0'], o['z1']
    F.box(M, 'walnut.z', a - .08, a, -.05, .22, z0 - .06, z1 + .08)
    F.box(M, 'walnut.z', b, b + .08, -.05, .22, z0 - .06, z1 + .08)
    F.box(M, 'walnut.' + F.ax, a - .08, b + .08, -.05, .22, z1, z1 + .08)
    F.box(M, 'walnut.' + F.ax, a - .1, b + .1, -.08, .22, z0 - .06, z0)
    F.box(M, 'soot', a, b, .26, .28, z0, z1, bev=0)


LEAF = Mesh()
DOOR_HINGE = None


def door(M, F, o):
    a, b, z0, z1 = o['u0'], o['u1'], o['z0'], o['z1']
    # T-628.3b: un solo marco (el exterior acaba en el borde de la pared interior, d=.10) y umbral al ras del suelo interior
    F.box(M, 'walnut.z', a - .1, a, -.06, .10, z0, z1 + .12)
    F.box(M, 'walnut.z', b, b + .1, -.06, .10, z0, z1 + .12)
    F.box(M, 'walnut.' + F.ax, a - .1, b + .1, -.06, .10, z1, z1 + .12)
    F.box(M, 'stone2', a - .05, b + .05, -.10, .10, z0 - .04, z0)
    global DOOR_HINGE
    L_ = LEAF
    DOOR_HINGE = F.P(a, .145, z0)
    a, b = a + .004, b - .004
    F.box(L_, 'oak.z', a, b, .12, .17, z0 + .015, z1)
    for zc in (.4, 1.05, 1.7):
        F.box(L_, 'iron', a, b, .095, .12, z0 + zc, z0 + zc + .12, bev=.003)
        rivets(L_, 'iron', F.P(a + .1, .095, z0 + zc + .06), F.P(b - .1, .095, z0 + zc + .06), 6, -F.nout() * -1, .008)
    F.box(L_, 'win_dim', (a + b) / 2 - .17, (a + b) / 2 + .17, .105, .125, z1 - .55, z1 - .2, bev=0)
    c = F.P(b - .2, .08, z0 + 1.0)
    torus(L_, 'brass', c, F.nout(), .045, .009, 20, 6)
    cyl(L_, 'brass', F.P(b - .2, .12, z0 + 1.0), c + F.nout() * .01, .018, seg=10)


def build_walls(M, rng):
    for nm in ('S', 'N', 'W', 'E'):
        F = FACES[nm]
        ops = OPS[nm]
        if nm in ('S', 'N'):
            wall(M, F, -5.2, 5.2, F0, 13.75, ops, rng, clip=clip_g, dcore=(.015, .30), thin=THIN.get(nm, ()))
        else:
            wall(M, F, -4.4, 4.4, F0, ZW, ops, rng, dcore=(.015, .30), thin=THIN.get(nm, ()))
    # torre
    wall(M, TS, 2.8, 5.8, F0, 11.0, OPS['TS'], rng, dcore=(.015, .30), thin=THIN['TS'])
    wall(M, TW, -7.0, -4.0, F0, 11.0, OPS['TW'], rng, dcore=(.015, .30), thin=THIN['TW'])
    wall(M, TE, -7.0, -4.0, F0, 11.0, OPS['TE'], rng, dcore=(.015, .30))
    wall(M, TN, 2.8, 5.8, 6.7, 11.0, [], rng, dcore=(.015, .30))
    for nm in OPS:
        F = FACES[nm]
        for o in OPS[nm]:
            if o['kind'] == 'void':
                continue
            if o['kind'] == 'door':
                door(M, F, o)
            elif o['kind'] == 'hatch':
                hatch(M, F, o)
            else:
                window(M, F, o)
                WINDOWS.append((nm, o))
                if nm in ('S', 'TS', 'N') and o['lit'] == 0 and rng.random() < .7:
                    shutter(M, F, o, rng.choice((-1, 1)), rng.gauss(0, .05), rng)
    # postes de esquina
    for (cx, cy, z1) in ((-5.2, -4.4, ZW), (-5.2, 4.4, ZW), (5.2, 4.4, ZW), (2.8, -7.0, 11.0), (5.8, -7.0, 11.0), (5.8, -4.0, 11.0)):
        bx(M, 'walnut.z', cx - .1, cx + .1, cy - .1, cy + .1, F0, z1, bev=.006)
    # cornisa de torre
    bx(M, 'walnut.x', 2.62, 5.98, -7.18, -3.82, 11.0, 11.16, bev=.01)
    bx(M, 'burnt', 2.74, 5.86, -7.06, -3.94, 10.84, 11.0, bev=.004)


def plinth(M, rng):
    sides = [(True, -4.5, -5.3, 2.7, 1), (True, 4.5, -5.3, 5.3, -1), (False, -5.3, -4.5, 4.5, 1), (False, 5.3, -3.9, 4.5, -1),
             (True, -7.1, 2.7, 5.9, 1), (False, 2.7, -7.1, -4.5, 1), (False, 5.9, -7.1, -3.9, -1), (True, -3.9, 5.3, 5.9, -1)]
    for horiz, c, a0, a1, inw in sides:
        for r in range(3):
            p = a0 - rng.uniform(0, .5) * (r % 2)
            while p < a1 - .02:
                L = rng.uniform(.45, .95)
                q = min(p + L, a1)
                lo, hi = max(p, a0), q
                if horiz and c == -4.5 and hi > -1.95 and lo < -.5:     # T-628.3b: sin zocalo cruzando el hueco de la puerta
                    p = q
                    continue
                if hi - lo > .1:
                    j = rng.uniform(-.014, .004)
                    o0, o1 = (c + j, c + inw * .32) if inw > 0 else (c + inw * .32, c - j)
                    z0 = r * .2 + rng.uniform(-.004, .004)
                    if horiz:
                        bx(M, 'stone2', lo + .004, hi - .004, o0, o1, z0, z0 + .196, bev=.012)
                    else:
                        bx(M, 'stone2', o0, o1, lo + .004, hi - .004, z0, z0 + .196, bev=.012)
                p = q
        # losa de remate
        o0, o1 = (c - .04, c + inw * .34) if inw > 0 else (c + inw * .34, c + .04)
        if horiz and c == -4.5:
            bx(M, 'stone2', a0, -1.95, min(o0, o1), max(o0, o1), .6, .66, bev=.01)
            bx(M, 'stone2', -.5, a1, min(o0, o1), max(o0, o1), .6, .66, bev=.01)
        elif horiz:
            bx(M, 'stone2', a0, a1, min(o0, o1), max(o0, o1), .6, .66, bev=.01)
        else:
            bx(M, 'stone2', min(o0, o1), max(o0, o1), a0, a1, .6, .66, bev=.01)


def chevron(x0, x1, y, zlow, ztop):
    """seccion XZ del tejado a dos aguas (con espesor vertical ztop-zlow) en el plano y."""
    return [(-x1, y, zr(x1) - 0), (0, y, zr(0)), (x1, y, zr(x1)), (x1, y, zr(x1) - (ztop - zlow)),
            (0, y, zr(0) - (ztop - zlow)), (-x1, y, zr(x1) - (ztop - zlow))]


def build_roof(M, rng):
    # --- tablero (espesor vertical .12) y tapajuntas de hastial
    pts = [(-EAVE_X, -4.9, zr(EAVE_X)), (0, -4.9, zr(0)), (EAVE_X, -4.9, zr(EAVE_X)), (EAVE_X, -4.9, zr(EAVE_X) - .12),
           (0, -4.9, zr(0) - .12), (-EAVE_X, -4.9, zr(EAVE_X) - .12)]
    prism(M, 'burnt', pts, Vector((0, 9.8, 0)))
    for y0, y1 in ((-4.97, -4.87), (4.87, 4.97)):
        pts = [(-EAVE_X, y0, zr(EAVE_X) + .02), (0, y0, zr(0) + .02), (EAVE_X, y0, zr(EAVE_X) + .02), (EAVE_X, y0, zr(EAVE_X) - .32),
               (0, y0, zr(0) - .32), (-EAVE_X, y0, zr(EAVE_X) - .32)]
        prism(M, 'walnut.x', pts, Vector((0, y1 - y0, 0)))
    for sx in (-1, 1):
        bx(M, 'walnut.y', sx * 5.62 - .05 if sx < 0 else 5.62 - .05, sx * 5.62 + .05 if sx < 0 else 5.62 + .05, -4.97, 4.97, 6.74, 7.02, bev=.006)
        bx(M, 'patina', sx * 5.80 - .07 if sx < 0 else 5.73, sx * 5.80 + .07 if sx < 0 else 5.87, -4.9, 4.9, 6.80, 6.93, bev=.01)
    # --- caballete
    pts = [(-.55, -4.9, zr(.55) + .02), (0, -4.9, zr(0) + .1), (.55, -4.9, zr(.55) + .02), (.55, -4.9, zr(.55) - .04),
           (0, -4.9, zr(0) + .03), (-.55, -4.9, zr(.55) - .04)]
    prism(M, 'burnt', pts, Vector((0, 9.8, 0)))
    # --- tejas: dos faldones
    cnt = 0
    dmg = [((-3.4, .8), .85, .92), ((-1.4, -2.9), .6, .9), ((3.3, 2.2), .8, .9), ((1.6, -.5), .5, .85), ((4.3, -3.3), .5, .8)]
    sk = lambda p: (2.62 < p.x < 6.0 and -7.2 < p.y < -3.8)
    Ls = EAVE_X / (1 / sqrt(1 + PITCH ** 2))
    Ls = sqrt(EAVE_X ** 2 + (PITCH * EAVE_X) ** 2)
    for sx in (-1, 1):
        et = Vector((-sx * 1.0, 0, PITCH)).normalized()
        n = Vector((sx * PITCH, 0, 1.0)).normalized()
        ex = et.cross(n)
        org = Vector((sx * EAVE_X, 4.8 if ex.y < 0 else -4.8, EAVE_Z + .0))
        cnt += tiles(M, rng, org, ex, et, n, Ls, lambda s: (0.0, 9.6), skip=sk, damage=dmg)
    return cnt


def pyramid(M, rng, cx, cy, z0, half, z1):
    bm = M['burnt']
    B = [bm.verts.new(Vector(p)) for p in ((cx - half, cy - half, z0), (cx + half, cy - half, z0),
                                              (cx + half, cy + half, z0), (cx - half, cy + half, z0))]
    A = bm.verts.new(Vector((cx, cy, z1)))
    for i in range(4):
        try:
            bm.faces.new((B[i], B[(i + 1) % 4], A))
        except ValueError:
            pass
    try:
        bm.faces.new(B[::-1])
    except ValueError:
        pass
    Ls = sqrt(half * half + (z1 - z0) ** 2)
    cnt = 0
    for d in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        dv = Vector((d[0], d[1], 0))
        et = Vector((-d[0] * half / Ls, -d[1] * half / Ls, (z1 - z0) / Ls))
        n = Vector((d[0] * (z1 - z0) / Ls, d[1] * (z1 - z0) / Ls, half / Ls))
        ex = et.cross(n)
        bc = Vector((cx, cy, z0)) + dv * half
        org = bc - ex * half
        cnt += tiles(M, rng, org, ex, et, n, Ls - .05, lambda s: (half - (half * (1 - s / Ls) - .14), half + (half * (1 - s / Ls) - .14)),
                     damage=[((cx + 1.0, cy - 1.0), .6, .8)], tl=.36, pitch=.26)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(M, 'burnt', Vector((cx + sx * half, cy + sy * half, z0)), Vector((cx, cy, z1)), .045, seg=8)
    cyl(M, 'iron', Vector((cx, cy, z1 - .25)), Vector((cx, cy, z1 + .05)), .17, r2=.03, seg=12)
    cyl(M, 'iron', Vector((cx, cy, z1)), Vector((cx, cy, z1 + 1.15)), .018, seg=8)
    sph(M, 'copper', Vector((cx, cy, z1 + 1.15)), .06, seg=12, rings=6)
    return cnt


def chimney(M, cx, cy, zb, zt, wx, wy, tilt=(0, 0), yaw=0.):
    R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(tilt[0], 3, 'X') @ Matrix.Rotation(tilt[1], 3, 'Y')
    boxm(M, 'brick', Vector((cx, cy, (zb + zt - .3) / 2)), (wx, wy, zt - .3 - zb), R, bev=0)
    boxm(M, 'stone2', Vector((cx, cy, zt - .14)), (wx + .18, wy + .18, .1), R, bev=.01)
    boxm(M, 'brick', Vector((cx, cy, zt - .26)), (wx + .08, wy + .08, .14), R, bev=0)
    for px in (-.2, .2):
        cyl(M, 'burnt', Vector((cx + px * wx / .8, cy, zt - .09)), Vector((cx + px * wx / .8, cy, zt + .32)), .115, seg=12)
        cyl(M, 'soot', Vector((cx + px * wx / .8, cy, zt + .31)), Vector((cx + px * wx / .8, cy, zt + .33)), .09, seg=12)
