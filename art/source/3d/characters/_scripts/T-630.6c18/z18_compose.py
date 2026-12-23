# T-630.6c18 z18: rotula la hoja y mide pixeles quemados (canal >= 0.98 y saturacion > 0.45) en los paneles de luz neutra (los 7 primeros).
# Los 7 paneles son claros; el fondo gris es neutro (saturacion ~0), asi que solo cuenta el personaje, menos llama y faro (zonas con R>>B y muy brillantes en el panel de la lampara).
import numpy as np
from PIL import Image, ImageDraw
T = "C:/Users/usuario/AppData/Local/Temp/c18/raw.png"; OUT = "./art/source/3d/_previews/T-630.6c18_texturas_sheet.png"
S = Image.open(T).convert("RGB"); A = np.asarray(S).astype(np.float32) / 255; names = ["frente", "tres cuartos", "trasera", "perfil izq.", "cara y casco", "guante izq.", "mochila", "luz oscura lateral"]
for i, n in enumerate(names[:7]):
    r, c = divmod(i, 4); P = A[r * 640:(r + 1) * 640, c * 640:(c + 1) * 640]; mx = P.max(-1); mn = P.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-4)
    bg = (sat < .08) & (mx > .3); char = ~bg; burnt = (mx >= .98) & (sat > .45)
    print("[Q] %s: personaje %d px, quemados %d (%.3f %%), canal>=0.98 sin saturar %d" % (n, char.sum(), burnt.sum(), 100 * burnt.sum() / max(char.sum(), 1), ((mx >= .98) & (sat <= .45) & char).sum()))
d = ImageDraw.Draw(S)
for i, n in enumerate(names):
    r, c = divmod(i, 4); d.text((c * 640 + 8, r * 640 + 8), n, fill=(240, 240, 240) if i == 7 else (20, 20, 20))
S.save(OUT); print(S.size, OUT)
