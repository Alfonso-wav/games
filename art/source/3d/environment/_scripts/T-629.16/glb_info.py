"""Informe de un glb: nodos, materiales, texturas (px, bytes), triangulos. python -I glb_info.py a.glb [b.glb ...]"""
import json
import struct
import sys


def load(p):
    with open(p, "rb") as f:
        magic, ver, ln = struct.unpack("<III", f.read(12))
        cl, ct = struct.unpack("<II", f.read(8))
        js = json.loads(f.read(cl))
        bl, bt = struct.unpack("<II", f.read(8))
        binb = f.read(bl)
    return js, binb


def png_size(b):
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None


for p in sys.argv[1:]:
    js, binb = load(p)
    print("==", p)
    tris = 0
    for m in js.get("meshes", []):
        t = 0
        for pr in m["primitives"]:
            if "indices" in pr:
                t += js["accessors"][pr["indices"]]["count"] // 3
        tris += t
    print("tris", tris, "nodes", [n.get("name") for n in js["nodes"]])
    for i, im in enumerate(js.get("images", [])):
        bv = js["bufferViews"][im["bufferView"]]
        d = binb[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        print("img", i, im.get("name"), im.get("mimeType"), png_size(d), bv["byteLength"] // 1024, "KB")
    for i, m in enumerate(js.get("materials", [])):
        pb = m.get("pbrMetallicRoughness", {})
        print("mat", i, m["name"], "base", pb.get("baseColorFactor"), "bct", pb.get("baseColorTexture", {}).get("index"),
              "mr", pb.get("metallicRoughnessTexture", {}).get("index"), "n", m.get("normalTexture", {}).get("index"),
              "em", m.get("emissiveTexture", {}).get("index"), m.get("alphaMode"))
    for i, t in enumerate(js.get("textures", [])):
        print("tex", i, "src", t.get("source"))
    tot = sum(b["byteLength"] for b in js["bufferViews"])
    print("bufferViews total KB", tot // 1024)
