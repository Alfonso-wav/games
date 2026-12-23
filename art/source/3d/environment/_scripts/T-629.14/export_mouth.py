import sys
sys.path.insert(0, r"./art/source/3d/environment/_scripts/T-629.14")
import bpy
import t629_14_common as C
names=[o.name for o in bpy.data.objects]
C.export_selected(C.GLBDIR + "/garden_burrow_mouth.glb", names)
print("EXPORTED")
