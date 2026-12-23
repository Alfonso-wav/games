

# ---- v2 (T-625.6): caldera en el anexo oeste, chimenea, red de cobre, reloj, cisterna y vapor
STEAMS = []     # (clave, base, altura, radio, deriva): se construyen tras deformar la casa


def zl(x):
    """cota de la cara superior del tejado del anexo oeste (cobertizo a un agua pegado al muro oeste)."""
    return 4.22 - (-5.2 - x) * .3438


def cr(M, pts, r=.04, ce=.45, joints=True):
    copper_run(M, pts, r=r, clamp_every=ce)
    if joints:
        for p in pts[1:-1]:
            sph(M, 'brass', Vector(p), r * 1.45, seg=12, rings=7)


def boiler(M, rng):
    """Caldera horizontal remachada bajo un cobertizo de ladrillo en la fachada oeste; chimenea alta de hierro."""
    X0, X1, Y0, Y1 = -8.4, -5.2, -1.35, 3.35
    # muro norte de ladrillo (hasta el tejado) y muro oeste bajo (deja ver el tambor)
    pts = [(-5.2, 3.0, 0), (-8.4, 3.0, 0), (-8.4, 3.0, zl(-8.4) - .12), (-5.2, 3.0, zl(-5.2) - .12)]
    prism(M, 'brick', pts, Vector((0, .2, 0)))
    bx(M, 'brick', -8.4, -8.2, -1.2, 3.2, 0, 1.0, bev=0)
    bx(M, 'stone2', -8.46, -8.14, -1.26, 3.26, 1.0, 1.08, bev=.01)
    # tejado de una agua + chapa de plomo en el encuentro con el muro
    pts = [(-5.2, Y0, zl(-5.2)), (-8.4, Y0, zl(-8.4)), (-8.4, Y0, zl(-8.4) - .12), (-5.2, Y0, zl(-5.2) - .12)]
    prism(M, 'burnt', pts, Vector((0, Y1 - Y0, 0)))
    bx(M, 'patina', -5.34, -5.18, Y0, Y1, zl(-5.2) - .02, zl(-5.2) + .14, bev=.004)
    ct = math.atan(.3438)
    et = Vector((cos(ct), 0, sin(ct)))
    n = Vector((-sin(ct), 0, cos(ct)))
    ex = et.cross(n)
    nt = tiles(M, rng, Vector((-8.4, Y1 if ex.y < 0 else Y0, zl(-8.4))), ex, et, n, 3.2 / cos(ct) - .05, lambda s: (0.0, Y1 - Y0),
               damage=[((-7.0, 1.0), .6, .8)])
    # postes y viga frontal de hierro
    for px in (-5.6, -8.2):
        bx(M, 'iron', px - .06, px + .06, -1.32, -1.2, 0, zl(px) - .24, bev=.004)
    pts = [(-5.2, -1.3, zl(-5.2) - .12), (-8.4, -1.3, zl(-8.4) - .12), (-8.4, -1.3, zl(-8.4) - .27), (-5.2, -1.3, zl(-5.2) - .27)]
    prism(M, 'iron', pts, Vector((0, .14, 0)))
    # tambor: cilindro horizontal (eje Y) remachado sobre dos cunas de ladrillo
    cx_, cz, r = -6.3, 1.7, .78
    for yy in (-.2, 1.9):
        bx(M, 'brick', cx_ - .7, cx_ + .7, yy - .25, yy + .25, 0, 1.0, bev=0)
    lathe(M, 'iron', [(0, -.9), (r * .9, -.9), (r, -.84), (r, 2.6), (r * .9, 2.66), (0, 2.66)],
          Vector((cx_, 0, cz)), (0, 1, 0), 36, closed=False)
    for yb in (-.55, .35, 1.25, 2.15):
        lathe(M, 'iron', [(r * 1.0, yb - .05), (r * 1.03, yb - .05), (r * 1.03, yb + .05), (r * 1.0, yb + .05)],
              Vector((cx_, 0, cz)), (0, 1, 0), 36, closed=True)
        for ak in range(18):
            aa = radians(ak * 20 + 7)
            sph(M, 'iron', Vector((cx_ + r * 1.03 * cos(aa), yb, cz + r * 1.03 * sin(aa))), .017, seg=6, rings=4)
    # frente: placa con puerta de hogar y brasas
    bx(M, 'iron', cx_ - .42, cx_ + .42, -1.02, -.9, 1.18, 2.1, bev=.012)
    bx(M, 'fire', cx_ - .22, cx_ + .22, -1.035, -1.02, 1.45, 1.85, bev=0)
    bx(M, 'iron', cx_ - .015, cx_ + .015, -1.045, -1.03, 1.45, 1.85, bev=0)
    bx(M, 'iron', cx_ - .22, cx_ + .22, -1.045, -1.03, 1.63, 1.67, bev=0)
    bx(M, 'iron', cx_ + .34, cx_ + .4, -1.06, -1.0, 1.5, 1.8, bev=.004)
    LIGHTS.append(('firebox', 'POINT', (cx_, -1.7, 1.7), 70, 'FF6A1F', .15))
    # domo de laton con valvula de seguridad
    lathe(M, 'brass', [(0, 2.4), (.34, 2.4), (.37, 2.58), (.31, 2.95), (.17, 3.1), (0, 3.16)], Vector((cx_, -.3, 0)), (0, 0, 1), 28, closed=False)
    cyl(M, 'brass', Vector((cx_, 1.6, 2.4)), Vector((cx_, 1.6, 2.78)), .07, seg=12)
    sph(M, 'iron', Vector((cx_, 1.6, 2.86)), .09, seg=12, rings=7)
    cyl(M, 'iron', Vector((cx_, 1.6, 2.78)), Vector((cx_ + .3, 1.6, 2.78)), .014, seg=6)
    sph(M, 'iron', Vector((cx_ + .32, 1.6, 2.78)), .05, seg=8, rings=5)
    STEAMS.append(('steam.b', (cx_, 1.6, 2.98), 1.7, .26, (1.0, -.4)))
    # ----- chimenea alta (tramos para que se doble con la casa), con bridas, tirante a la pared y dos vientos al tejado
    sx_, sy_ = cx_, .8
    zs = [2.3 + i * .95 for i in range(16)] + [16.8]
    cyl(M, 'iron', Vector((sx_, sy_, 2.3)), Vector((sx_, sy_, 2.95)), .27, r2=.16, seg=18)
    for a, b in zip(zs[:-1], zs[1:]):
        cyl(M, 'iron', Vector((sx_, sy_, a if a > 2.95 else 2.95)), Vector((sx_, sy_, b)), .16, seg=18)
    for z in (4.9, 7.3, 9.7, 12.1, 14.5):
        cyl(M, 'rust', Vector((sx_, sy_, z - .05)), Vector((sx_, sy_, z + .05)), .195, seg=18)
    cyl(M, 'patina', Vector((sx_, sy_, zl(sx_) - .25)), Vector((sx_, sy_, zl(sx_) + .35)), .34, r2=.19, seg=18)
    cyl(M, 'iron', Vector((sx_, sy_, 16.8)), Vector((sx_, sy_, 17.02)), .16, r2=.24, seg=18)
    for a in (0, 120, 240):
        c, s = cos(radians(a)), sin(radians(a))
        cyl(M, 'iron', Vector((sx_ + .2 * c, sy_ + .2 * s, 17.0)), Vector((sx_ + .2 * c, sy_ + .2 * s, 17.2)), .012, seg=6)
    cyl(M, 'iron', Vector((sx_, sy_, 17.16)), Vector((sx_, sy_, 17.46)), .36, r2=.0, seg=18)
    # tirante al muro (z=5.3) con placa
    cyl(M, 'iron', Vector((sx_ + .15, sy_, 5.3)), Vector((-5.22, sy_, 5.3)), .022, seg=8)
    bx(M, 'iron', -5.22, -5.18, sy_ - .1, sy_ + .1, 5.2, 5.4, bev=.004)
    # vientos al tejado
    zr_ = lambda x: 7 + 1.18 * (5.7 - abs(x))
    ang = math.atan(1.18)
    for yy in (-.9, 2.5):
        px = -3.4
        cyl(M, 'iron', Vector((sx_ + .12, sy_, 12.5)), Vector((px, yy, zr_(px) + .1)), .011, seg=6)
        boxm(M, 'iron', Vector((px, yy, zr_(px) + .08)), (.24, .24, .035), Matrix.Rotation(-ang, 3, 'Y'), bev=.004)
        sph(M, 'iron', Vector((px, yy, zr_(px) + .12)), .035, seg=8, rings=5)
    STEAMS.append(('steam.a', (sx_, sy_, 17.5), 6.0, 1.2, (3.8, -1.3)))
    return nt


def pipes(M, rng):
    r = .04
    cx_ = -6.3
    xw, zH = -5.4, 6.72
    # nodo A: del domo sube, atraviesa el tejado del anexo (collarin de plomo) y gira al muro oeste
    cr(M, [(cx_, -.3, 3.1), (cx_, -.3, 4.55), (xw, -.3, 4.55), (xw, -.3, zH)], r, .45)
    cyl(M, 'patina', Vector((cx_, -.3, zl(cx_) - .05)), Vector((cx_, -.3, zl(cx_) + .3)), .15, r2=.05, seg=14)
    sph(M, 'brass', Vector((xw, -.3, zH)), .1, seg=14, rings=8)
    cyl(M, 'copper', Vector((xw, -.3, 5.6)), Vector((xw - .22, -.3, 5.6)), .014, seg=8)
    gauge(M, Vector((xw - .26, -.3, 5.6)), (-1, 0, 0), .12)
    # rama sur: sobre las ventanas de la fachada oeste y de la sur, esquina del torreon, riser por el reloj, silbato
    pS = [(xw, -.3, zH), (xw, -4.56, zH), (2.62, -4.56, zH), (2.62, -6.8, zH), (2.62, -6.8, 10.4), (2.62, -7.2, 10.4), (5.5, -7.2, 10.4)]
    cr(M, pS, r, .45)
    # manguitos de laton y chorreones (solo sobre los pilares entre ventanas)
    for y, st in ((-3.6, .55), (-1.0, .6)):
        cyl(M, 'brass', Vector((xw, y - .05, zH)), Vector((xw, y + .05, zH)), r * 1.5, seg=14)
        streak(M, 'rust', -5.238, y, zH - .06, 'y', st, .05)
    for x, st in ((-4.8, .5), (-2.0, .6), (.2, .5)):
        cyl(M, 'brass', Vector((x - .05, -4.56, zH)), Vector((x + .05, -4.56, zH)), r * 1.5, seg=14)
        streak(M, 'rust', x, -4.438, zH - .06, 'x', st, .05)
    # ménsulas a la pared
    for y in (-3.9, -2.6, -1.3, 1.2, 2.4, 3.4):
        cyl(M, 'iron', Vector((xw, y, zH)), Vector((-5.2, y, zH)), .012, seg=6)
    for x in (-4.6, -2.0, 0.3, 2.0):
        cyl(M, 'iron', Vector((x, -4.56, zH)), Vector((x, -4.42, zH)), .012, seg=6)
    for z in (8.0, 9.4):
        cyl(M, 'iron', Vector((2.62, -6.8, z)), Vector((2.78, -6.8, z)), .012, seg=6)
    # valvula de volante sobre la sur (x=-2.4) con su purga
    vx = -2.4
    cyl(M, 'brass', Vector((vx - .11, -4.56, zH)), Vector((vx + .11, -4.56, zH)), .068, seg=16)
    cyl(M, 'copper', Vector((vx, -4.56, zH)), Vector((vx, -4.56, zH + .34)), .014, seg=8)
    wheel(M, 'iron', Vector((vx, -4.56, zH + .36)), (0, 0, 1), .14)
    cyl(M, 'brass', Vector((vx + .07, -4.56, zH)), Vector((vx + .07, -4.56, zH + .1)), .02, seg=8)
    STEAMS.append(('steam.c', (vx + .07, -4.56, zH + .14), 1.2, .22, (1.2, -.4)))
    # manometro sobre la sur
    cyl(M, 'copper', Vector((-4.2, -4.56, zH)), Vector((-4.2, -4.8, zH)), .014, seg=8)
    gauge(M, Vector((-4.2, -4.84, zH)), (0, -1, 0), .105)
    # manometro en el riser del torreon (mira al oeste)
    cyl(M, 'copper', Vector((2.62, -6.8, 9.0)), Vector((2.37, -6.8, 9.0)), .014, seg=8)
    gauge(M, Vector((2.33, -6.8, 9.0)), (-1, 0, 0), .11)
    # silbato: tres tubos colgando del colector bajo la cornisa
    for k, (xx, hh) in enumerate(((5.05, .52), (5.25, .82), (5.45, .62))):
        cyl(M, 'brass', Vector((xx, -7.2, 10.4)), Vector((xx, -7.2, 10.4 - hh)), .036, seg=12)
        cyl(M, 'brass', Vector((xx, -7.2, 10.4 - hh)), Vector((xx, -7.2, 10.4 - hh - .04)), .045, seg=12)
    sph(M, 'brass', Vector((5.5, -7.2, 10.4)), .06, seg=10, rings=6)
    STEAMS.append(('steam.d', (5.25, -7.2, 9.55), 1.6, .26, (1.3, -.9)))
    # rama norte (al estudio): baja por la esquina NO y recorre la fachada norte con T y volante
    pN = [(xw, -.3, zH), (xw, 4.56, zH), (xw, 4.56, 3.3), (1.9, 4.56, 3.3), (1.9, 4.40, 3.3)]
    cr(M, pN, r, .45)
    cyl(M, 'iron', Vector((1.9, 4.46, 3.3)), Vector((1.9, 4.43, 3.3)), .085, seg=14)
    for y, st in ((.9, .55), (3.5, .55)):
        cyl(M, 'brass', Vector((xw, y - .05, zH)), Vector((xw, y + .05, zH)), r * 1.5, seg=14)
        streak(M, 'rust', -5.238, y, zH - .06, 'y', st, .05)
    tx = -.9
    cyl(M, 'brass', Vector((tx, 4.56, 3.3 - .06)), Vector((tx, 4.56, 3.3 + .06)), .06, seg=14)
    copper_run(M, [(tx, 4.56, 3.3), (tx, 4.40, 3.3)], r=r * .8, clamp_every=.5)
    cyl(M, 'iron', Vector((tx, 4.46, 3.3)), Vector((tx, 4.43, 3.3)), .085, seg=14)
    cyl(M, 'copper', Vector((tx, 4.56, 3.3)), Vector((tx, 4.56, 3.62)), .014, seg=8)
    wheel(M, 'iron', Vector((tx, 4.56, 3.64)), (0, 0, 1), .11)
    for x in (-.3, -3.9, .6):
        cyl(M, 'brass', Vector((x - .04, 4.56, 3.3)), Vector((x + .04, 4.56, 3.3)), r * 1.5, seg=14)
        streak(M, 'rust', x, 4.438, 3.3 - .06, 'x', .55, .05)
    for x in (-4.6, -3.2, -1.9, -.2, 1.0):
        cyl(M, 'iron', Vector((x, 4.56, 3.3)), Vector((x, 4.46, 3.3)), .012, seg=6)


def clock(M, rng):
    """Reloj mecanico en la cara oeste del torreon (x=2.8, mira a -x): esfera, maquinaria vista y cilindro de vapor."""
    xf = 2.8
    yc, zc, R = -5.5, 9.5, .68
    cyl(M, 'dial', Vector((xf + .01, yc, zc)), Vector((xf - .09, yc, zc)), R, seg=40)
    torus(M, 'brass', Vector((xf - .085, yc, zc)), (1, 0, 0), R + .045, .045, seg=40, rseg=8)
    torus(M, 'iron', Vector((xf - .085, yc, zc)), (1, 0, 0), R - .1, .012, seg=36, rseg=6)
    for h in range(12):
        a = h * pi / 6
        big = h % 3 == 0
        rr_ = R - .08 - (.09 if big else .05)
        L = .16 if big else .09
        W = .045 if big else .025
        boxm(M, 'soot', Vector((xf - .092, yc - rr_ * sin(a), zc + rr_ * cos(a))), (.012, W, L), Matrix.Rotation(a, 3, 'X'), bev=0)
    # agujas a las 10:08 + eje
    for ang, ln, wd, zx in ((radians(304), .34, .05, .098), (radians(48), .52, .035, .114)):
        mid = Vector((xf - zx, yc - sin(ang) * ln / 2, zc + cos(ang) * ln / 2))
        boxm(M, 'iron', mid, (.016, wd, ln), Matrix.Rotation(ang, 3, 'X'), bev=0)
        tip = Vector((xf - zx, yc - sin(ang) * ln, zc + cos(ang) * ln))
        boxm(M, 'iron', tip, (.016, wd * 1.6, wd * 1.6), Matrix.Rotation(ang, 3, 'X') @ Matrix.Rotation(.785, 3, 'X'), bev=0)
    cyl(M, 'brass', Vector((xf - .1, yc, zc)), Vector((xf - .16, yc, zc)), .055, r2=.03, seg=14)
    # maquinaria vista bajo la esfera: placa, tren de engranajes con ejes que atraviesan la placa, cilindro de vapor
    bx(M, 'iron', xf - .05, xf - .01, -6.62, -4.62, 7.4, 8.9, bev=.01)
    gc1 = Vector((xf - .1, yc, 7.95))
    gc2 = Vector((xf - .1, yc, 7.95 + .42 + .2 - .035))
    gc3 = Vector((xf - .1, yc - (.42 + .16 - .035), 7.95))
    gear(M, 'brass', gc1, (1, 0, 0), .42, 16, .05, spokes=5)
    gear(M, 'brass', gc2, (1, 0, 0), .2, 9, .05, spokes=3)
    gear(M, 'brass', gc3, (1, 0, 0), .16, 7, .05, spokes=3)
    for g in (gc1, gc2, gc3):
        cyl(M, 'iron', g + Vector((.075, 0, 0)), g + Vector((-.05, 0, 0)), .03, seg=10)
    cy_x, cy_y = xf - .12, -6.52
    cyl(M, 'brass', Vector((cy_x, cy_y, 7.15)), Vector((cy_x, cy_y, 7.95)), .09, seg=16)
    cyl(M, 'iron', Vector((cy_x, cy_y, 7.95)), Vector((cy_x, cy_y, 8.12)), .02, seg=8)
    crank = gc3 + Vector((-.03, -.1, .06))
    cyl(M, 'iron', Vector((cy_x, cy_y, 8.1)), crank, .015, seg=8)
    sph(M, 'iron', crank, .03, seg=8, rings=5)
    cyl(M, 'brass', Vector((cy_x, cy_y, 7.15)), Vector((cy_x, cy_y, 7.07)), .12, seg=16)
    cyl(M, 'copper', Vector((2.62, -6.8, 7.5)), Vector((cy_x + .02, cy_y, 7.5)), .02, seg=8)
    STEAMS.append(('steam.e', (cy_x - .1, cy_y, 7.98), 1.1, .2, (1.0, -.5)))
    LIGHTS.append(('w_clock', 'POINT', (2.0, yc, zc + .1), 45, 'FFB070', .15))


def cistern(M, rng):
    """Cisterna de cobre en la esquina NO, alimentada por la canal oeste; sale al anexo de la caldera."""
    cx_, cy2 = -7.0, 5.6
    zb, zt = 2.25, 3.85
    cyl(M, 'copper', Vector((cx_, cy2, zb - .02)), Vector((cx_, cy2, zt)), .75, seg=30)
    for z in (zb + .03, (zb + zt) / 2, zt - .03):
        cyl(M, 'patina', Vector((cx_, cy2, z - .03)), Vector((cx_, cy2, z + .03)), .78, seg=30)
    for z in (zb + .03, (zb + zt) / 2, zt - .03):
        for ak in range(24):
            aa = radians(ak * 15 + 4)
            sph(M, 'iron', Vector((cx_ + .78 * cos(aa), cy2 + .78 * sin(aa), z)), .016, seg=6, rings=4)
    cyl(M, 'patina', Vector((cx_, cy2, zt)), Vector((cx_, cy2, zt + .1)), .55, r2=.38, seg=26)
    cyl(M, 'iron', Vector((cx_, cy2, zt + .1)), Vector((cx_, cy2, zt + .16)), .1, seg=12)
    # armazon: 4 postes, travesaños, carriles superiores y vigas que sostienen el fondo
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(M, 'walnut.z', cx_ + sx * .62 - .08, cx_ + sx * .62 + .08, cy2 + sy * .62 - .08, cy2 + sy * .62 + .08, 0, zb, bev=.006)
    for z in (.9, 1.7):
        for sgn in (-1, 1):
            bx(M, 'walnut.x', cx_ - .62, cx_ + .62, cy2 + sgn * .62 - .04, cy2 + sgn * .62 + .04, z - .05, z + .05, bev=.004)
            bx(M, 'walnut.y', cx_ + sgn * .62 - .04, cx_ + sgn * .62 + .04, cy2 - .62, cy2 + .62, z - .05, z + .05, bev=.004)
    for sgn in (-1, 1):
        bx(M, 'walnut.x', cx_ - .75, cx_ + .75, cy2 + sgn * .62 - .06, cy2 + sgn * .62 + .06, zb - .1, zb, bev=.006)
    for sx in (-.3, .3):
        bx(M, 'walnut.y', cx_ + sx - .06, cx_ + sx + .06, cy2 - .68, cy2 + .68, zb - .2, zb - .1, bev=.006)
    # prolongacion de la canal oeste hasta la cisterna, con su poste
    bx(M, 'patina', -5.87, -5.73, 4.9, 5.85, 6.80, 6.93, bev=.004)
    bx(M, 'walnut.z', -5.87, -5.73, 5.71, 5.85, -.05, 6.80, bev=.006)
    gp = [(-5.8, 5.6, 6.8), (-5.8, 5.6, 4.5), (cx_, 5.6, 4.5), (cx_, 5.6, zt + .12)]
    copper_run(M, gp, r=.045, clamp_every=.5)
    for p in gp[1:-1]:
        sph(M, 'patina', Vector(p), .066, seg=12, rings=6)
    cyl(M, 'patina', Vector((-5.8, 5.6, 6.83)), Vector((-5.8, 5.6, 6.98)), .11, r2=.06, seg=12)
    for z in (6.0, 5.2):
        bx(M, 'iron', -5.85, -5.75, 5.58, 5.72, z - .03, z + .03, bev=.003)
    cyl(M, 'iron', Vector((-6.7, 5.6, 4.5)), Vector((-6.7, 5.6, 3.95)), .012, seg=6)
    # salida al anexo de la caldera: entra por el extremo trasero del tambor (y=2.66), con valvula de volante
    op = [(cx_, cy2, zb + .05), (cx_, cy2, .5), (-6.15, cy2, .5), (-6.15, 3.4, .5), (-6.15, 3.4, 1.7), (-6.15, 2.6, 1.7)]
    copper_run(M, op, r=.04, clamp_every=.6)
    for p in op[1:-1]:
        sph(M, 'brass', Vector(p), .058, seg=12, rings=6)
    bx(M, 'iron', -6.27, -6.03, 3.2, 3.28, 1.58, 1.82, bev=.006)
    cyl(M, 'iron', Vector((-6.15, 3.4, 1.1)), Vector((-6.15, 3.2, 1.1)), .012, seg=6)
    for (px, py) in ((-6.575, 5.6), (-6.15, 4.6)):
        bx(M, 'iron', px - .04, px + .04, py - .04, py + .04, -.02, .46, bev=.004)
    cyl(M, 'brass', Vector((-6.15, 4.32, .5)), Vector((-6.15, 4.48, .5)), .06, seg=14)
    cyl(M, 'copper', Vector((-6.15, 4.4, .5)), Vector((-6.15, 4.4, .86)), .014, seg=8)
    wheel(M, 'iron', Vector((-6.15, 4.4, .88)), (0, 0, 1), .12)
    cyl(M, 'copper', Vector((cx_ - .72, cy2, 3.0)), Vector((cx_ - .85, cy2, 3.0)), .014, seg=8)
    gauge(M, Vector((cx_ - .89, cy2, 3.0)), (-1, 0, 0), .09)
    streak(M, 'rust', cx_ + .5, cy2 - .76, 2.4, 'x', 1.0, .1)
    bx(M, 'water', cx_ - .9, cx_ + .9, cy2 - .9, cy2 + .9, .0, .004, bev=0)


def plume(M, key, base, h, rmax, drift):
    """penacho de vapor: solido de revolucion que se curva con el viento (+x/-y) segun sube."""
    bm = M[key]
    n0 = len(bm.verts)
    prof = [(0, 0), (.30, 0), (.50, .10), (.78, .30), (1.0, .55), (.92, .80), (.55, .95), (0, 1.0)]
    lathe(M, key, [(r * rmax, t * h) for r, t in prof], Vector(base), (0, 0, 1), 16, closed=False)
    bm.verts.ensure_lookup_table()
    for v in list(bm.verts)[n0:]:
        t = max(0.0, (v.co.z - base[2]) / h)
        v.co.x += drift[0] * t ** 1.7
        v.co.y += drift[1] * t ** 1.7
