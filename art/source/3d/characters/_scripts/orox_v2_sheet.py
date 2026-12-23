# T-145.4b - rotula con cotas los PNG de orox_v2_preview.py y los junta con tools/lib/pipeline/contact_sheet.py
# python orox_v2_sheet.py <dir_con_v2_*.png> <salida_sin_extension>
import sys, os, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont
d, outp = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(d, "meta.json"))); ppm = meta["ppm"]; W, H = meta["W"], meta["H"]; el = math.radians(10)
try: F = ImageFont.truetype("arial.ttf", 20); FS = ImageFont.truetype("arial.ttf", 17)
except Exception: F = FS = ImageFont.load_default()
def proj(view, x, y, z):
    if view == "frente": r, dd = x, -y
    elif view == "perfil": r, dd = y, x
    else: r, dd = -x, y
    return (W / 2 + r * ppm, H / 2 - ((z - 0.72) * math.cos(el) - dd * math.sin(el)) * ppm)
COL = (255, 214, 64)
def dim(dr, p0, p1, txt, off=(0, 0), tick=7, anchor="l"):
    dr.line([p0, p1], fill=COL, width=2)
    for p in (p0, p1):
        dx, dy = (p1[0] - p0[0]), (p1[1] - p0[1]); n = math.hypot(dx, dy) or 1; nx, ny = -dy / n * tick, dx / n * tick
        dr.line([(p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny)], fill=COL, width=2)
    mx, my = (p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1]
    tw = dr.textlength(txt, font=F); x = mx if anchor == "l" else mx - tw
    dr.rectangle([x - 3, my - 3, x + tw + 3, my + 24], fill=(20, 20, 24)); dr.text((x, my), txt, fill=COL, font=F)
yb, ytip, yhb = 0.095, 0.311, 0.147     # raiz del pico en la nuca (z 0,93), punta del diente central, punto mas atras de la cabeza
views = {}
for v in ("frente", "perfil", "espalda", "tq_trasero"):
    im = Image.open(os.path.join(d, f"v2_{v}.png")).convert("RGB"); dr = ImageDraw.Draw(im)
    if v == "frente":
        dim(dr, proj(v, -0.30, -0.33, 0.84), proj(v, -0.30, -0.33, 1.40), "0,56 m (40 %)", (-12, -10), anchor="r")
        dim(dr, proj(v, -0.259, -0.33, 1.44), proj(v, 0.259, -0.33, 1.44), "0,52 m", (-30, -34))
        dim(dr, proj(v, 0.40, -0.30, 0.0), proj(v, 0.40, -0.30, 1.40), "1,40 m", (-100, 160), anchor="l")
    if v == "perfil":
        dim(dr, proj(v, 0, -0.335, 1.44), proj(v, 0, 0.147, 1.44), "fondo 0,48 m", (-50, -34))
        dim(dr, proj(v, 0, yb, 0.865), proj(v, 0, ytip, 0.865), "pico 0,22 m (0,47 fondo)", (-40, 20))
        dim(dr, proj(v, 0, -0.38, 0.84), proj(v, 0, -0.38, 1.40), "0,56", (-62, 0))
        p0, p1 = proj(v, 0, -0.275, 1.40), proj(v, 0, 0.100, 1.40 - 0.375 * math.tan(math.radians(10)))
        dr.line([p0, p1], fill=(255, 90, 90), width=3); dr.text((p0[0] + 40, p0[1] + 12), "techo 10 grados", fill=(255, 120, 120), font=FS)
    im.save(os.path.join(d, f"lab_{v}.png"))
rot = {"frente": "frente", "perfil": "perfil (cotas)", "espalda": "espalda", "tq_trasero": "3/4 trasero"}
args = [f"{rot[v]}={os.path.join(d, 'lab_' + v + '.png')}" for v in ("frente", "perfil", "espalda", "tq_trasero")]
subprocess.run([sys.executable, "tools/lib/pipeline/contact_sheet.py", outp] + args + ["--cols", "4", "--panel-w", "560"], check=True)
