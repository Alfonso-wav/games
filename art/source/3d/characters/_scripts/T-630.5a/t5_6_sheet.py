import sys, os
from PIL import Image, ImageDraw
R = "C:/Users/usuario/humano_lab/t5/r/"
names = [("front", "FRENTE"), ("side", "PERFIL"), ("back", "ESPALDA"), ("bib", "PETO Y HOMBRO"), ("winch", "TORNO Y MANO"), ("legs", "BOTAS Y PANTALON")]
ims = [Image.open(R + k + ".png").convert("RGB") for k, _ in names]
w, h = ims[0].size; S = Image.new("RGB", (w * 3, h * 2))
for i, (im, (_, lab)) in enumerate(zip(ims, names)):
    S.paste(im, ((i % 3) * w, (i // 3) * h)); ImageDraw.Draw(S).text(((i % 3) * w + 12, (i // 3) * h + 10), lab, fill=(200, 190, 170))
out = sys.argv[1] if len(sys.argv) > 1 else "C:/Users/usuario/humano_lab/t5/sheet_work.png"
os.makedirs(os.path.dirname(out), exist_ok=True); S.save(out); print(S.size)
