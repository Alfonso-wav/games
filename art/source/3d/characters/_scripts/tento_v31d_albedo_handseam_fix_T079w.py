# T-079w (Bruno): blender -b tento_v31_game_rig_d.blend --python this
# Blends the colour step across UV seams near the hand: for every seam edge within 12 cm of the palm, samples both UV sides,
# pushes both toward their mean with a 10 px smooth falloff (also fills the bleed/padding). Backup is made before overwriting.
import bpy, bmesh, numpy as np, shutil, os
TX = './art/source/2d/textures/tento_v31d_albedo.png'
BK = TX.replace('.png', '_pre_T079w.png')
if not os.path.exists(BK): shutil.copy2(TX, BK)
R = 10.0
im = bpy.data.images.load(BK, check_existing=False); im.colorspace_settings.name = 'Non-Color'
W, H = im.size; nc = im.channels
px = np.array(im.pixels[:], np.float32).reshape(H, W, nc); orig = px.copy()
body = bpy.data.objects['Tento_game']; me = body.data; n = len(me.vertices)
gi = {g.index: g.name for g in body.vertex_groups}; hg = np.zeros(n)
for v in me.vertices:
    for g in v.groups:
        if gi[g.group] == 'RightHand': hg[v.index] = g.weight
pa = np.zeros(n, np.float32); me.attributes['palm'].data.foreach_get('value', pa)
P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
hp = P[(pa > 0.4) & (hg > 0.5)].mean(0)
bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
def samp(u, v):
    x = min(max(u * W - 0.5, 0), W - 1.001); y = min(max(v * H - 0.5, 0), H - 1.001)
    x0, y0 = int(x), int(y); fx, fy = x - x0, y - y0
    return (orig[y0, x0] * (1 - fx) * (1 - fy) + orig[y0, x0 + 1] * fx * (1 - fy) + orig[y0 + 1, x0] * (1 - fx) * fy + orig[y0 + 1, x0 + 1] * fx * fy)
num = np.zeros((H, W, nc), np.float32); den = np.zeros((H, W), np.float32); ne = 0
def splat(p0, p1, delta_fn):
    # p0,p1 in pixel coords; per sample point add falloff-weighted delta
    L = max(2, int(np.hypot(*(p1 - p0)) * 1.0))
    for i in range(L + 1):
        t = i / L; c = p0 + (p1 - p0) * t
        x0, x1 = int(c[0] - R - 1), int(c[0] + R + 2); y0, y1 = int(c[1] - R - 1), int(c[1] + R + 2)
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx + 0.5 - c[0], yy + 0.5 - c[1]); w = np.clip(1 - d / R, 0, 1); w = w * w * (3 - 2 * w)
        dl = delta_fn(t)
        num[y0:y1, x0:x1] += w[..., None] * dl; den[y0:y1, x0:x1] += w
for e in bm.edges:
    if len(e.link_faces) != 2: continue
    v0, v1 = e.verts
    if np.linalg.norm(np.array(v0.co) - hp) > 0.12: continue
    uv = []
    for f in e.link_faces:
        d = {l.vert.index: l[uvl].uv.copy() for l in f.loops if l.vert in (v0, v1)}
        uv.append((d[v0.index], d[v1.index]))
    (a0, a1), (b0, b1) = uv
    if (a0 - b0).length < 1e-4 and (a1 - b1).length < 1e-4: continue
    ne += 1
    def mean(t):
        ca = samp(a0.x + (a1.x - a0.x) * t, a0.y + (a1.y - a0.y) * t); cb = samp(b0.x + (b1.x - b0.x) * t, b0.y + (b1.y - b0.y) * t); return ca, cb
    # UV y is bottom-up, numpy rows bottom-up as well (Blender pixel order) -> no flip
    pA0, pA1 = np.array([a0.x * W, a0.y * H]), np.array([a1.x * W, a1.y * H]); pB0, pB1 = np.array([b0.x * W, b0.y * H]), np.array([b1.x * W, b1.y * H])
    splat(pA0, pA1, lambda t: (lambda ca, cb: (ca + cb) * 0.5 - ca)(*mean(t)))
    splat(pB0, pB1, lambda t: (lambda ca, cb: (ca + cb) * 0.5 - cb)(*mean(t)))
msk = den > 1e-4
dl = np.zeros_like(num); dl[msk] = num[msk] / den[msk][:, None]
amt = np.clip(den, 0, 1)[..., None]
out = orig.copy(); out[..., :3] = np.clip(orig[..., :3] + dl[..., :3] * amt, 0, 1)
im.pixels.foreach_set(out.ravel()); im.filepath_raw = TX; im.file_format = 'PNG'; im.save()
print('SEAMFIX edges', ne, 'pixels touched', int(msk.sum()), 'max delta', float(np.abs(dl[..., :3] * amt).max()), 'size', W, H, nc)
