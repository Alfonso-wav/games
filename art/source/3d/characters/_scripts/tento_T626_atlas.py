# T-626.1: atlas de tarjetas de pelo (4 mechones, RGBA 1024x512, raiz abajo, punta arriba). python tento_T626_atlas.py
import numpy as np
from PIL import Image, ImageDraw
rng = np.random.default_rng(6261)
W, H, SS, COLS = 1024, 512, 4, 4
cw = W // COLS
img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
dr = ImageDraw.Draw(img)
rootc = np.array([13, 10, 9.0]); midc = np.array([24, 19, 16.0]); tipc = np.array([40, 31, 25.0])
for c in range(COLS):
    cx = (c + 0.5) * cw * SS
    nstr = int(rng.integers(26, 36))
    for s in range(nstr):
        xr = cx + rng.uniform(-0.30, 0.30) * cw * SS
        lean = rng.uniform(-0.28, 0.28) * cw * SS
        tipy = (H * SS) * rng.uniform(0.02, 0.30)
        wroot = rng.uniform(3.6, 6.5) * SS * 0.5
        curl = rng.uniform(-0.12, 0.12) * cw * SS
        bright = rng.uniform(0.7, 1.35)
        n = 28
        t = np.linspace(0, 1, n)
        ys = (H * SS) * 1.0 + (tipy - H * SS) * t
        xs = xr + lean * t + curl * np.sin(t * np.pi) + (cx - xr) * 0.35 * t
        w = wroot * (1 - t) ** 0.8 + 0.25 * SS * 0.5
        # strand como tira cuyo color cambia por tramos
        for i in range(n - 1):
            tt = (i + 0.5) / (n - 1)
            col = (rootc * (1 - tt * 2) + midc * tt * 2) if tt < 0.5 else (midc * (1 - (tt - 0.5) * 2) + tipc * (tt - 0.5) * 2)
            col = np.clip(col * bright, 0, 255).astype(int)
            quad = [(xs[i] - w[i], ys[i]), (xs[i] + w[i], ys[i]), (xs[i + 1] + w[i + 1], ys[i + 1]), (xs[i + 1] - w[i + 1], ys[i + 1])]
            dr.polygon(quad, fill=(int(col[0]), int(col[1]), int(col[2]), 255))
    # base solida (raiz) para que la tarjeta no deje huecos junto a la piel
    dr.rectangle([cx - 0.36 * cw * SS, H * SS * 0.93, cx + 0.36 * cw * SS, H * SS], fill=(14, 11, 10, 255))
small = img.resize((W, H), Image.LANCZOS)
a = np.asarray(small).astype(np.float32)
alpha = a[..., 3:4] / 255.0
# sangrado de color hacia el fondo transparente (evita halos en los mips)
rgb = a[..., :3]
mean = (rgb * alpha).sum((0, 1)) / alpha.sum()
rgb = np.where(alpha > 0.02, rgb / np.maximum(alpha, 0.02), mean)
out = np.concatenate([np.clip(rgb, 0, 255), a[..., 3:4]], -1).astype(np.uint8)
for d in ("game/assets/textures/tento_v31", "art/source/2d/textures/tento_t626"):
    Image.fromarray(out, "RGBA").save(d + "/tento_t626_cards_atlas.png")
print("atlas ok, alfa medio %.2f" % (alpha.mean()))
