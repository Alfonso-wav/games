"""Compara nodos, traslaciones y cajas de dos glb. python -I check14c.py antes.glb despues.glb"""
import sys
sys.path.insert(0, r"./art/source/3d/environment/_scripts/T-629.16")
import repack as R


def info(p):
    js, _ = R.read_glb(p)
    out = {}
    for n in js["nodes"]:
        e = {"t": [round(v, 4) for v in n.get("translation", [0, 0, 0])],
             "r": [round(v, 4) for v in n.get("rotation", [0, 0, 0, 1])], "box": None}
        if "mesh" in n:
            mn, mx = None, None
            for pr in js["meshes"][n["mesh"]]["primitives"]:
                a = js["accessors"][pr["attributes"]["POSITION"]]
                mn = a["min"] if mn is None else [min(x, y) for x, y in zip(mn, a["min"])]
                mx = a["max"] if mx is None else [max(x, y) for x, y in zip(mx, a["max"])]
            e["box"] = ([round(v, 3) for v in mn], [round(v, 3) for v in mx])
        out[n["name"]] = e
    tris = 0
    for m in js["meshes"]:
        for pr in m["primitives"]:
            tris += js["accessors"][pr["indices"]]["count"] // 3
    return out, tris


a, ta = info(sys.argv[1])
b, tb = info(sys.argv[2])
print("triangulos", ta, "->", tb)
print("nodos iguales:", sorted(a) == sorted(b), sorted(set(a) ^ set(b)))
for k in sorted(a):
    if k in b:
        print(k, "t", a[k]["t"], "->", b[k]["t"], "| r", a[k]["r"] == b[k]["r"], "| caja", a[k]["box"], "->", b[k]["box"])
