from PIL import Image, ImageDraw
d = "C:/Users/usuario/humano_lab/t5j/diag"
vs = ["base", "term", "flatshade", "noshadow"]; cols = ["rprof", "l34"]
ims = [[Image.open(f"{d}/{v}/{c}.png").convert("RGB") for c in cols] for v in vs]
w, h = ims[0][0].size
s = Image.new("RGB", (w * 4, h * 2)); dr = ImageDraw.Draw(s)
for r, v in enumerate(vs):
    for c, k in enumerate(cols):
        s.paste(ims[r][c], (r * w, c * h)); dr.text((r * w + 6, c * h + 6), f"{v} {k}", fill=(255, 255, 0))
s.save(f"{d}/diag_sheet2.png"); print(s.size)
