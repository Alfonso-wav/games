import json, struct
p = "./game/assets/models/rooms/house_interior.glb"
f = open(p, "rb"); f.read(12)
cl, _ = struct.unpack("<II", f.read(8)); js = json.loads(f.read(cl))
for n in js["nodes"]:
    nm = n.get("name", "")
    if nm.startswith("study_shell_oak") or nm.startswith("study_shell_walnut"):
        m = js["meshes"][n["mesh"]]
        for pr in m["primitives"]:
            a = js["accessors"][pr["attributes"]["POSITION"]]
            print(nm, [round(x, 2) for x in a["min"]], [round(x, 2) for x in a["max"]], n.get("translation"), a["count"], "uv", pr["attributes"].get("TEXCOORD_0"))
print(js["materials"][9].get("extensions"), js["materials"][9].get("pbrMetallicRoughness"))
