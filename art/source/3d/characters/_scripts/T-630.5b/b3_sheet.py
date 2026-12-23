import sys
from PIL import Image
d, names, out, cols = sys.argv[1], sys.argv[2].split(","), sys.argv[3], int(sys.argv[4])
ims = [Image.open(f"{d}/{n}.png").convert("RGB") for n in names]
w, h = ims[0].size; s = float(sys.argv[5]); w2, h2 = int(w*s), int(h*s); rows = (len(ims)+cols-1)//cols
sh = Image.new("RGB", (w2*cols, h2*rows))
for i, im in enumerate(ims): sh.paste(im.resize((w2, h2), Image.LANCZOS), ((i%cols)*w2, (i//cols)*h2))
sh.save(out); print(sh.size)
