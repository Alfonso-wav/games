# Tento v2 - T-021.A7 - paso 1: materiales por token, n-gons, nombres y holgura del chaleco.
# Se lanza sobre mole_v2.blend (copia limpia del bloque + puno de T-026, sin rig). Idempotente.
import bpy, bmesh
from mathutils.bvhtree import BVHTree

# --- 1. Materiales: (roughness, metallic, specular) segun guia v1.8 §6.3.7 -------------------------
PBR = {
    'pal_mole_fur': (0.90, 0.0, 0.2), 'pal_mole_fur_light': (0.90, 0.0, 0.2),
    'pal_mole_skin': (0.55, 0.0, 0.4),
    'pal_cream': (0.45, 0.0, 0.5),          # garras y franjas: esmalte satinado (no figura en la tabla)
    'pal_cream_gloss': (0.15, 0.0, 0.6),    # ojos (separado de pal_cream por §6.3.7)
    'pal_mole_eye': (0.15, 0.0, 0.6),
    'pal_helmet': (0.35, 0.0, 0.5),
    'pal_curb': (0.40, 0.0, 0.5),
    'pal_vest': (0.85, 0.0, 0.3), 'pal_flag_cloth': (0.85, 0.0, 0.3), 'pal_stick_grip': (0.85, 0.0, 0.3),
    'pal_stick_wood': (0.80, 0.0, 0.35),
    'pal_stick_metal': (0.35, 1.0, 0.5),
}


def _principled(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def setup_materials():
    cream = bpy.data.materials['pal_cream']
    gloss = bpy.data.materials.get('pal_cream_gloss')
    if gloss is None:
        gloss = cream.copy(); gloss.name = 'pal_cream_gloss'
    for n, (r, mt, sp) in PBR.items():
        m = bpy.data.materials[n]
        b = _principled(m)
        b.inputs['Roughness'].default_value = r
        b.inputs['Metallic'].default_value = mt
        sk = b.inputs.get('Specular IOR Level')
        if sk is not None:
            sk.default_value = sp
        bc = b.inputs['Base Color'].default_value
        m.diffuse_color = tuple(bc)
        m.roughness = r; m.metallic = mt
    # ojos: blanco y brillo en pal_cream_gloss, pupila en pal_mole_eye (2 huecos, no 3)
    for n in ('tento_eye.L', 'tento_eye.R'):
        me = bpy.data.objects[n].data
        names = [m.name for m in me.materials]
        if 'pal_cream_gloss' in names:
            continue
        idx_cream = [i for i, x in enumerate(names) if x == 'pal_cream']
        idx_eye = names.index('pal_mole_eye')
        for p in me.polygons:
            p.material_index = 1 if p.material_index == idx_eye else 0
        me.materials.clear()
        me.materials.append(gloss)
        me.materials.append(bpy.data.materials['pal_mole_eye'])


# --- 2. Nombres de malla y n-gons --------------------------------------------------------------------
def tidy_meshes():
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        if o.data.name != o.name:
            o.data.name = o.name
        bm = bmesh.new(); bm.from_mesh(o.data)
        ng = [f for f in bm.faces if len(f.verts) > 4]
        if ng:
            bmesh.ops.triangulate(bm, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY')
            bm.to_mesh(o.data); o.data.update()
        bm.free()


# --- 3. Chaleco: holgura >= 0.03 m en los 2 loops inferiores (condicion de A4r, G2) ----------------
GAP_HEM, GAP_2, GAP_3 = 0.033, 0.031, 0.018


def vest_clearance():
    body = bpy.data.objects['tento_body']; vest = bpy.data.objects['tento_vest']
    bb = bmesh.new(); bb.from_mesh(body.data); bvh = BVHTree.FromBMesh(bb)
    bm = bmesh.new(); bm.from_mesh(vest.data); bm.verts.ensure_lookup_table()
    hem = {v.index for e in bm.edges if e.is_boundary and min(w.co.z for w in e.verts) < 0.6 for v in e.verts}
    ring2 = {w.index for i in hem for w in (bm.verts[i].link_edges[k].other_vert(bm.verts[i]) for k in range(len(bm.verts[i].link_edges)))} - hem
    ring3 = {w.index for i in ring2 for w in (bm.verts[i].link_edges[k].other_vert(bm.verts[i]) for k in range(len(bm.verts[i].link_edges)))} - hem - ring2
    for group, gap in ((hem, GAP_HEM), (ring2, GAP_2), (ring3, GAP_3)):
        for i in group:
            v = bm.verts[i]
            if v.co.z > 0.62:   # sisas y cuello: no se tocan
                continue
            loc, n, fi, dist = bvh.find_nearest(v.co)
            d = v.co - loc
            outward = d.dot(n) > 0
            cur = dist if outward else -dist
            if cur >= gap:
                continue
            dirn = d.normalized() if (outward and dist > 1e-6) else n
            v.co = loc + dirn * gap
    bm.to_mesh(vest.data); vest.data.update(); bm.free(); bb.free()
    return len(hem), len(ring2), len(ring3)


def vest_gaps():
    """Devuelve (min hem, min ring2, min ring3, min global) de la holgura chaleco-cuerpo."""
    body = bpy.data.objects['tento_body']; vest = bpy.data.objects['tento_vest']
    bb = bmesh.new(); bb.from_mesh(body.data); bvh = BVHTree.FromBMesh(bb)
    bm = bmesh.new(); bm.from_mesh(vest.data); bm.verts.ensure_lookup_table()
    hem = {v.index for e in bm.edges if e.is_boundary and min(w.co.z for w in e.verts) < 0.6 for v in e.verts}
    ring2 = {e.other_vert(bm.verts[i]).index for i in hem for e in bm.verts[i].link_edges if e.other_vert(bm.verts[i]).co.z < 0.62} - hem
    def g(i):
        v = bm.verts[i]; loc, n, fi, dist = bvh.find_nearest(v.co)
        return dist if (v.co - loc).dot(n) > 0 else -dist
    out = (min(g(i) for i in hem), min(g(i) for i in ring2), min(g(v.index) for v in bm.verts))
    bm.free(); bb.free()
    return out


if __name__ == '__main__' or True:
    setup_materials()
    tidy_meshes()
    print('vest rings', vest_clearance())
    print('gaps', vest_gaps())
