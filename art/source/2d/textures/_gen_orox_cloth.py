# T-216 Orox v3 cloth detail: fine technical twill with irregular wear. Tileable 1024. Pure Python + PIL (no numpy).
import math, random
from PIL import Image
S = 1024; P = 8; N = S // P
OUT = './game/assets/textures/orox_v3_cloth_'
rnd = random.Random(216)

def vnoise(n, seed):
    r = random.Random(seed); g = [[r.random() for _ in range(n)] for _ in range(n)]
    cs = S / n
    def f(x, y):
        gx = x / cs; gy = y / cs; x0 = int(gx); y0 = int(gy); tx = gx - x0; ty = gy - y0
        tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
        x1 = (x0 + 1) % n; y1 = (y0 + 1) % n; x0 %= n; y0 %= n
        a = g[y0][x0] + (g[y0][x1] - g[y0][x0]) * tx
        b = g[y1][x0] + (g[y1][x1] - g[y1][x0]) * tx
        return a + (b - a) * ty
    return f
wearA = vnoise(8, 1); wearB = vnoise(32, 2); fine = vnoise(256, 3)
warp_amp = [0.85 + 0.3 * rnd.random() for _ in range(N)]
weft_amp = [0.85 + 0.3 * rnd.random() for _ in range(N)]
warp_tone = [rnd.gauss(0, 1) for _ in range(N)]
weft_tone = [rnd.gauss(0, 1) for _ in range(N)]
slub = {rnd.randrange(N): rnd.randrange(N) for _ in range(40)}  # (thread, along-pos) slubs
H = [0.0] * (S * S); T = [0.0] * (S * S)
sinp = [math.sin(math.pi * (k + .5) / P) ** 0.8 for k in range(P)]
for y in range(S):
    j = y // P; v = y % P
    for x in range(S):
        i = x // P; u = x % P
        if (i + j) % 4 < 2:
            h = 0.55 + 0.45 * sinp[u] * warp_amp[i]; t = warp_tone[i]
        else:
            h = 0.55 + 0.45 * sinp[v] * weft_amp[j]; t = weft_tone[j]
        h += (fine(x, y) - .5) * 0.18
        H[y * S + x] = h; T[y * S + x] = t
def blur(a):  # wrap 3x3 box
    o = [0.0] * (S * S)
    for y in range(S):
        r0 = ((y - 1) % S) * S; r1 = y * S; r2 = ((y + 1) % S) * S
        for x in range(S):
            xm = (x - 1) % S; xp = (x + 1) % S
            o[r1 + x] = (a[r0 + xm] + a[r0 + x] + a[r0 + xp] + a[r1 + xm] + a[r1 + x] + a[r1 + xp] + a[r2 + xm] + a[r2 + x] + a[r2 + xp]) / 9
    return o
H = blur(H)
alb = []; rgh = []; nrm = []
STR = 3.0
for y in range(S):
    ym = ((y - 1) % S) * S; yp = ((y + 1) % S) * S; r = y * S
    for x in range(S):
        k = r + x; xm = (x - 1) % S; xp = (x + 1) % S
        dx = (H[r + xp] - H[r + xm]) * 0.5; dy = (H[yp + x] - H[ym + x]) * 0.5
        nx = -dx * STR; ny = dy * STR; nz = 1.0; l = math.sqrt(nx * nx + ny * ny + 1)
        nrm.append((int((nx / l * .5 + .5) * 255 + .5), int((ny / l * .5 + .5) * 255 + .5), int((nz / l * .5 + .5) * 255 + .5)))
        wear = max(0.0, (wearA(x, y) * 0.65 + wearB(x, y) * 0.35 - 0.52) * 3.0); wear = min(wear, 1.0)
        h = H[k]
        g = 36.0 * (0.72 + 0.5 * h) + T[k] * 2.0 + wear * 7.0
        alb.append((g * 0.97, g * 1.0, g * 1.12))
        rgh.append(0.87 + (0.5 - h) * 0.07 - wear * 0.05 + (fine(x + 7, y + 3) - .5) * 0.03)
# normalise albedo mean luminance to ~38 sRGB
lum = sum(0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2] for a in alb) / len(alb)
s = 38.0 / lum
A = Image.new('RGB', (S, S)); A.putdata([tuple(min(255, int(c * s + .5)) for c in a) for a in alb])
R = Image.new('L', (S, S)); R.putdata([int(max(0.0, min(1.0, v)) * 255 + .5) for v in rgh])
Nn = Image.new('RGB', (S, S)); Nn.putdata(nrm)
A.save(OUT + 'albedo.png'); Nn.save(OUT + 'normal.png'); R.save(OUT + 'rough.png')
print('lum', sum(0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2] for a in A.getdata()) / (S * S),
      'rough', sum(R.getdata()) / (S * S) / 255)
