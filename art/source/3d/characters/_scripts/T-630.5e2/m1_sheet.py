import numpy as np
from PIL import Image, ImageDraw
L = "C:/Users/usuario/humano_lab/t5e2/"; names = ["base", "sss0", "sssfix", "prem", "half"]; ims = []
for n in names:
    im = Image.open(L + f"m1_{n}/lclose.png").convert("RGB"); a = np.asarray(im).astype(np.float32) / 255
    lum = a.mean(-1); c = lum[150:500, 100:500]
    print(n, "media", round(float(c.mean()), 3), "p99", round(float(np.percentile(c, 99)), 3), ">0.9:", round(float((c > 0.9).mean()), 4), "RGB medio", a[150:500, 100:500].reshape(-1, 3).mean(0).round(3))
    d = ImageDraw.Draw(im); d.text((6, 6), n, fill=(255, 255, 0)); ims.append(im)
W = Image.new("RGB", (600 * 3, 600 * 2))
for i, im in enumerate(ims): W.paste(im, ((i % 3) * 600, (i // 3) * 600))
W.save(L + "m1_sheet.png")
