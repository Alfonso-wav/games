# T-630.6b2 c50: hoja comparativa A/B con Pillow. Uso: python -I c50_sheet.py
from PIL import Image, ImageDraw
T = "C:/tmp/"
OUT = "./art/source/3d/_previews/"
cols = ['front', 'back34', 'uso', 'portL', 'dark']
titles = {'front': 'frente', 'back34': 'tres cuartos trasero (guardada)', 'uso': 'tres cuartos, herramienta en uso', 'portL': 'retrato con casco', 'dark': 'oscuro (solo luz del casco)'}
RH = 525; PAD = 8; HDR = 26
widths = {c: 420 for c in cols}; widths['dark'] = 750
W = sum(widths.values()) + PAD * (len(cols) + 1) + 90
SIL = 250
H = 2 * (RH + HDR) + SIL + HDR + PAD * 6
sheet = Image.new('RGB', (W, H), (24, 24, 26)); dr = ImageDraw.Draw(sheet)
names = {'A': 'A  Carburo', 'B': 'B  Dinamo'}
y = PAD
for r, V in enumerate('AB'):
    x = PAD + 90
    dr.text((PAD, y + HDR + RH // 2), names[V], fill=(230, 200, 150))
    for c in cols:
        im = Image.open(f"{T}f_{V}_{c}.png").convert('RGB')
        im = im.resize((widths[c], RH), Image.LANCZOS) if im.size != (widths[c], RH) else im
        dr.text((x, y + 6), titles[c], fill=(200, 200, 200)); sheet.paste(im, (x, y + HDR)); x += widths[c] + PAD
    y += RH + HDR + PAD
dr.text((PAD + 90, y + 4), "siluetas a 200 px y 60 px de alto: A guardada, A en uso, B guardada, B en uso", fill=(200, 200, 200))
y += HDR; x = PAD + 90
for V in 'AB':
    for nm in ('sil_back34', 'sil_uso'):
        s = Image.open(f"{T}f_{V}_{nm}.png").convert('RGB')
        for hh in (200, 60):
            q = s.resize((int(s.width * hh / s.height), hh), Image.LANCZOS)
            tile = Image.new('RGB', (q.width, hh), (255, 255, 255)); tile.paste(q); sheet.paste(tile, (x, y)); x += q.width + 12
        x += 26
sheet.save(OUT + "tiny_human_v4_ab_sheet.png")
for V in 'AB':
    Image.open(f"{T}f_{V}_single.png").convert('RGB').save(OUT + f"tiny_human_v4_{V}_uso.png")
# comprobacion de cuello (no se entrega)
n = Image.new('RGB', (1000, 1000))
for i, V in enumerate('AB'):
    for j, s in enumerate(('neckL', 'neckR')):
        n.paste(Image.open(f"{T}f_{V}_{s}.png").convert('RGB').resize((420, 525)).crop((0, 0, 420, 500)).resize((500, 500)), (j * 500, i * 500))
n.save(T + "f_neck_check.png"); print(sheet.size)
