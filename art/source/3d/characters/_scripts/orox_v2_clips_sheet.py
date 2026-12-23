# T-174a - marca contactos y suelo sobre las vistas de orox_v2_clips_shots.py y arma la hoja con tools/lib/pipeline/contact_sheet.py.
#   python orox_v2_clips_sheet.py <carpeta_shots> <salida.png>
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, r"./tools/lib/pipeline")
import contact_sheet

shots, out = sys.argv[1], sys.argv[2]
HEIGHTS = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None   # opcional: json de alturas de T-174d
info = json.load(open(os.path.join(shots, "shots.json")))
CONTACT = {"walk_00": "L", "walk_08": "R", "run_00": "L", "run_06": "R"}   # contactos del brief: walk f0/f8, run f0/f6
views = []
for key, d in info.items():
    im = Image.open(os.path.join(shots, key + ".png")).convert("RGB")
    dr = ImageDraw.Draw(im)
    gy = d["ground_y"]
    dr.line([(0, gy), (im.width, gy)], fill=(40, 40, 44), width=1)               # suelo z = 0
    for s in "LR":
        x, y = d[s]
        stance = CONTACT.get(key) == s
        col = (230, 50, 40) if stance else (60, 150, 230)
        r = 6 if stance else 3
        dr.ellipse([x - r, y - r, x + r, y + r], outline=col, width=2)
        if stance:
            dr.line([(x, y - 14), (x, gy + 6)], fill=col, width=1)
            dr.text((x + 8, y - 30), f"CONTACTO {s}", fill=col)
    if HEIGHTS:   # T-174d: altura de root y del pie libre (vertice mas bajo) sobre cada vista, del json de orox_v2_clips_t174d.py
        clip, fr = key.split("_"); r = HEIGHTS["after"][clip][int(fr)]; b = HEIGHTS["before"][clip][int(fr)]
        free = [s for s in "LR" if r[f"swing_{s}"]]
        fz = max((r[f"foot_minz_mm_{s}"] for s in free), default=0.0); fb = max((b[f"foot_minz_mm_{s}"] for s in free), default=0.0)
        dr.text((8, 8), f"root Z {r['root_z_mm']:.0f} mm ({r['root_z_mm'] - b['root_z_mm']:+.0f})", fill=(20, 20, 24))
        dr.text((8, 22), f"pie libre Z {fz:.0f} mm ({fz - fb:+.0f})", fill=(20, 20, 24))
    path = os.path.join(shots, key + "_mk.png"); im.save(path)
    views.append(f"{key}={path}")
contact_sheet.build(out, views, cols=4, panel_w=420, write_json=True)
print("SHEET", out)
