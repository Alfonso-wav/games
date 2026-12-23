# T-630.6c15 instalacion: abre el .blend de trabajo y lo guarda sobre el de uso del repo (asi las rutas relativas se reescriben bien).
# blender -b --python s15_install.py -- <entrada.blend> <destino.blend>
import sys
a = sys.argv[sys.argv.index('--') + 1:]
import bpy
bpy.ops.wm.open_mainfile(filepath=a[0]); bpy.ops.wm.save_as_mainfile(filepath=a[1]); print('[D] instalado', a[1])
