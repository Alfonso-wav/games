# T-174c - compara dos glb sin Blender: python -I glb_compare.py <nuevo.glb> <referencia.glb>
# Huesos/sockets (skins[0].joints), clips (duracion), targetNames de morph, mallas, nodos; informa diferencias.
import json, struct, sys
def load(p):
    b = open(p, "rb").read(); cl = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + cl])
    bin_ = b[20 + cl + 8:]
    return j, bin_
def info(p):
    j, bn = load(p); n = j["nodes"]; acc = j["accessors"]
    joints = [n[i]["name"] for i in j["skins"][0]["joints"]]
    anims = {}
    for a in j.get("animations", []):
        d = 0.0
        for s in a["samplers"]: d = max(d, acc[s["input"]]["max"][0])
        anims[a["name"]] = round(d, 4)
    meshes = {m["name"]: (m.get("extras") or {}).get("targetNames", []) for m in j["meshes"]}
    return dict(joints=joints, anims=anims, meshes=meshes, nodes=sorted(x["name"] for x in n),
                tris=sum(acc[pr["indices"]]["count"] // 3 for m in j["meshes"] for pr in m["primitives"] if "indices" in pr))
a, b = info(sys.argv[1]), info(sys.argv[2])
for k, v in (("NUEVO", a), ("REF", b)):
    print(k, "huesos", len(v["joints"]), "sockets", len([x for x in v["joints"] if x.startswith("socket_")]), "anims", v["anims"], "tris", v["tris"])
    print("  mallas/morph", v["meshes"])
sa, sb = set(a["joints"]), set(b["joints"])
print("huesos solo nuevo:", sorted(sa - sb)); print("huesos solo ref:", sorted(sb - sa))
na, nb = set(a["nodes"]), set(b["nodes"])
print("nodos solo nuevo:", sorted(na - nb)); print("nodos solo ref:", sorted(nb - na))
print("orden de joints igual:", a["joints"] == b["joints"])
