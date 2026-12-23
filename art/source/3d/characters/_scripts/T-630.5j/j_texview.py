import sys, numpy as np
from PIL import Image
T = sys.argv[1]; out = sys.argv[2]
a = Image.open(T + "tiny_human_v3d_head3_albedo.png").convert("RGB"); n = Image.open(T + "tiny_human_v3d_head3_normal.png").convert("RGB")
print(a.size)
na = np.asarray(n).astype(np.float32) / 255 - 0.5; e = np.hypot(na[..., 0], na[..., 1])
print("normal desviacion media", float(e.mean()), "p99", float(np.percentile(e, 99)), "max", float(e.max()))
w, h = a.size; s = Image.new("RGB", (1024, 512)); s.paste(a.resize((512, 512), Image.LANCZOS), (0, 0)); s.paste(n.resize((512, 512), Image.LANCZOS), (512, 0)); s.save(out)
