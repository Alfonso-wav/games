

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
    rope(M, Vector((hx, -6.1, zb - .33)), Vector((hx, -6.1, 8.95)))
    bx(M, 'oak.z', hx - .32, hx + .32, -6.42, -5.78, 8.25, 8.85, bev=.01)
    for z in (8.4, 8.7):
        bx(M, 'iron', hx - .33, hx + .33, -6.43, -5.77, z - .02, z + .02, bev=.004)
    cyl(M, 'iron', Vector((hx, -6.1, 8.85)), Vector((hx, -6.1, 8.98)), .018, seg=8)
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
    dx = -.32 * max(0.0, (z - .6) / 13.0) ** 1.5                                  # cuerpo inclinado hacia el oeste
    mk = max(0.0, min(1.0, (-4.0 - y) / 3.0)) * sm((x - 1.9) / .4)               # el torreon se inclina al este
    dx += .8 * mk * min(max(z - .6, 0.0) / 10.4, 1.0) ** 1.5
    w = 1 - sm((abs(x) - 5.6) / .7)
    c = max(0.0, min(1.0, (z - 7.2) / 6.55))
    dz = -.4 * max(0.0, 1 - (y / 5.2) ** 2) * c * w                              # cumbrera combada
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
    gl, gr = -1.76, -.64
    for x in [-9 + i * 1.8 for i in range(11) if i != 4] + [gl, gr]:
        if x > 9.1:
            continue
        h = 1.55 if x in (gl, gr) else 1.3
        bx(M, 'walnut.z', x - .07, x + .07, fy - .07, fy + .07, -.35, h, bev=.006,
           R=Matrix.Rotation(rng.gauss(0, .03), 3, 'Y'))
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
        plume(M, key, DEFO(base), h, rmax, drift)
    environment(M, rng)
    return M, ntiles
