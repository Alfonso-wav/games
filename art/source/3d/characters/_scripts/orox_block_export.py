# T-145.4 Fase 1 - exporta orox_block.blend a glb. Llamada APARTE de la construccion (L-021):
# blender.exe -b art/source/3d/characters/orox_block.blend --python orox_block_export.py
# Reutiliza tools/lib/blender/export_rig_glb.py (export_rig). Solo ARMATURE y MESH: los empties *_viz (orox_viz) no salen del Blender.
import bpy, os, time
exec(open(r"./tools/lib/blender/export_rig_glb.py", encoding="utf-8").read())
GLB = r"./game/assets/models/characters/orox_block.glb"
r = export_rig(GLB, {"walk_test": ("walk_test", 0, 20), "eye_test": ("eye_test", 0, 120)}, only_types=("ARMATURE", "MESH"))
print("EXPORT", r)
print("HORA_GLB", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(GLB))), os.path.getsize(GLB), "bytes")
