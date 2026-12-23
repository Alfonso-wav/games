

# ============================================================================= luz, camaras, comprobaciones, salida
CAMS = {
    'hero': ((-24.0, -19.0, 1.6), (-0.5, 0.0, 8.8), 28),
    'v1_fachada': ((-0.5, -25.0, 1.7), (0.0, -4.0, 7.5), 28),
    'v2_trasera': ((-8.0, 26.0, 2.0), (-4.5, 3.0, 4.6), 28),
    'v3_entrada': ((-4.5, -9.0, 1.6), (-1.2, -4.6, 1.8), 30),
    'v4_aerea': ((-21.0, 15.0, 15.0), (-2.5, 0.5, 6.0), 26),
}


def add_lights():
    d = Vector((-.85, -.30, .43)).normalized()
    sun = mk_light('SUN', 'moon', tuple(d * 60), SUN_W, '8FAAD6', angle=1.0, hide=False)
    sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sun.visible_glossy = False      # el disco de la luna se reflejaba en los cristales como una mancha redonda
    sun.visible_camera = False
    d2 = Vector((.55, .75, .35)).normalized()
    s2 = mk_light('SUN', 'moon_fill', tuple(d2 * 60), FILL_W, '7B93C0', angle=8.0, hide=False)
    s2.rotation_euler = (-d2).to_track_quat('-Z', 'Y').to_euler()
    wl = [
        ('w_estudio', (-2.4, 4.95, 2.3), 320, 'FF9A45'),
        ('w_dorm', (-5.75, 2.5, 5.6), 320, 'FF9A45'),
        ('w_torre', (4.3, -7.5, 9.1), 150, 'FF9A45'),
        ('w_sur1', (-1.1, -4.9, 5.6), 90, 'FF9A45'),
        ('w_torreW', (2.3, -5.55, 5.6), 70, 'FF9A45'),
        ('w_oeste1', (-5.7, -2.3, 5.6), 70, 'FF9A45'),
    ]
    for n, loc, e, c in wl:
        o_ = mk_light('POINT', n, tuple(DEFO(Vector(loc))), e, c, size=.25)
        o_.visible_glossy = False
        o_.visible_camera = False       # sin discos redondos de las luces tras el cristal
        o_.visible_transmission = False
        o_.visible_volume_scatter = False
    for (n, kind, loc, e, c, s) in LIGHTS:
        l_ = mk_light(kind, n, tuple(DEFO(Vector(loc))), e, c, size=s)
        l_.visible_camera = False
        l_.visible_glossy = False
        l_.visible_transmission = False


def checks(M, ntiles):
    tot = 0
    rows = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
        key = ob.name.split('.')[0]
        if key not in ('fogvol', 'steam'):
            tot += nt
        zs = [v.co.z for v in me.vertices]
        rows.append((key, nt, min(zs) if zs else 0, max(zs) if zs else 0))
    print('TRIS_TOTAL', tot, 'TILES', ntiles)
    for r in sorted(rows, key=lambda r: -r[1])[:40]:
        print('OBJ %-10s tris=%7d zmin=%.3f zmax=%.3f' % r)
    print('WINDOWS (cara, u0,u1,z0,z1):')
    for w in WINDOWS:
        print('  ', w)
    # ventanas y puerta tras deformar: esquinas y medidas
    def prt(tag, pts):
        q = [DEFO(Vector(p)) for p in pts]
        print(tag, ['(%.3f,%.3f,%.3f)' % tuple(v) for v in q])
        return q
    q = prt('ESTUDIO N y=4.4', [(-3.15, 4.4, 1.6), (-1.65, 4.4, 1.6), (-3.15, 4.4, 3.0), (-1.65, 4.4, 3.0)])
    print('  estudio ancho %.3f alto %.3f' % ((q[1] - q[0]).length, (q[2] - q[0]).length))
    q = prt('DORM W x=-5.2', [(-5.2, 1.9, 4.9), (-5.2, 3.1, 4.9), (-5.2, 1.9, 6.3), (-5.2, 3.1, 6.3)])
    print('  dorm ancho %.3f alto %.3f' % ((q[1] - q[0]).length, (q[2] - q[0]).length))
    q = prt('PUERTA S y=-4.4', [(-1.85, -4.4, .6), (-.60, -4.4, .6), (-1.85, -4.4, 2.7), (-.60, -4.4, 2.7)])
    print('  puerta ancho %.3f alto %.3f' % ((q[1] - q[0]).length, (q[2] - q[0]).length))


def render(name, cam, w, h, samples, exp):
    sc = bpy.context.scene
    set_render(exp, w, h, samples)
    sc.camera = bpy.data.objects[cam]
    sc.render.filepath = os.path.join(PREV, name + '.png')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDER', name, '%.1fs' % (time.time() - t))


SEP_MM = .006        # T-628.3e: separacion minima (6 mm) de las caras exteriores coincidentes con las del interior


def separate_from_interior(int_glb):
    """T-628.3e: caras exteriores coplanares (<2 mm) con caras del interior, sin tocar el interior.
    - misma normal (z-fighting visible): la exterior se mueve 6 mm hacia FUERA del edificio si es revestimiento
      exterior (clap*, clavos), o 6 mm hacia ATRAS (-n, detras de la cara del interior) si mira a una sala o hueco.
    - normales opuestas (dos solidos a tope): quedan enterradas, no se tocan salvo que den a aire."""
    from mathutils.bvhtree import BVHTree
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=int_glb)
    imp = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    bpy.context.view_layer.update()
    vI, pI, nI = [], [], []
    for ob in imp:
        if ob.type != 'MESH' or any(t in ob.name for t in ('_high', '_lod1', '_lod2')) or ob.hide_get() or ob.hide_viewport:
            continue
        M = ob.matrix_world.copy(); R = M.to_3x3(); b = len(vI)
        vI += [M @ v.co for v in ob.data.vertices]
        for p in ob.data.polygons:
            pI.append([b + i for i in p.vertices]); nI.append((R @ p.normal).normalized())
    for ob in imp:
        me = ob.data if ob.type == 'MESH' else None
        bpy.data.objects.remove(ob, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    bI = BVHTree.FromPolygons(vI, pI)
    tot = {'same': 0, 'op_aire': 0, 'tocadas': 0}
    for paso in range(5):
        stat = {'same': 0, 'op': 0, 'op_aire': 0, 'tocadas': 0}
        for ob in list(bpy.data.objects):
            if ob.type != 'MESH' or ob.name not in bpy.context.view_layer.objects or ob.name.split('.')[0] in ('sky', 'fogvol', 'steam'):
                continue
            M = ob.matrix_world; R = M.to_3x3(); Mi = R.inverted()
            me = ob.data
            if len(me.polygons) == 0:
                continue
            disp = {}
            key = ob.name.split('.')[0]
            for p in me.polygons:
                n = (R @ p.normal).normalized()
                vs = [M @ me.vertices[i].co for i in p.vertices]
                c = sum(vs, Vector()) / len(vs)
                kinds = []
                for q in [c] + [c + (a - c) * .6 for a in vs]:
                    loc, nn, idx, d = bI.find_nearest(q, .0045)
                    if loc is not None and abs(n.dot(nI[idx])) > .995 and abs((q - loc).dot(nI[idx])) <= .0045:
                        kinds.append('same' if n.dot(nI[idx]) > 0 else 'op')
                if len(kinds) < 2:
                    continue
                kind = max(set(kinds), key=kinds.count)
                if kind == 'op' and key.startswith('walnut') and n.z < -.5:
                    kind = 'same'   # viga a ras del techo: el interior tiene caras de los dos sentidos; se deja saliente
                if kind == 'op':
                    # enterrada: el punto 1 mm por delante de la cara esta dentro del solido del interior
                    h = bI.ray_cast(c + n * .001, n, 60)
                    if h[0] is not None and nI[h[2]].dot(n) > 0:
                        stat['op'] += 1
                        continue
                    stat['op_aire'] += 1
                    d_w = -n * SEP_MM
                else:
                    stat['same'] += 1
                    # clap* exterior: hacia fuera; viga/marco de nogal que mira abajo (techo de torre): SALIENTE 6 mm (una viga sobresale del techo);
                    # el resto hacia atras
                    sale = (key.startswith('clap') and abs(n.z) < .5 and n.y < -.5) or (key.startswith('walnut') and n.z < -.5)
                    d_w = (n if sale else -n) * SEP_MM
                # clave por direccion dominante: en una esquina (pared + techo) se SUMAN las dos, no se promedian
                ax = max(range(3), key=lambda k_: abs(d_w[k_])); gk = (ax, d_w[ax] > 0)
                for i in p.vertices:
                    disp.setdefault(i, {}).setdefault(gk, []).append(Mi @ d_w)
            if disp:
                for i, grp in disp.items():
                    tot_v = Vector()
                    for lst in grp.values():
                        tot_v += sum(lst, Vector()) / len(lst)
                    me.vertices[i].co += tot_v
                me.update()
                stat['tocadas'] += len(disp)
        print('SEPARAR paso', paso, stat)
        for k_ in tot:
            tot[k_] += stat[k_]
        if stat['same'] == 0 and stat['op_aire'] == 0:
            break
    stat['pasos'] = paso + 1
    print('SEPARAR', stat)
    return stat


def main():
    global FAST
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    FAST = 'fast' in argv
    reset()
    rng = random.Random(625)
    M, ntiles = build_all(rng)
    lo, hi = G['build'](M)
    print('BBOX', lo, hi)
    before = set(bpy.data.objects.keys())
    G['build'](LEAF)
    leaf_obs = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    hp = DEFO(Vector(DOOR_HINGE))
    em = bpy.data.objects.new('Door_Main', None)
    em.empty_display_type = 'ARROWS'
    em.empty_display_size = .3
    bpy.context.scene.collection.objects.link(em)
    em.location = hp
    em['open_angle_deg'] = 95.0
    em['nota'] = 'bisagra oeste; abre hacia dentro girando +95 grados en Z'
    bpy.context.view_layer.update()
    inv = em.matrix_world.inverted()
    for ob in leaf_obs:
        ob.parent = em
        ob.matrix_parent_inverse = inv
    # T-628.3b: puntos de emision de vapor (empties Source_<id>); el vapor lo hace el tech-artist en el juego
    src = {'steam.a': 'chimenea', 'steam.b': 'caldera', 'steam.c': 'purga', 'steam.d': 'silbato', 'steam.e': 'reloj'}
    pts = [('Source_' + src[k], DEFO(Vector(b)), k) for (k, b, h, r, dr) in STEAMS]
    for (nm_, kind_, loc_, e_, c_, s_) in LIGHTS:
        if nm_ == 'gaslamp':
            pts.append(('Source_farol', DEFO(Vector(loc_)), 'gaslamp'))
    for nm_, p_, k_ in pts:
        e = bpy.data.objects.new(nm_, None)
        e.empty_display_type = 'SPHERE'
        e.empty_display_size = .15
        bpy.context.scene.collection.objects.link(e)
        e.location = p_
        e['origen'] = k_
        print('SOURCE', nm_, tuple(round(c, 3) for c in p_))
    print('DOOR_LEAF hinge', tuple(round(c, 3) for c in hp), 'objs', len(leaf_obs))
    lv = [v for ob in leaf_obs for v in (ob.matrix_world @ Vector(c) for c in ob.bound_box)]
    print('DOOR_LEAF bbox x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (min(v.x for v in lv), max(v.x for v in lv), min(v.y for v in lv), max(v.y for v in lv), min(v.z for v in lv), max(v.z for v in lv)))
    R = Matrix.Rotation(radians(95), 4, 'Z')
    lv2 = [hp + (R @ (v - hp)) for v in lv]
    print('DOOR_LEAF abierta 95 bbox x %.3f..%.3f y %.3f..%.3f' % (min(v.x for v in lv2), max(v.x for v in lv2), min(v.y for v in lv2), max(v.y for v in lv2)))
    world(WORLD_S, FOG, hor='5C6F90', mid='222F4A', top='090E1A')
    add_lights()
    for n, (loc, tgt, lens) in CAMS.items():
        mk_cam(n, loc, tgt, lens)
    set_render(EXPO, 640, 360, 16)
    checks(M, ntiles)
    if 'int=' in ' '.join(argv):
        separate_from_interior([a[4:] for a in argv if a.startswith('int=')][0])
    os.makedirs(OUTB, exist_ok=True)
    os.makedirs(PREV, exist_ok=True)
    if 'nosave' not in argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTB, 'house_exterior.blend'))
        print('SAVED blend')
    if 'norender' not in argv:
        what = [a for a in argv if a in CAMS] or ['hero']
        if 'all' in argv:
            what = list(CAMS)
        for n in what:
            if FAST:
                render(n + '_fast', n, 768, 432, 24, EXPO)
            else:
                big = n == 'hero'
                render(n + '_v2', n, 1920 if big else 960, 1080 if big else 540, 192 if big else 128, EXPO)
    if 'glb' in argv:
        export_glb(os.path.join(OUTB, 'house_exterior.glb'))
        print('GLB ok')


SUN_W, WORLD_S, FOG, EXPO, FILL_W = 3.2, 1.0, 0.0, .5, 1.1
main()
