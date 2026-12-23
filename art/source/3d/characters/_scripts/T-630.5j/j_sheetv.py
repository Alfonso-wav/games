import sys
from PIL import Image, ImageDraw
d = "C:/Users/usuario/humano_lab/t5j/diag"
vs = sys.argv[2:]; cols = ["rprof", "r34", "l34"]
ims = [[Image.open(f"{d}/{v}/{c}.png").convert("RGB") for c in cols] for v in vs]
w, h = ims[0][0].size
s = Image.new("RGB", (w * len(vs), h * 3)); dr = ImageDraw.Draw(s)
for r, v in enumerate(vs):
    for c, k in enumerate(cols):
        s.paste(ims[r][c], (r * w, c * h)); dr.text((r * w + 6, c * h + 6), f"{v} {k}", fill=(255, 255, 0))
s.save(sys.argv[1]); print(s.size)
