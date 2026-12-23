import sys, numpy as np
from PIL import Image
O = "C:/Users/usuario/humano_lab/t5j/diag/"
ps = [("head2", "C:/Users/usuario/humano_lab/t5e2b/v3d2/lclose.png"), ("head3 base", O + "sk_base/lclose.png"), ("head3 sin normal", O + "sk_nonormal/lclose.png")]
if len(sys.argv) > 1: ps = [(a.split("=")[0], a.split("=", 1)[1]) for a in sys.argv[2:]]; out = sys.argv[1]
else: out = O + "burncmp.png"
ims = []
for n, p in ps:
    im = Image.open(p).convert("RGB").resize((640, 640), Image.LANCZOS); a = np.asarray(im).astype(np.float32) / 255
    mx = a.max(2); lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # region de la quemadura: centro de la imagen (sien/mejilla), 50% central
    c = lum[160:480, 160:480]; cm = mx[160:480, 160:480]
    print(n, "centro: lum>0.9", round(float((c > 0.9).mean()), 4), " maxcanal>0.95", round(float((cm > 0.95).mean()), 4), " lum p99", round(float(np.percentile(c, 99)), 3), " lum max", round(float(c.max()), 3))
    ims.append(im)
s = Image.new("RGB", (640 * len(ims), 640))
for i, m in enumerate(ims): s.paste(m, (i * 640, 0))
s.save(out); print(out)
