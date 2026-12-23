# T-630.6c10 libreria comun: carga la barrena, la coloca guardada, distancias y arboles BVH.
import sys, math
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c1")
from rlib import *
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
CHD = './art/source/3d/characters'
DRILL = CHD + '/carburo_hand_drill.blend'
ob = lambda n: bpy.data.objects[n]
def ismesh(o): return o.type == 'MESH' and not (o.users_collection and o.users_collection[0].name.startswith('_cabeza')) and not o.hide_render
def evm(o, scale=1.0):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); me.calc_loop_triangles()
    P = [oe.matrix_world @ v.co / MM for v in me.vertices]; T = [tuple(t.vertices) for t in me.loop_triangles]; oe.to_mesh_clear(); return P, T
def tree_of(objs):
    V = []; Tr = []
    for o in objs:
        P, T = evm(o); b = len(V); V += P; Tr += [(x + b, y + b, z + b) for x, y, z in T]
    return BVHTree.FromPolygons(V, Tr), V
def load_drill():
    """Anade a la escena las piezas de la barrena (copia). Devuelve (raiz, piezas)."""
    sc = bpy.context.scene
    with bpy.data.libraries.load(DRILL, link=False) as (df, dt): dt.objects = list(df.objects); dt.actions = list(df.actions)
    new = [o for o in dt.objects if o is not None]
    for o in new: sc.collection.objects.link(o)
    return ob('carburo_hand_drill'), new
def base_rot(opt):
    # columnas = imagen de los ejes locales x, y, z. Espiral = -y local -> +Z mundo.
    if opt == 'A': c = ((1, 0, 0), (0, 0, -1), (0, 1, 0))      # asa hacia la columna (+x), manivela hacia atras (+y)
    elif opt == 'B': c = ((-1, 0, 0), (0, 0, -1), (0, -1, 0))  # asa hacia fuera (-x), manivela hacia el cuerpo
    elif opt == 'C': c = ((-1, 0, 0), (0, 0, -1), (0, -1, 0))
    M = Matrix(((c[0][0], c[1][0], c[2][0]), (c[0][1], c[1][1], c[2][1]), (c[0][2], c[1][2], c[2][2])))
    return M
def stored_matrix(opt, centre_mm, tilt_axis, tilt_deg, roll_deg=0.0):
    """Matriz mundo (metros) de la raiz. centre_mm = donde cae el punto local (0,-24,0)."""
    R = Matrix.Rotation(math.radians(tilt_deg), 3, tilt_axis) @ base_rot(opt) @ Matrix.Rotation(math.radians(roll_deg), 3, 'Y')
    c = Vector(centre_mm) * MM; loc = c - R @ Vector((0, -24 * MM, 0))
    M = R.to_4x4(); M.translation = loc; return M
