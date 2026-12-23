# T-630.5b: hoja final de v3c: cuerpo (4), caras grandes (4), nuca/perfil derecho, hombro con boton y tirante, bajo del peto.
from PIL import Image, ImageDraw
import os
R = "C:/Users/usuario/humano_lab/t5b/"
rows = [([("fB/front", "cuerpo frente"), ("fB/side", "perfil"), ("fB/back", "espalda"), ("fB/front3", "3/4")], 560),
        ([("fH/front", "cara frente"), ("fH/l34", "3/4 izq."), ("fH/r34", "3/4 der."), ("fH/lprof", "perfil izq.")], 540),
        ([("fH/nape", "nuca"), ("fH/rprof", "perfil der."), ("fB/jF", "tirante delante"), ("fB/jS", "hombro y boton"), ("fB/btn", "boton"), ("fB/hem", "bajo del peto")], 360)]
W = 2240; sheet = Image.new("RGB", (W, sum(h for _, h in rows)), (8, 10, 14)); y = 0
for items, h in rows:
    cw = W // len(items)
    for i, (n, lab) in enumerate(items):
        im = Image.open(R + n + ".png").convert("RGB"); s = h / im.height; im = im.resize((int(im.width * s), h), Image.LANCZOS)
        if im.width > cw: im = im.crop(((im.width - cw) // 2, 0, (im.width - cw) // 2 + cw, h))
        sheet.paste(im, (i * cw + (cw - im.width) // 2, y)); ImageDraw.Draw(sheet).text((i * cw + 8, y + 6), lab, fill=(200, 190, 170))
    y += h
out = "./art/source/3d/_previews/T-630/tiny_human_v3c_sheet.png"; os.makedirs(os.path.dirname(out), exist_ok=True); sheet.save(out); print(sheet.size)
