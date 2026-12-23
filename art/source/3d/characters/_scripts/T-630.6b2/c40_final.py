# T-630.6b b40: medidas, renders y silueta. Uso: blender -b --python b40_final.py -- <modo: stow|uso|dark>
import sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rlib import *
mode = sys.argv[sys.argv.index('--') + 1]
PRE = "./art/source/3d/_previews/"
CHR = "./art/source/3d/characters/"
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, '_work_A_pose.blend' if mode == 'uso' else '_work_A.blend'))
ob = lambda n: bpy.data.objects[n]
sc = bpy.context.scene
def ev_pts(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); mw = oe.matrix_world
    p = [mw @ v.co * 1000 for v in me.vertices]; oe.to_mesh_clear(); return p
def bb(objs):
    P = [q for o in objs for q in ev_pts(o)]
    mn = Vector((min(p.x for p in P), min(p.y for p in P), min(p.z for p in P))); mx = Vector((max(p.x for p in P), max(p.y for p in P), max(p.z for p in P))); return mn, mx
def welzl(P):
    random.seed(3); P = P[:]; random.shuffle(P)
    def c2(a, b): c = (a + b) / 2; return c, (a - b).length / 2
    def c3(a, b, c):
        ax, ay, bx, by, cx, cy = a.x, a.y, b.x, b.y, c.x, c.y
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-9: return None
        ux = ((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d; uy = ((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
        ce = Vector((ux, uy)); return ce, (ce - a).length
    ins = lambda cr, p: (p - cr[0]).length <= cr[1] + 1e-7
    cr = (P[0], 0.0)
    for i, p in enumerate(P):
        if not ins(cr, p):
            cr = (p, 0.0)
            for j in range(i):
                if not ins(cr, P[j]):
                    cr = c2(p, P[j])
                    for k in range(j):
                        if not ins(cr, P[k]):
                            t = c3(p, P[j], P[k]); cr = t if t else cr
    return cr
if mode == 'stow':
    A = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('v4A_')]
    helm = [o for o in A if 'casco' in o.name]
    mn, mx = bb(helm); body = ob('TinyHuman_body')
    print("[M1] cabeza+casco z max (mm)", round(mx.z, 2), "cuerpo sin casco z", round(bb([body])[1].z, 2))
    O = Vector((0.5, -0.8, 91.5)); S, C = math.sin(math.radians(20)), math.cos(math.radians(20)); d = Vector((0, S, C)); u = d.cross(Vector((1, 0, 0))).normalized(); v = d.cross(u).normalized()
    P = [q for o in helm if o.name.split('_')[-1] in ('rosca', 'vidrio', 'cupula', 'contacto') for q in ev_pts(o)]
    ext = lambda ax: round(max((q - O).dot(ax) for q in P) - min((q - O).dot(ax) for q in P), 2)
    print("[M2] casco E14 alto/ancho/fondo", ext(d), ext(v), ext(u))
    r = ob('v4A_lampara_reflector'); a, b = bb([r]); print("[M2] reflector bbox", [round(x, 2) for x in (b - a)])
    g = ob('v4A_gasogeno_dedal'); a, b = bb([g]); print("[M2] dedal alto", round(b.z - a.z, 2), "ancho", round(b.x - a.x, 2), round(b.y - a.y, 2))
    a, b = bb([ob('v4A_cartuchos_vidrio')]); print("[M2] cartuchos bbox", [round(x, 2) for x in (b - a)])
    bar = ob('v4A_barrena_guardada'); inv = bar.matrix_world.inverted(); Q = [inv @ (q * 0.001) for q in ev_pts(bar)]
    print("[M2] barrena (local mm) y", round(min(q.y for q in Q) * 1000, 1), round(max(q.y for q in Q) * 1000, 1), "x", round(min(q.x for q in Q) * 1000, 1), round(max(q.x for q in Q) * 1000, 1), "sobresale del hombro: z punta", round(bb([bar])[1].z, 1))
    # criterio 3: visibilidad desde delante
    dg = bpy.context.evaluated_depsgraph_get(); cam = Vector((0.0005, -0.08, 0.093))
    def vis(p):
        dd = (p - cam); dist = dd.length; ok, loc, n, i, o, m = sc.ray_cast(dg, cam, dd.normalized(), distance=dist + 0.01)
        return (not ok) or (loc - cam).length >= dist - 0.00025
    for nm in ('brow_strands', 'eye_L', 'eye_R'):
        P2 = [q * 0.001 for q in ev_pts(ob(nm))]; print("[M3]", nm, "visible", round(100 * sum(vis(q) for q in P2) / len(P2), 1), "%")
    hp = [q for q in ev_pts(body) if q.z > 85]; nose = min(hp, key=lambda q: q.y); print("[M3] nariz", [round(x, 1) for x in nose], "visible", vis(nose * 0.001 + Vector((0, -0.0003, 0))))
    # criterio 5: torso con equipo sin brazos
    arm = ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'thumb', 'pinky', 'ring')
    bd = ob('TinyHuman_body'); me = bd.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh() if False else None
    oe = bd.evaluated_get(dg); me = oe.to_mesh(); TP = []
    for vt in me.vertices:
        gs = [g for g in vt.groups if bd.vertex_groups[g.group].name in ob('TinyHuman_body.rig').data.bones]
        if gs:
            nm = bd.vertex_groups[max(gs, key=lambda x: x.weight).group].name
            if not nm.startswith(arm): TP.append(oe.matrix_world @ vt.co * 1000)
    oe.to_mesh_clear()
    TP = [p for p in TP if p.z > 38]
    G = [q for o in A for q in ev_pts(o)] + [q for n in ('v4_coraza', 'v4_rodete') for q in ev_pts(ob(n))]
    allp = TP + G; mn, mx = Vector((min(p.x for p in allp), min(p.y for p in allp))), Vector((max(p.x for p in allp), max(p.y for p in allp)))
    print("[M5] torso con equipo sin brazos (z>38) ancho x", round(mx.x - mn.x, 1), "fondo y", round(mx.y - mn.y, 1), "x", round(mn.x, 1), round(mx.x, 1), "y", round(mn.y, 1), round(mx.y, 1))
    pts2 = [Vector((p.x, p.y)) for p in allp]; cr = welzl(pts2); print("[M5] circulo minimo XY diametro", round(cr[1] * 2, 1), "centro", [round(c, 1) for c in cr[0]])
    # renders de estudio
    setup_render(48, 420, 525); stage_studio(0.5, True); cam = make_cam()
    for vn in ('front', 'side_R', 'back34'):
        dd, t, lens, dist = VIEWS[vn]; shoot(cam, f"/tmp/s_{vn}.png", Vector(t) + Vector(dd).normalized() * dist, t, lens)
    # retrato desde su izquierda con casco
    shoot(cam, "/tmp/s_portL.png", Vector((0.0005, -0.0008, 0.093)) + Vector((1, -0.45, 0.08)).normalized() * 0.075, (0.0005, -0.0008, 0.0935), 85)
    bpy.ops.wm.save_as_mainfile(filepath=CHR + "tiny_human_v4_blockout.blend")
if mode in ('stow', 'uso'):
    if mode == 'uso':
        setup_render(48, 420, 525); stage_studio(0.5, True); cam = make_cam()
        dd, t, lens, dist = VIEWS['front3']; shoot(cam, "/tmp/s_front3_uso.png", Vector(t) + Vector(dd).normalized() * dist, t, lens)
        # criterio 6: penetracion y hueco en dedos izquierdos
        rig = ob('TinyHuman_body.rig'); bd = ob('TinyHuman_body'); dg = bpy.context.evaluated_depsgraph_get(); oe = bd.evaluated_get(dg); me = oe.to_mesh()
        uso = ob('v4A_barrena_uso'); M4 = uso.matrix_world
        p0, p1 = M4 @ Vector((8, -1, 2.5)) * 0.001 * 1000, M4 @ Vector((8, -1, 11.5)) * 0.001 * 1000
        p0 = M4 @ Vector((8, -1, 2.5)) * 1; p1 = M4 @ Vector((8, -1, 11.5))   # matrix_world ya esta en m con la malla en m: local en mm*0.001
        p0 = M4 @ (Vector((8, -1, 2.5)) * 0.001) * 1000; p1 = M4 @ (Vector((8, -1, 11.5)) * 0.001) * 1000
        ax = (p1 - p0); L = ax.length; axn = ax / L
        for fing in ('thumb', 'index', 'middle'):
            ds = []
            for vt in me.vertices:
                gs = [g for g in vt.groups if bd.vertex_groups[g.group].name in rig.data.bones]
                if gs and bd.vertex_groups[max(gs, key=lambda x: x.weight).group].name.startswith(fing) and bd.vertex_groups[max(gs, key=lambda x: x.weight).group].name.endswith('_l'):
                    q = oe.matrix_world @ vt.co * 1000; tt = max(0, min(L, (q - p0).dot(axn))); ds.append((q - (p0 + axn * tt)).length - 1.25)
            print("[M6]", fing, "hueco min a la superficie del mango", round(min(ds), 3), "mm (negativo = atraviesa)")
        oe.to_mesh_clear()
        bpy.ops.wm.save_as_mainfile(filepath=CHR + "tiny_human_v4_blockout_A_uso.blend")
    # siluetas negras
    for o in bpy.data.objects:
        if o.type == 'LIGHT' or o.name == 'stage_floor': o.hide_render = True
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'SINGLE'; sc.display.shading.single_color = (0, 0, 0)
    sc.world.color = (1, 1, 1); sc.render.resolution_x, sc.render.resolution_y = 160, 200; sc.render.film_transparent = False
    sc.display.render_aa = '8'
    vn = 'back34' if mode == 'stow' else 'front3'; dd, t, lens, dist = VIEWS[vn]
    shoot(cam, f"/tmp/s_sil_{vn}.png", Vector(t) + Vector(dd).normalized() * dist, t, lens)
if mode == 'dark':
    setup_render(96, 800, 560)
    w = bpy.data.worlds.new('dk'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    sk = ob('lamp_socket'); sp = sk.matrix_world.translation.copy(); fw = sk.matrix_world.to_quaternion() @ Vector((0, 0, -1)); print("[D] socket", [round(c * 1000, 1) for c in sp], "adelante", [round(c, 2) for c in fw])
    wy = sp.y - 0.3
    bpy.ops.mesh.primitive_plane_add(size=0.5, location=(0, wy, 0.09), rotation=(-math.pi / 2, 0, 0)); wall = bpy.context.object; wall.name = 'earth_wall'
    mt = bpy.data.materials.new('v4_tierra'); mt.use_nodes = True; nt = mt.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; nz.inputs['Detail'].default_value = 10; nz.inputs['Roughness'].default_value = 0.7
    cr_ = nt.nodes.new('ShaderNodeValToRGB'); cr_.color_ramp.elements[0].color = hexc('#3B3029'); cr_.color_ramp.elements[1].color = hexc('#7A6A58')
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.0015
    nt.links.new(nz.outputs['Fac'], cr_.inputs['Fac']); nt.links.new(cr_.outputs['Color'], bs.inputs['Base Color']); nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bs.inputs['Normal']); bs.inputs['Roughness'].default_value = 0.9
    wall.data.materials.append(mt)
    def mklight(kind, power):
        ld = bpy.data.lights.new('h_' + kind, kind); ld.energy = power; ld.color = hexc('#FFC68A')[:3]
        lo = bpy.data.objects.new('h_' + kind, ld); sc.collection.objects.link(lo); return lo, ld
    spo, spd = mklight('SPOT', 0.05); spd.spot_size = math.radians(60); spd.spot_blend = 0.6; spd.shadow_soft_size = 0.002
    spo.location = sp; spo.rotation_euler = fw.to_track_quat('-Z', 'Y').to_euler()
    pto, ptd = mklight('POINT', 0.005); ptd.shadow_soft_size = 0.15; pto.location = sp + Vector((0, 0.002, 0))
    cam = make_cam(); camloc = Vector((0.085, -0.02, 0.098)); tgt = Vector((-0.02, -0.07, 0.097))
    shoot(cam, "/tmp/s_dark0.png", camloc, tgt, 14)
    im = bpy.data.images.load("//tmp/s_dark0.png" if False else "C:/tmp/s_dark0.png"); px = list(im.pixels)[0::4]; px.sort(); p95 = px[int(len(px) * 0.97)]
    k = 0.55 / max(p95, 1e-4); k = max(0.3, min(k, 40)); print("[D] p97", round(p95, 4), "escala", round(k, 2)); spd.energy *= k; ptd.energy *= k
    shoot(cam, "/tmp/s_dark.png", camloc, tgt, 14)
