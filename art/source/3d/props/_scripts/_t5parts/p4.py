

# ============================================================================= DETALLE: entrada, anexo-caldera, tuberias, polea, cisterna, entorno
LIGHTS = []     # (nombre, tipo, loc, energia, color, size)


def streak(M, k, x, y, z, ax, ln, w=.06):
    """chorreron bajo un herraje, pegado a la pared (ax = 'x': cara N/S (y fija); 'y': cara E/W (x fija))."""
    if ax == 'x':
        bx(M, k, x - w / 2, x + w / 2, y - .002, y + .002, z - ln, z, bev=0)
    else:
        bx(M, k, x - .002, x + .002, y - w / 2, y + w / 2, z - ln, z, bev=0)


def entrance(M, rng):
    cx = -1.225
    bx(M, 'stone2', cx - .9, cx + .9, -5.5, -4.4, -.05, .54, bev=.01)
    for i in range(9):          # tablas del rellano
        if i == 5 and rng.random() < .9:
            continue
        x0 = cx - .9 + i * .2
        bx(M, 'oak.y', x0 + .005, x0 + .195, -5.5, -4.42, .54, .6, bev=.004)
    for k, (y0, y1, top) in enumerate(((-5.8, -5.5, .45), (-6.1, -5.8, .30), (-6.4, -6.1, .15))):
        j = rng.uniform(-.03, .03)
        bx(M, 'stone2', cx - .8 + j, cx + .8 + j, y0, y1, -.05, top, bev=.012)
    # marquesina
    R = Matrix.Rotation(.2, 3, 'X')
    boxm(M, 'slate', Vector((cx, -4.95, 3.28)), (2.1, 1.1, .06), R, bev=.004)
    boxm(M, 'burnt', Vector((cx, -4.95, 3.22)), (2.12, 1.1, .05), R, bev=0)
    for px in (cx - .85, cx + .85):
        bx(M, 'walnut.z', px - .06, px + .06, -5.51, -5.39, .6, 3.04, bev=.006)
        cyl(M, 'iron', Vector((px, -5.4, 2.75)), Vector((px, -4.5, 3.18)), .02, seg=8)
    # farol de gas junto a la puerta
    lx, lz = -.3, 2.25
    bx(M, 'iron', lx - .04, lx + .04, -4.46, -4.41, lz - .08, lz + .28, bev=.004)
    cyl(M, 'iron', Vector((lx, -4.45, lz + .1)), Vector((lx, -4.82, lz + .1)), .014, seg=8)
    cyl(M, 'iron', Vector((lx, -4.82, lz + .1)), Vector((lx, -4.82, lz + .15)), .09, r2=.03, seg=12)
    cyl(M, 'gas', Vector((lx, -4.82, lz - .14)), Vector((lx, -4.82, lz + .1)), .075, seg=14)
    cyl(M, 'iron', Vector((lx, -4.82, lz - .17)), Vector((lx, -4.82, lz - .14)), .085, r2=.05, seg=12)
    for a in (0, 90, 180, 270):
        c, s = cos(radians(a)), sin(radians(a))
        cyl(M, 'iron', Vector((lx + .077 * c, -4.82 + .077 * s, lz - .14)), Vector((lx + .077 * c, -4.82 + .077 * s, lz + .1)), .006, seg=6)
    LIGHTS.append(('gaslamp', 'POINT', (lx, -4.9, lz - .02), 160, 'FFC27A', .3))   # T-628.3e: foco de .3 m (globo de cristal): la sombra del cajon sobre el muro dejaba de ser un rectangulo duro que parecia mancha
    copper_run(M, [(lx + .06, -4.44, .66), (lx + .06, -4.44, lz - .1), (lx, -4.44, lz - .1)], r=.012, clamp_every=.6)
    streak(M, 'stain', lx, -4.436, lz - .08, 'x', .5, .08)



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
    zs = [2.3 + i * .95 for i in range(14)] + [15.4]
    cyl(M, 'iron', Vector((sx_, sy_, 2.3)), Vector((sx_, sy_, 2.95)), .27, r2=.16, seg=18)
    for a, b in zip(zs[:-1], zs[1:]):
        cyl(M, 'iron', Vector((sx_, sy_, a if a > 2.95 else 2.95)), Vector((sx_, sy_, b)), .16, seg=18)
    for z in (4.9, 7.3, 9.7, 12.1, 14.5):
        cyl(M, 'rust', Vector((sx_, sy_, z - .05)), Vector((sx_, sy_, z + .05)), .195, seg=18)
    cyl(M, 'patina', Vector((sx_, sy_, zl(sx_) - .25)), Vector((sx_, sy_, zl(sx_) + .35)), .34, r2=.19, seg=18)
    cyl(M, 'iron', Vector((sx_, sy_, 15.4)), Vector((sx_, sy_, 15.62)), .16, r2=.24, seg=18)
    for a in (0, 120, 240):
        c, s = cos(radians(a)), sin(radians(a))
        cyl(M, 'iron', Vector((sx_ + .2 * c, sy_ + .2 * s, 15.6)), Vector((sx_ + .2 * c, sy_ + .2 * s, 15.8)), .012, seg=6)
    cyl(M, 'iron', Vector((sx_, sy_, 15.76)), Vector((sx_, sy_, 16.06)), .36, r2=.0, seg=18)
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
    STEAMS.append(('steam.a', (sx_, sy_, 16.1), 5.0, 1.3, (3.8, -1.3)))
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
    # T-628.3b: sin placa de hierro de 2 x 1,5 m tras los engranajes (era el trozo negro bajo la esfera); los ejes se clavan en el entablado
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


def hoist(M, rng):
    hx = .6
    zb = 11.85
    bx(M, 'walnut.y', hx - .07, hx + .07, -6.25, -4.42, zb - .08, zb + .08, bev=.006)
    cyl(M, 'walnut.y', Vector((hx, -4.45, 10.9)), Vector((hx, -5.7, zb - .05)), .05, seg=8)
    bx(M, 'iron', hx - .09, hx + .09, -4.44, -4.4, zb - .15, zb + .15, bev=.004)
    # polea en la punta de la viga
    torus(M, 'iron', Vector((hx, -6.1, zb - .22)), (1, 0, 0), .11, .02, seg=18, rseg=6)
    cyl(M, 'iron', Vector((hx - .06, -6.1, zb - .22)), Vector((hx + .06, -6.1, zb - .22)), .02, seg=8)
    bx(M, 'iron', hx - .07, hx - .06, -6.18, -6.02, zb - .34, zb - .05, bev=0)
    bx(M, 'iron', hx + .06, hx + .07, -6.18, -6.02, zb - .34, zb - .05, bev=0)
    # cuerda -> cajon colgado frente a la trampilla -> cuerda de vuelta, guiada por dos brazos de hierro, al cabrestante
    rope(M, Vector((hx, -6.1, zb - .33)), Vector((hx, -6.1, 2.95)))
    bx(M, 'oak.z', hx - .32, hx + .32, -6.42, -5.78, 2.2, 2.8, bev=.01)
    for z in (2.35, 2.65):
        bx(M, 'iron', hx - .33, hx + .33, -6.43, -5.77, z - .02, z + .02, bev=.004)
    cyl(M, 'iron', Vector((hx, -6.1, 2.8)), Vector((hx, -6.1, 2.93)), .018, seg=8)
    rope(M, Vector((hx, -6.1, zb - .12)), Vector((hx, -4.7, zb - .12)))
    rope(M, Vector((hx, -4.7, zb - .12)), Vector((hx, -4.7, 1.27)))
    rope(M, Vector((hx, -4.7, 1.27)), Vector((hx, -4.575, 1.2)))
    for z in (8.0, 4.5):
        cyl(M, 'iron', Vector((hx, -4.43, z)), Vector((hx, -4.7, z)), .012, seg=6)
        sph(M, 'iron', Vector((hx, -4.7, z)), .026, seg=8, rings=5)
    # cabrestante de mano en la pared
    wy = -4.5
    bx(M, 'iron', hx - .27, hx - .23, wy - .07, wy + .07, .95, 1.4, bev=.003)
    bx(M, 'iron', hx + .23, hx + .27, wy - .07, wy + .07, .95, 1.4, bev=.003)
    cyl(M, 'walnut.x', Vector((hx - .25, wy, 1.2)), Vector((hx + .25, wy, 1.2)), .075, seg=12)
    cyl(M, 'iron', Vector((hx + .25, wy, 1.2)), Vector((hx + .42, wy, 1.2)), .014, seg=8)
    cyl(M, 'iron', Vector((hx + .42, wy, 1.2)), Vector((hx + .42, wy - .16, 1.05)), .012, seg=6)
    cyl(M, 'walnut.x', Vector((hx + .38, wy - .16, 1.05)), Vector((hx + .5, wy - .16, 1.05)), .02, seg=8)
    streak(M, 'rust', hx, -4.436, .95, 'x', .35, .12)


def tree(M, rng, p, d, ln, r, depth):
    q = p + d * ln
    seg = 12 if depth >= 4 else (10 if depth >= 2 else 8)
    cyl(M, 'burnt.z', p, q, r, r2=r * .62, seg=seg)
    if depth <= 0 or r < .018:
        return
    n = 2 if depth > 1 else rng.choice((1, 2))
    for i in range(n + (1 if depth == 4 else 0)):
        ang = rng.uniform(.3, .75)
        ax = Vector((rng.gauss(0, 1), rng.gauss(0, 1), 0)).normalized()
        nd = (d * cos(ang) + ax * sin(ang) + Vector((0, 0, .12))).normalized()
        tree(M, rng, q, nd, ln * rng.uniform(.68, .86), r * .62, depth - 1)


# ----------------------------------------------------------------------------- deformacion (casa torcida)
def sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def defo_xyz(x, y, z):
    dx = -.5 * max(0.0, (z - .6) / 13.0) ** 1.5                                  # cuerpo inclinado hacia el oeste
    mk = max(0.0, min(1.0, (-4.0 - y) / 3.0)) * sm((x - 1.9) / .4)               # el torreon se inclina al este
    dx += .8 * mk * min(max(z - .6, 0.0) / 10.4, 1.0) ** 1.5
    w = 1 - sm((abs(x) - 5.6) / .7)
    c = max(0.0, min(1.0, (z - 7.2) / 6.55))
    dz = -.55 * max(0.0, 1 - (y / 5.2) ** 2) * c * w                              # cumbrera combada
    return x + dx, y, z + dz


def DEFO(p):
    return Vector(defo_xyz(p[0], p[1], p[2]))


# ----------------------------------------------------------------------------- terreno
XA, XB, YA, YB = -27.0, 22.0, -38.0, 24.0


def hfbig(x, y):
    r = math.hypot(x, y)
    a = 4.5 * sm((r - 55) / 75) * (.5 + .5 * sin(x * .045 + 1.3) * cos(y * .05 - .4))
    b = 6.0 * sm((r - 90) / 110) * (.5 + .5 * sin(x * .02 - .8) * sin(y * .025 + 2.0))
    mi = .25 * sin(x * .31 + y * .17) * sm((r - 18) / 30)
    return a + b + mi - .05


def rect_d(x, y, x0, x1, y0, y1):
    return math.hypot(max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1))


def ffade(x, y):
    d = min(rect_d(x, y, -9.2, 6.4, -7.3, 6.8), rect_d(x, y, -2.6, .2, -60.0, -6.0))
    return sm((d - .8) / 4.2)


def gdet(x, y):
    return (.05 * sin(x * .9 + 1.1) * sin(y * .7 + .3) + .035 * sin(x * 1.7 + y * 1.3 + 2.0)
            + .03 * sin(y * 2.3 - x * .5 + .7) + .03 * sin(x * .35 + y * .2))


def Bf(x, y):
    return sm(min(x - XA, XB - x, y - YA, YB - y) / 5.9)


def xcf(y):
    return -1.2 + .1 * sin(y * .4)


def rutterm(x, y):
    if y > -10.8:
        return 0.0
    f = sm((-y - 10.8) / 1.7)
    xc = xcf(y)
    t = 0.0
    for s in (-1, 1):
        d = .09 + sum(.06 * math.exp(-((y - y0) / .9) ** 2) for y0 in (-12.8, -15.4, -18.2))
        t -= d * math.exp(-.5 * ((x - xc - s * .65) / .38) ** 2)
    t += .04 * math.exp(-.5 * ((x - xc) / .3) ** 2)
    return f * t


def depr(x, y):
    return (-.07 * math.exp(-.5 * ((x - 2.8) ** 2 + (y + 9.2) ** 2) / 1.3 ** 2)
            - .06 * math.exp(-.5 * ((x + 4.2) ** 2 + (y + 8.6) ** 2) / 1.1 ** 2))


def Zn(x, y):
    B = Bf(x, y)
    return ffade(x, y) * (hfbig(x, y) + gdet(x, y) * B) + rutterm(x, y) * B + depr(x, y)


def Zfar(x, y):
    inn = sm(min(x - XA, XB - x, y - YA, YB - y) / 4.0)
    return hfbig(x, y) - .03 - .5 * inn


def ground_z(x, y):
    return Zn(x, y) if (XA < x < XB and YA < y < YB) else Zfar(x, y)


def grid_solid(M, key, xa, xb, ya, yb, nx, ny, hf, zs):
    """malla cerrada (cara superior + faldon + fondo) para que las normales salgan bien."""
    bm = M[key]
    V = []
    for i in range(nx + 1):
        col = []
        for j in range(ny + 1):
            x = xa + (xb - xa) * i / nx
            y = ya + (yb - ya) * j / ny
            col.append(bm.verts.new((x, y, hf(x, y))))
        V.append(col)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
    ring = [V[i][0] for i in range(nx)] + [V[nx][j] for j in range(ny)] + [V[i][ny] for i in range(nx, 0, -1)] + [V[0][j] for j in range(ny, 0, -1)]
    bot = [bm.verts.new((v.co.x, v.co.y, zs)) for v in ring]
    n = len(ring)
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((ring[k], bot[k], bot[k2], ring[k2]))
    bm.faces.new(bot[::-1])


def puddle(M, cx, cy, L, rmax=3.2, na=28):
    """charco cerrado: el borde se busca donde el terreno sube hasta el nivel del agua."""
    pts = []
    for k in range(na):
        a = 2 * pi * k / na
        r = 0.0
        while r < rmax and ground_z(cx + r * cos(a), cy + r * sin(a)) < L:
            r += .04
        rr = r * 1.03 + .01
        pts.append((cx + rr * cos(a), cy + rr * sin(a)))
    bm = M['water']
    c1 = bm.verts.new((cx, cy, L))
    c0 = bm.verts.new((cx, cy, L - .02))
    t = [bm.verts.new((px, py, L)) for px, py in pts]
    b = [bm.verts.new((px, py, L - .02)) for px, py in pts]
    for k in range(na):
        k2 = (k + 1) % na
        bm.faces.new((c1, t[k], t[k2]))
        bm.faces.new((c0, b[k2], b[k]))
        bm.faces.new((t[k], b[k], b[k2], t[k2]))


def environment(M, rng):
    grid_solid(M, 'dirt', XA, XB, YA, YB, 148, 188, Zn, -1.2)
    grid_solid(M, 'terrain', -220.0, 220.0, -220.0, 220.0, 100, 100, Zfar, -4.0)
    # sendero de losas hasta los escalones, a ras del suelo (resalte <= 1 cm)
    y = -6.7
    while y > -10.6:
        x = -1.225 + rng.gauss(0, .1)
        bx(M, 'stone2', x - rng.uniform(.3, .4), x + rng.uniform(.3, .4), y - .3, y + .3, -.05, .008, bev=.004)
        y -= rng.uniform(.62, .78)
    # charcos: dos hundimientos junto al sendero y tres en las roderas
    for (cx, cy, dd) in ((2.8, -9.2, .035), (-4.2, -8.6, .03)):
        puddle(M, cx, cy, ground_z(cx, cy) + dd)
    for y0 in (-12.8, -15.4, -18.2):
        for s in (-1, 1):
            cx = xcf(y0) + s * .65
            puddle(M, cx, y0, ground_z(cx, y0) + .055)
    # valla frontal con cancela: pasillo libre entre postes -1.69 .. -.71 (0.98 m)
    fy = -10.5
    gl, gr = -2.25, -.15      # T-628.3b: paso libre 1,96 m entre caras de poste (>= 1,8 m con las estacas torcidas), centrado en x = -1,2
    for x in [-9 + i * 1.8 for i in range(11) if i != 4 and abs(-9 + i * 1.8 + 1.2) > 1.4] + [gl, gr]:
        if x > 9.1:
            continue
        h = 1.55 if x in (gl, gr) else 1.3
        tl = rng.gauss(0, .03)
        if x == gl:
            tl = -abs(tl)       # los postes de la cancela se inclinan hacia fuera, nunca sobre el paso
        elif x == gr:
            tl = abs(tl)
        bx(M, 'walnut.z', x - .07, x + .07, fy - .07, fy + .07, -.35, h, bev=.006,
           R=Matrix.Rotation(tl, 3, 'Y'))
    for z in (.45, .95):
        for a, b in ((-9, gl), (gr, 9)):
            bx(M, 'walnut.x', a, b, fy + .06, fy + .1, z - .04, z + .04, bev=.004,
               R=Matrix.Rotation(rng.gauss(0, .01), 3, 'Y'))
    x = -9.0
    while x < 9.0:
        if not (gl - .1 < x < gr + .1) and rng.random() > .17:
            hh = rng.uniform(1.05, 1.25)
            boxm(M, 'burnt.z', Vector((x, fy + .12, hh / 2 - .15)), (.1, .03, hh + .3),
                 Matrix.Rotation(rng.gauss(0, .045), 3, 'Y') @ Matrix.Rotation(rng.gauss(0, .03), 3, 'X'), bev=.003)
        x += .24
    # hoja de la cancela abierta hacia fuera, colgada del poste este
    gx = gr + .03
    for z in (.42, .92):
        bx(M, 'walnut.y', gx - .04, gx + .04, fy - 1.0, fy - .07, z - .04, z + .04, bev=.004)
    for yy in (-.1, -.55, -.97):
        bx(M, 'walnut.z', gx - .045, gx + .045, fy + yy - .04, fy + yy + .04, .1, 1.1, bev=.004)
    boxm(M, 'walnut.z', Vector((gx, fy - .52, .62)), (.06, 1.18, .05), Matrix.Rotation(.62, 3, 'X'), bev=.003)
    for z in (.42, .92):
        bx(M, 'iron', gx - .05, gx + .05, fy - .2, fy - .05, z - .035, z + .035, bev=.003)
    # arboles secos: uno cerca, otros al fondo
    gp = lambda x, y: ground_z(x, y) - .1
    tree(M, rng, Vector((-15.5, 11.0, gp(-15.5, 11.0))), Vector((.06, .02, 1)).normalized(), 2.6, .3, 5)
    for (tx, ty) in ((34, 26), (48, 40), (22, 44), (62, 22), (-10, 50), (-38, 30), (-30, -34), (40, -30)):
        tree(M, rng, Vector((tx, ty, gp(tx, ty))), Vector((.05, .02, 1)).normalized(), 2.2, .22, 3)
    bx(M, 'fogvol', -120, 120, -120, 120, 0, 1.4, bev=0)


def build_all(rng):
    M = Mesh()
    build_walls(M, rng)
    plinth(M, rng)
    ntiles = build_roof(M, rng)
    cnt = {k: len(M[k].verts) for k in list(M.keys())}
    ntiles += pyramid(M, rng, 4.3, -5.5, 11.1, 1.7, 15.6)
    for k in list(M.keys()):
        for v in list(M[k].verts)[cnt.get(k, 0):]:
            v.co.x += .6 * max(0.0, min(1.0, (v.co.z - 11.1) / 4.5)) ** 1.5
    chimney(M, -1.9, 1.75, 10.4, 15.2, .8, .7, tilt=(.07, -.05), yaw=.15)
    chimney(M, 1.3, -1.0, 11.4, 14.3, .7, .7, tilt=(-.05, .07), yaw=-.2)
    entrance(M, rng)
    ntiles += boiler(M, rng)
    pipes(M, rng)
    clock(M, rng)
    cistern(M, rng)
    hoist(M, rng)
    # subdividir las aristas largas en Y (cumbrera, canales, vigas) para que el combado sea suave
    for k in list(M.keys()):
        bm = M[k]
        es = []
        for e in bm.edges:
            a, b = e.verts[0].co, e.verts[1].co
            L = (a - b).length
            if L > 8.5 and abs(a.y - b.y) > .9 * L and min(a.z, b.z) >= 6.7:
                es.append(e)
        if es:
            try:
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=7, use_grid_fill=True)
            except Exception as ex:
                print('subdiv', k, ex)
    for bm in list(M.values()) + list(LEAF.values()):
        for v in bm.verts:
            v.co = DEFO(v.co)
    for (key, base, h, rmax, drift) in STEAMS:
        if key in ('steam.d', 'steam.e'):    # T-628.3b: sin volutas pequenas en el modelo (parecian plumas); el vapor va en el juego
            continue
        plume(M, key, DEFO(base), h, rmax, drift)
    environment(M, rng)
    return M, ntiles
