from PIL import Image
O = "C:/Users/usuario/humano_lab/t5j/diag/"
ims = [Image.open(O + p) for p in ("hv_D1/l34.png", "D1_noshadow/l34.png", "D1_noskinshadow/l34.png")]
w, h = ims[0].size; s = Image.new("RGB", (w * 3, h))
for i, m in enumerate(ims): s.paste(m, (i * w, 0))
s.save(O + "cmp_l34.png")
