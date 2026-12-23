import sys
from PIL import Image, ImageDraw
d = "C:/Users/usuario/humano_lab/t5j/diag"
vs = ["base", "noshadow", "flatlit", "noskinshadow"]; cols = ["rprof", "r34", "l34"]
ims = [[Image.open(f"{d}/{v}/{c}.png").convert("RGB") for c in cols] for v in vs]
w, h = ims[0][0].size
s = Image.new("RGB", (w * 3, h * 4)); dr = ImageDraw.Draw(s)
for r, v in enumerate(vs):
    for c, k in enumerate(cols):
        s.paste(ims[r][c], (c * w, r * h)); dr.text((c * w + 6, r * h + 6), f"{v} {k}", fill=(255, 255, 0))
s.save(f"{d}/diag_sheet.png"); print(s.size)
