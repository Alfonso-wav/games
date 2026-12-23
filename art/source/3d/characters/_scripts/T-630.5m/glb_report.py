"""Informe de un glb: mallas, triangulos, materiales, imagenes, animaciones. python -I glb_report.py ruta.glb"""
import json, struct, sys
d = open(sys.argv[1], "rb").read()
jl = struct.unpack("<I", d[12:16])[0]
j = json.loads(d[20:20 + jl])
print("extensionsUsed", j.get("extensionsUsed"))
print("scenes", j["scenes"], "nodes", len(j["nodes"]), "skins", [(len(s["joints"])) for s in j.get("skins", [])])
acc = j["accessors"]
tot = 0
for i, m in enumerate(j["meshes"]):
    t = 0
    for p in m["primitives"]:
        t += acc[p["indices"]]["count"] // 3 if "indices" in p else acc[p["attributes"]["POSITION"]]["count"] // 3
        print("  prim", m.get("name"), "mat", p.get("material"), j["materials"][p["material"]]["name"] if "material" in p else None, acc[p["indices"]]["count"]//3)
    print("mesh", i, m.get("name"), "tris", t)
    tot += t
print("total tris", tot)
for i, n in enumerate(j["nodes"]):
    if "mesh" in n or "skin" in n:
        print("node", i, n["name"], "mesh", n.get("mesh"), "skin", n.get("skin"), {k: n[k] for k in ("translation", "rotation", "scale") if k in n})
for i, m in enumerate(j["materials"]):
    print("mat", i, json.dumps(m)[:400])
for i, im in enumerate(j.get("images", [])):
    bv = j["bufferViews"][im["bufferView"]] if "bufferView" in im else None
    print("img", i, im.get("name"), im.get("mimeType"), bv["byteLength"] if bv else im.get("uri"))
for i, t in enumerate(j.get("textures", [])): print("tex", i, t)
print("samplers", j.get("samplers"))
for a in j.get("animations", []):
    mx = 0
    for s in a["samplers"]:
        mx = max(mx, acc[s["input"]].get("max", [0])[0])
    print("anim", a["name"], "channels", len(a["channels"]), "len", mx)
