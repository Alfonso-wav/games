# UV layout PNG (numpy, no UI): blender -b file --python this -- out.png [res]; faces tinted by local texel density vs median (green ok, red squashed, blue stretched)
import bpy, bmesh, sys, zlib, struct, numpy as np
a = sys.argv[sys.argv.index('--')+1:]; out = a[0]; R = int(a[1]) if len(a) > 1 else 1024
me = bpy.data.objects['Tento_game'].data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active
ar3 = np.array([f.calc_area() for f in bm.faces])
aruv = np.array([abs(sum((l[uv].uv.x * l.link_loop_next[uv].uv.y - l.link_loop_next[uv].uv.x * l[uv].uv.y) for l in f.loops)) / 2 for f in bm.faces])
td = np.sqrt(aruv / ar3); med = np.median(td); rel = np.log2(np.clip(td / med, 1e-3, 1e3))
img = np.full((R, R, 3), 255, np.uint8)
def line(p, q, col):
    n = int(max(abs(p[0]-q[0]), abs(p[1]-q[1])) * R) + 2
    for t in np.linspace(0, 1, n):
        x = int((p[0] + (q[0]-p[0]) * t) * R); y = R - 1 - int((p[1] + (q[1]-p[1]) * t) * R)
        if 0 <= x < R and 0 <= y < R: img[y, x] = col
for f, r in zip(bm.faces, rel):
    col = (60, 60, 60) if abs(r) < 0.5 else ((220, 40, 40) if r < 0 else (40, 60, 230))
    for l in f.loops: line(l[uv].uv, l.link_loop_next[uv].uv, col)
h, w, c = img.shape
raw = b"".join(b"\x00" + img[y].tobytes() for y in range(h))
ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
open(out, 'wb').write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 6)) + ch(b"IEND", b""))
print('uvview ok, faces off by >1.4x:', int((abs(rel) > 0.5).sum()), 'of', len(rel))
