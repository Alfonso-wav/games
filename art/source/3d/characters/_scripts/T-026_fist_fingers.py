import bpy, bmesh, math
from mathutils import Vector

def build_fist(SIDES=4, STEPS=4, TSTEPS=3, PX=-0.62, R_ARC=0.041, RT0=0.0165, RT1=0.0135,
               T_START=35, T_END=270, TH_START=320, TH_END=170, ZSP=0.034, ZTH=(0.806, 0.786),
               CLAW_LEN=0.032, move_stick=True):
    arm = bpy.data.objects['Armature']
    # ---- remove previous build
    for n in ('tento_fingers.R',):
        o = bpy.data.objects.get(n)
        if o:
            m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    # ---- stick offset (once)
    if move_stick and not arm.get('t026_stick_dx'):
        D = PX - (-0.585)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='EDIT')
        eb = arm.data.edit_bones['stick']
        eb.head.x += D; eb.tail.x += D
        bpy.ops.object.mode_set(mode='OBJECT')
        st = bpy.data.objects['tento_stick']
        for v in st.data.vertices: v.co.x += D
        st.data.update()
        arm['t026_stick_dx'] = D
    P = Vector((PX, 0, 0))

    def arc_pt(t, z, R=R_ARC):
        return Vector((PX + R * math.cos(t), R * math.sin(t), z))

    bm = bmesh.new()
    dlay = bm.verts.layers.deform.verify()
    # T-026d: la malla nueva tiene su propio grupo 'RightHand' en indice 0; NO usar el indice de tento_body (13)
    vg_idx = 0
    tips = []

    def tube(z0, z1, ta, tb, steps, r0, r1, cap_end=True):
        rings = []
        for k in range(steps + 1):
            f = k / steps
            t = math.radians(ta + (tb - ta) * f)
            z = z0 + (z1 - z0) * f
            c = arc_pt(t, z)
            rr = r0 + (r1 - r0) * f
            rhat = Vector((math.cos(t), math.sin(t), 0))
            ring = []
            for s in range(SIDES):
                a = 2 * math.pi * s / SIDES
                p = c + rr * (math.cos(a) * rhat + math.sin(a) * Vector((0, 0, 1)))
                v = bm.verts.new(p); v[dlay][vg_idx] = 1.0
                ring.append((v, c))
            rings.append(ring)
        faces = []
        for k in range(steps):
            for s in range(SIDES):
                a, b = rings[k][s], rings[k][(s + 1) % SIDES]
                c2, d2 = rings[k + 1][(s + 1) % SIDES], rings[k + 1][s]
                faces.append(([a[0], b[0], c2[0], d2[0]], a[1]))
        if cap_end:
            faces.append(([v for v, _ in rings[-1]][::-1], rings[-1][0][1]))
        for vs, c in faces:
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            f.normal_update()
            cen = f.calc_center_median()
            if len(vs) == 4:
                if f.normal.dot(cen - c) < 0: f.normal_flip()
            f.smooth = True
        return rings[-1][0][1]

    claws = []
    for i in range(4):
        z = 0.72 + (i - 1.5) * ZSP
        tube(z, z, T_START, T_END, STEPS, RT0, RT1, cap_end=False)
        t = math.radians(T_END)
        E = arc_pt(t, z); T = Vector((-math.sin(t), math.cos(t), 0))
        claws.append((E, T, z))
    tube(ZTH[0], ZTH[1], TH_START, TH_END, TSTEPS, 0.0175, 0.0150)
    # root caps lie inside the palm; drop them to save tris
    bm.faces.ensure_lookup_table()
    # delete root cap faces (ngon with 4 verts at start): identify by center near t=T_START/TH_START
    kill = []
    for f in bm.faces:
        if len(f.verts) == 4:
            cen = f.calc_center_median()
            # a cap's normal is tangent-ish and its verts share the same ring; detect via edge count shared
            pass
    mesh = bpy.data.meshes.new('tento_fingers.R')
    bm.to_mesh(mesh); bm.free()
    ob = bpy.data.objects.new('tento_fingers.R', mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = arm
    vgp = ob.vertex_groups.new(name='RightHand')
    assert vgp.index == 0
    vgp.add(list(range(len(mesh.vertices))), 1.0, 'REPLACE')
    mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
    mesh.materials.append(bpy.data.materials['pal_mole_skin'])

    # ---- claws: rebuild mesh
    co = bpy.data.objects['tento_claws.R']
    bm2 = bmesh.new()
    dl2 = bm2.verts.layers.deform.verify()
    cvg = co.vertex_groups['RightHand'].index  # indice del propio objeto de garras (correcto)
    for E, T, z in claws:
        up = Vector((0, 0, 1)); side = T.cross(up).normalized()
        base = E
        rb = RT1
        vs = []
        for sx, sz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            v = bm2.verts.new(base + rb * (sx * side + sz * up)); v[dl2][cvg] = 1.0; vs.append(v)
        ap = bm2.verts.new(E + T * CLAW_LEN); ap[dl2][cvg] = 1.0
        for k in range(4):
            f = bm2.faces.new((vs[k], vs[(k + 1) % 4], ap))
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - E) < 0: f.normal_flip()
            f.smooth = False
    bm2.to_mesh(co.data); bm2.free(); co.data.update()
    tot = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name != 'A3ground')
    print('tris total', tot)
