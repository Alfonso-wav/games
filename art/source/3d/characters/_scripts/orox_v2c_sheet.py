# T-145.4c - rotula con cotas los PNG de orox_v2c_preview.py y los junta con tools/lib/pipeline/contact_sheet.py
# python orox_v2c_sheet.py <dir_con_v2c_*.png> <salida_sin_extension>
import sys, os, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont
d, outp = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(d, "meta.json"))); W, H = meta["W"], meta["H"]; el = math.radians(10)
try: F = ImageFont.truetype("arial.ttf", 20); FS = ImageFont.truetype("arial.ttf", 17)
except Exception: F = FS = ImageFont.load_default()
COL = (255, 214, 64)
def proj(view, x, y, z):
    m = meta["views"][view]; ppm, tz, ty = m["ppm"], m["tz"], m["ty"]
    if view in ("frente", "cabeza"): r, dd, dd0 = x, -y, -ty
    else: r, dd, dd0 = y - ty, x, 0.0
    return (W / 2 + r * ppm, H / 2 - ((z - tz) * math.cos(el) - (dd - dd0) * math.sin(el)) * ppm)
def dim(dr, p0, p1, txt, off=(0, 0), tick=7, anchor="l", col=COL):
    dr.line([p0, p1], fill=col, width=2)
    for p in (p0, p1):
        dx, dy = (p1[0] - p0[0]), (p1[1] - p0[1]); n = math.hypot(dx, dy) or 1; nx, ny = -dy / n * tick, dx / n * tick
        dr.line([(p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny)], fill=col, width=2)
    mx, my = (p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1]
    tw = dr.textlength(txt, font=F); x = mx if anchor == "l" else mx - tw
    dr.rectangle([x - 3, my - 3, x + tw + 3, my + 24], fill=(20, 20, 24)); dr.text((x, my), txt, fill=col, font=F)
def label(dr, p, txt, col=(255, 130, 130)):
    tw = dr.textlength(txt, font=FS); dr.rectangle([p[0] - 3, p[1] - 2, p[0] + tw + 3, p[1] + 20], fill=(20, 20, 24)); dr.text(p, txt, fill=col, font=FS)
ORDER = ("frente", "perfil", "tq_frontal", "cabeza", "pico")
for v in ORDER:
    im = Image.open(os.path.join(d, f"v2c_{v}.png")).convert("RGB"); dr = ImageDraw.Draw(im)
    if v == "frente":
        dim(dr, proj(v, -0.259, -0.33, 1.44), proj(v, 0.259, -0.33, 1.44), "0,52 m", (-30, -34))
        dim(dr, proj(v, -0.218, -0.33, 0.845), proj(v, 0.218, -0.33, 0.845), "menton 0,44 m", (-70, 40))
        dim(dr, proj(v, -0.30, -0.33, 0.84), proj(v, -0.30, -0.33, 1.40), "0,56 m", (-12, -10), anchor="r")
        dim(dr, proj(v, 0.40, -0.30, 0.0), proj(v, 0.40, -0.30, 1.40), "1,40 m", (-100, 160))
    if v == "cabeza":
        dim(dr, proj(v, -0.259, -0.33, 1.28), proj(v, 0.259, -0.33, 1.28), "0,52 m", (-30, -34))
        dim(dr, proj(v, -0.218, -0.33, 0.845), proj(v, 0.218, -0.33, 0.845), "menton 0,44 m", (-70, 34))
        dim(dr, proj(v, -0.288, -0.33, 0.84), proj(v, -0.288, -0.33, 0.91), "chaflan 0,07", (8, -36))
        p0, p1 = proj(v, -0.218, -0.33, 0.85), proj(v, -0.248, -0.33, 0.909)
        dr.line([p0, p1], fill=(255, 90, 90), width=4); label(dr, (p1[0] + 4, p1[1] - 62), "27,6 grados")
        label(dr, proj(v, -0.12, -0.34, 1.405), "costura: 2 x 13,9 grados", (255, 130, 130))
    if v == "perfil":
        dim(dr, proj(v, 0, -0.341, 1.44), proj(v, 0, 0.147, 1.44), "fondo 0,49 m", (-50, -34))
        dim(dr, proj(v, 0, 0.095, 0.865), proj(v, 0, 0.311, 0.865), "pico 0,22 m", (-30, 56))
    if v == "pico":
        dim(dr, proj(v, 0, 0.095, 0.835), proj(v, 0, 0.311, 0.835), "largo 0,22 m", (-50, 8))
        dim(dr, proj(v, 0, 0.064, 0.885), proj(v, 0, 0.064, 0.975), "0,09", (-70, 0))
        dim(dr, proj(v, 0, 0.19, 0.895), proj(v, 0, 0.19, 0.960), "base 0,065", (-110, -80), anchor="l")
        label(dr, proj(v, 0, 0.13, 0.775), "dientes de perfil: 6", (255, 130, 130))
    im.save(os.path.join(d, f"lab2c_{v}.png"))
rot = {"frente": "frente", "perfil": "perfil (cotas)", "tq_frontal": "3/4 frontal", "cabeza": "cabeza: menton y chaflan", "pico": "pico de perfil"}
args = [f"{rot[v]}={os.path.join(d, 'lab2c_' + v + '.png')}" for v in ORDER]
subprocess.run([sys.executable, "tools/lib/pipeline/contact_sheet.py", outp] + args + ["--cols", "5", "--panel-w", "520"], check=True)
