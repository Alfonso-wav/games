"""Primitivas por nodo: atributos, material, vertices, tris. python -I prims.py a.glb"""
import json, struct, sys
for p in sys.argv[1:]:
    f = open(p, "rb"); f.read(12)
    cl, _ = struct.unpack("<II", f.read(8)); js = json.loads(f.read(cl))
    print("==", p.split("/")[-1])
    for n in js["nodes"]:
        if "mesh" not in n: 
            print(" ", n.get("name"), "translation", n.get("translation"), "rot", n.get("rotation"), "scale", n.get("scale"), "children", n.get("children"), "extras", n.get("extras"))
            continue
        for pr in js["meshes"][n["mesh"]]["primitives"]:
            a = pr["attributes"]
            print(" ", n["name"], "mat", js["materials"][pr["material"]]["name"], "attrs", sorted(a), "verts", js["accessors"][a["POSITION"]]["count"], "tris", js["accessors"][pr["indices"]]["count"] // 3, "t", n.get("translation"))
