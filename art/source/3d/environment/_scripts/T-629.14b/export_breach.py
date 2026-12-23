import sys
sys.path.insert(0, r"./art/source/3d/environment/_scripts/T-629.14b")
import bpy
import t629_14_common as C
root = [o for o in bpy.data.objects if o.parent is None][0]
names = [o.name for o in bpy.data.objects]
C.export_selected(C.GLBDIR + "/" + root.name + ".glb", names)
print("EXPORTED", root.name)
