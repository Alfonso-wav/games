# T-630.5b: reimporta el glb de v3c en una escena vacia y comprueba alphaMode del pelo, acciones, huesos y triangulos.
import bpy, json, struct
P = "./art/source/3d/characters/_export/tiny_human_v3c.glb"
with open(P, "rb") as f:
    f.read(12); n, t = struct.unpack("<II", f.read(8)); js = json.loads(f.read(n))
print("[G] materiales con alphaMode", [(m["name"], m.get("alphaMode")) for m in js["materials"] if m.get("alphaMode")], "doubleSided hair", [m.get("doubleSided") for m in js["materials"] if "hair" in m["name"]])
print("[G] animaciones", [a["name"] for a in js.get("animations", [])], "skins", len(js["skins"]), "joints", len(js["skins"][0]["joints"]), "meshes", len(js["meshes"]), "imagenes", len(js["images"]))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=P)
print("[G] reimportado: objetos", len(bpy.data.objects), "acciones", [a.name for a in bpy.data.actions], "huesos", sum(len(a.bones) for a in bpy.data.armatures))
hm = [m for m in bpy.data.materials if "hair" in m.name]; print("[G] hair mats", [(m.name, m.blend_method if hasattr(m, "blend_method") else None) for m in hm])
