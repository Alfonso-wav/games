from PIL import Image
a = Image.open("C:/Users/usuario/humano_lab/t5e2b/v3d2/front.png").convert("RGB"); b = Image.open("C:/Users/usuario/humano_lab/t5j/diag/hb_D2/front.png").convert("RGB")
print(a.size, b.size)
def crop(im):
    w, h = im.size; box = (int(w * 0.22), int(h * 0.26), int(w * 0.78), int(h * 0.42)); c = im.crop(box); return c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
ca, cb = crop(a), crop(b); s = Image.new("RGB", (ca.width, ca.height + cb.height)); s.paste(ca, (0, 0)); s.paste(cb, (0, ca.height))
s.save("C:/Users/usuario/humano_lab/t5j/diag/browcmp.png"); print(s.size)
