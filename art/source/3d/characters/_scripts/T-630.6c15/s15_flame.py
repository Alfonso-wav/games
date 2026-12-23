# T-630.6c15 llama del casco: se adelanta hacia la boca del reflector y se agranda para que se vea desde fuera.
# blender -b --python s15_flame.py -- <entrada.blend> <salida.blend> [avance_mm] [escala]
import sys
a = sys.argv[sys.argv.index('--') + 1:]
import bpy
from mathutils import Vector, Matrix
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.context.scene.frame_set(1)
ADV = float(a[2]) if len(a) > 2 else 2.2; SC = float(a[3]) if len(a) > 3 else 1.35
ll = bpy.data.objects['c7_lampara_llama']; rf = bpy.data.objects['c7_lampara_reflector']
def ev(o):
    oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = oe.to_mesh(); P = [oe.matrix_world @ v.co for v in me.vertices]; oe.to_mesh_clear(); return P
Pr = ev(rf); cen = sum(Pr, Vector()) / len(Pr); ymin = min(p.y for p in Pr); front = [p for p in Pr if p.y < ymin + 0.0004]; fc = sum(front, Vector()) / len(front)
axis = (fc - cen); axis.y = min(axis.y, -1e-4); axis.normalize()
Pl = ev(ll); cl = sum(Pl, Vector()) / len(Pl)
print('[F] eje', [round(v, 3) for v in axis], 'llama antes', [round(v * 1000, 2) for v in cl], 'y min', round(min(p.y for p in Pl) * 1000, 2))
print('[F] padre llama', ll.parent.name if ll.parent else None, ll.parent_type, ll.parent_bone if ll.parent else '', 'modificadores', [m.type for m in ll.modifiers], 'grupos', [g.name for g in ll.vertex_groups])
import numpy as np
V = np.array([list(v.co) + [1.0] for v in ll.data.vertices]); W = np.array([list(p) for p in Pl])
A, *_ = np.linalg.lstsq(V, W, rcond=None); Mt = Matrix([[A[j][i] for j in range(3)] + [A[3][i]] for i in range(3)] + [[0, 0, 0, 1]])   # reposo (objeto) -> mundo evaluado (cuerpo rigido, hueso head)
print('[F] ajuste rigido error max mm', round(float(np.abs(V @ A - W).max()) * 1000, 4))
dw = axis * (ADV * 0.001)
M = Matrix.Translation(cl + dw) @ Matrix.Scale(SC, 4) @ Matrix.Translation(-cl)   # en mundo
T = Mt.inverted() @ M @ Mt
ll.data.transform(T)
bpy.context.view_layer.update()
Pl = ev(ll); cl2 = sum(Pl, Vector()) / len(Pl)
print('[F] llama despues', [round(v * 1000, 2) for v in cl2], 'y min', round(min(p.y for p in Pl) * 1000, 2), 'reflector y min', round(ymin * 1000, 2))
bpy.ops.wm.save_as_mainfile(filepath=a[1]); print('[D] guardado', a[1])
