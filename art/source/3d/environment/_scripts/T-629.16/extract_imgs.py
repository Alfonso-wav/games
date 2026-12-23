"""Extrae las imagenes de un glb a una carpeta: python -I extract_imgs.py a.glb outdir"""
import json, struct, sys, os
p, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
f = open(p, "rb"); f.read(12)
cl, _ = struct.unpack("<II", f.read(8)); js = json.loads(f.read(cl))
bl, _ = struct.unpack("<II", f.read(8)); b = f.read(bl)
for i, im in enumerate(js["images"]):
    bv = js["bufferViews"][im["bufferView"]]
    ext = "jpg" if "jpeg" in im["mimeType"] else "png"
    open(os.path.join(out, "%02d_%s.%s" % (i, im["name"], ext)), "wb").write(b[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
