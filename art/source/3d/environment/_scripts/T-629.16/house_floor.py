"""Lista nodos del suelo del estudio en house_interior.glb y la media de albedo de oak/walnut. python -I house_floor.py"""
import json, struct, io, sys
sys.path.insert(0, "./art/source/3d/environment/_scripts/T-629.16")
from PIL import Image
import numpy as np
p = "./game/assets/models/rooms/house_interior.glb"
f = open(p, "rb"); f.read(12)
cl, _ = struct.unpack("<II", f.read(8)); js = json.loads(f.read(cl))
bl, _ = struct.unpack("<II", f.read(8)); b = f.read(bl)
for n in js["nodes"]:
    nm = n.get("name", "")
    if "study" in nm.lower() and ("oak" in nm.lower() or "walnut" in nm.lower() or "floor" in nm.lower()):
        m = js["meshes"][n["mesh"]] if "mesh" in n else None
        mats = [js["materials"][pr["material"]]["name"] for pr in m["primitives"]] if m else None
        print(nm, mats)
def img(i):
    im = js["images"][i]; bv = js["bufferViews"][im["bufferView"]]
    return Image.open(io.BytesIO(b[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]))
def srgb2lin(x): return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
for nm, i in (("oak", 23), ("walnut", 29)):
    a = np.asarray(img(i).convert("RGB")) / 255.0
    print(nm, "sRGB mean", a.reshape(-1, 3).mean(0).round(3), "lin mean", srgb2lin(a).reshape(-1, 3).mean(0).round(4), "std luma", a.mean(2).std().round(3))
    img(i).convert("RGB").resize((512, 512)).save("./art/source/3d/environment/_scripts/T-629.16/_ref_%s_albedo.png" % nm)
# orm
for nm, i in (("oak", 22), ("walnut", 28)):
    a = np.asarray(img(i).convert("RGB")) / 255.0
    print(nm, "ORM mean", a.reshape(-1, 3).mean(0).round(3))
