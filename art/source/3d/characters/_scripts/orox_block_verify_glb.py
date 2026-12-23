# T-145.4 - comprobacion del glb de Orox sin Blender: python -I orox_block_verify_glb.py <glb>
import json, struct, sys, os, time
p = sys.argv[1]
b = open(p, "rb").read()
magic, ver, ln = struct.unpack("<4sII", b[:12]); assert magic == b"glTF", magic
cl, ct = struct.unpack("<I4s", b[12:20]); j = json.loads(b[20:20 + cl])
nodes = j["nodes"]; sk = j["skins"][0]; joints = [nodes[i]["name"] for i in sk["joints"]]
print("GLB", p, ver, ln, "bytes", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p))))
print("skins", len(j["skins"]), "joints", len(joints))
need = ["hips", "spine", "chest", "neck", "head", "eye_L", "eye_R"] + [f"{a}_{s}" for s in "LR" for a in ("shoulder", "upper_arm", "forearm", "hand", "thigh", "shin", "foot", "toe")]
print("huesos de deformacion que faltan:", [n for n in need if n not in joints])
socks = [n for n in joints if n.startswith("socket_")]; print("sockets en skins[0].joints:", socks)
print("colas:", [n for n in joints if n.startswith("tail_")])
print("nodos *_viz o Empty espurios:", [n["name"] for n in nodes if n["name"].endswith("_viz")])
print("mallas:", [(m["name"], len(m["primitives"]), [t for t in (m.get("extras") or {}).get("targetNames", [])]) for m in j["meshes"]])
print("materiales:", [(m["name"], m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength")) for m in j["materials"]])
print("animaciones:", [(a["name"], len(a["channels"])) for a in j.get("animations", [])])
acc = j["accessors"]; tris = 0
for m in j["meshes"]:
    for pr in m["primitives"]:
        if "indices" in pr: tris += acc[pr["indices"]]["count"] // 3
verts = sum(acc[pr["attributes"]["POSITION"]]["count"] for m in j["meshes"] for pr in m["primitives"])
print("triangulos", tris, "vertices", verts)
mins = [acc[pr["attributes"]["POSITION"]]["min"] for m in j["meshes"] for pr in m["primitives"]]; maxs = [acc[pr["attributes"]["POSITION"]]["max"] for m in j["meshes"] for pr in m["primitives"]]
print("AABB y", round(min(m[1] for m in mins), 3), round(max(m[1] for m in maxs), 3), "x", round(min(m[0] for m in mins), 3), round(max(m[0] for m in maxs), 3), "z", round(min(m[2] for m in mins), 3), round(max(m[2] for m in maxs), 3))
