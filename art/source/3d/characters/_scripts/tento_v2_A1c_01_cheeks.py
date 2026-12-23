# Tento v2 - T-021.A1c - paso 1: mejillas DENTRO de la malla del cuerpo (cambio 1 de Carla, L-022).
# Sobre el `tento_body` de A1b (nivel 1 de subdivision ya aplicado): se refina un parche de 2x2 caras
# bajo cada ojo (1 corte, rejilla) y se empuja la superficie hacia fuera con una joroba suave
# (perfil (1-q^2)^2, q elipse). Mismo material `pal_mole_fur`, sin objeto aparte, sin borde.
# Los ojos NO se mueven: se usan los centros y normales de A1b (EYE_FRAMES). Eje: +Z arriba, mira a -Y.
import bpy, bmesh, math
from mathutils import Vector

# centro del ojo y normal de la cabeza en ese punto (medidos en A1b con eye_frames)
EYE_FRAMES = {1: (Vector((0.1406, -0.1273, 1.1323)), Vector((0.482, -0.834, 0.268)).normalized()),
              -1: (Vector((-0.1412, -0.1278, 1.1323)), Vector((-0.482, -0.834, 0.268)).normalized())}
CHEEK = dict(drop=0.042,        # centro de la joroba bajo el centro del ojo, sobre la piel
             height=0.022,      # empuje maximo hacia fuera (m)
             rad_u=0.072, rad_v=0.056)   # semiejes de la joroba (horizontal, vertical)


def flatten_soles(body_name='tento_body', zmax=0.05, c=0.011):
    """Cambio 5 (pies). La planta de A1b mide 0,20 m de punta a talon (franja rosa) pero es una cupula
    y a 2 cm del suelo la silueta solo mide 0,16 m. Se baja la cupula (z' = z - c*sin^2(pi z/zmax),
    monotona) para que a 2 cm mida ~0,19-0,20. No toca cadera ni tobillo (z > 0,05) ni el largo."""
    ob = bpy.data.objects[body_name]
    n = 0
    for v in ob.data.vertices:
        if v.co.z < zmax and abs(v.co.x) > 0.06:
            v.co.z = v.co.z - c * math.sin(math.pi * v.co.z / zmax) ** 2
            n += 1
    ob.data.update()
    return n


def _frame(n):
    """u horizontal, v hacia arriba, ambos tangentes a la normal n."""
    u = Vector((0, 0, 1)).cross(n).normalized()
    v = n.cross(u).normalized()
    return u, v


def add_cheeks(body_name='tento_body', cfg=None, refine=True):
    cfg = dict(CHEEK, **(cfg or {}))
    ob = bpy.data.objects[body_name]
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    info = []
    spec = {}
    for s, (ec, ne) in EYE_FRAMES.items():
        u, v = _frame(ne)
        spec[s] = dict(c=ec + ne * 0.010 - v * cfg['drop'], n=ne, u=u, v=v)
    # 1) parche 2x2 alrededor del vertice mas cercano al centro de la joroba
    if refine:
        edges = set()
        for s, sp in spec.items():
            v0 = min(bm.verts, key=lambda w: (w.co - sp['c']).length)
            for f in v0.link_faces:
                for e in f.edges:
                    edges.add(e)
        bmesh.ops.subdivide_edges(bm, edges=list(edges), cuts=1, use_grid_fill=True,
                                  smooth=0.0, quad_corner_type='STRAIGHT_CUT')
        # los pentagonos del borde del parche (cuad con 1 corte) pasan a triangulos: mismos triangulos, sin n-gonos
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY',
                              ngon_method='BEAUTY')
    bm.verts.ensure_lookup_table()
    # 2) joroba
    for s, sp in spec.items():
        moved = 0
        for w in bm.verts:
            d = w.co - sp['c']
            q2 = (d.dot(sp['u']) / cfg['rad_u']) ** 2 + (d.dot(sp['v']) / cfg['rad_v']) ** 2
            if q2 < 1.0:
                w.co += sp['n'] * (cfg['height'] * (1 - q2) ** 2)
                moved += 1
        info.append((s, tuple(round(x, 4) for x in sp['c']), moved))
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.update()
    return info
