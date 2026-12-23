"""tento_v31_glb_compare.py - T-399b (Miriam): compara dos glb de Tento (sin Blender). Huesos (skins[0].joints), clips y duracion/canales.
    python -I tools/lib/blender/tento_v31_glb_compare.py <a.glb> <b.glb> [--allow-extra-clips flag_throw]
Sale 0 si huesos y clips (nombre, canales, segundos) son identicos (salvo clips extra permitidos en b); 1 si no. Imprime un JSON por glb."""
import json, struct, sys


def info(p):
    with open(p, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<I4s", f.read(8))
        js = json.loads(f.read(n))
    nodes = js["nodes"]
    joints = [nodes[j]["name"] for j in js["skins"][0]["joints"]]
    clips = {a["name"]: {"channels": len(a["channels"]), "sec": round(max(js["accessors"][s["input"]].get("max", [0])[0] for s in a["samplers"]), 3)} for a in js["animations"]}
    return {"bones": joints, "clips": clips}


if __name__ == "__main__":
    a, b = info(sys.argv[1]), info(sys.argv[2])
    allow = set(sys.argv[sys.argv.index("--allow-extra-clips") + 1:]) if "--allow-extra-clips" in sys.argv else set()
    for k, v in (("A", a), ("B", b)):
        print(k, len(v["bones"]), "huesos", len(v["clips"]), "clips")
    bad = []
    if a["bones"] != b["bones"]:
        bad.append("huesos distintos (orden/nombres): %s" % (set(a["bones"]) ^ set(b["bones"]) or "mismo set, distinto orden"))
    extra = set(b["clips"]) - set(a["clips"])
    if extra - allow or set(a["clips"]) - set(b["clips"]):
        bad.append("clips distintos: solo A %s, solo B %s" % (sorted(set(a["clips"]) - set(b["clips"])), sorted(extra - allow)))
    for c in a["clips"]:
        if c in b["clips"] and a["clips"][c] != b["clips"][c]:
            bad.append("clip %s: %s != %s" % (c, a["clips"][c], b["clips"][c]))
    print("COMPARE", "OK" if not bad else "FAIL " + "; ".join(bad))
    sys.exit(1 if bad else 0)
