# T-630.6c17 z17: monta la hoja de contacto final con PIL a partir de fA.png (tres: neutra, oscura) y fB.png (6 paneles de 640)
from PIL import Image, ImageDraw
T = "C:/Users/usuario/AppData/Local/Temp/c17/"; OUT = "./art/source/3d/_previews/T-630.6c17_acabado_sheet.png"
A = Image.open(T + "fA.png").convert("RGB"); B = Image.open(T + "fB.png").convert("RGB")
tres = A.crop((0, 0, 960, 960)); osc = A.crop((960, 0, 1920, 960))
pb = lambda i: B.crop(((i % 3) * 640, (i // 3) * 640, (i % 3) * 640 + 640, (i // 3) * 640 + 640))
perfil, tras, moch, ml, mr, homb = [pb(i) for i in range(6)]
S = Image.new("RGB", (1920, 1440), (30, 30, 32))
S.paste(tres, (0, 0))
for img, (x, y) in ((perfil, (960, 0)), (tras, (1440, 0)), (moch, (960, 480)), (homb, (1440, 480))): S.paste(img.resize((480, 480), Image.LANCZOS), (x, y))
for img, x in ((ml, 0), (mr, 480), (osc, 960)): S.paste(img.resize((480, 480), Image.LANCZOS), (x, 960))
S.paste(osc.resize((480, 480), Image.LANCZOS), (1440, 960)) if False else None
d = ImageDraw.Draw(S)
for t, (x, y) in (("tres cuartos", (8, 8)), ("perfil", (968, 8)), ("trasera", (1448, 8)), ("mochila", (968, 488)), ("hombrera y bastidor", (1448, 488)), ("guante izq. (3 dedos)", (8, 968)), ("guante der.", (488, 968)), ("luz de prueba lateral", (968, 968))): d.text((x, y), t, fill=(235, 235, 235))
# ultimo hueco: tres cuartos trasero-izq con el tubo, tomado de la hoja de comprobacion
S.paste(Image.open(T + "v5b.png").convert("RGB").crop((1280, 640, 1920, 1280)).resize((480, 480), Image.LANCZOS), (1440, 960)); d.text((1448, 968), "bastidor trasero", fill=(235, 235, 235))
S.save(OUT); print(S.size, OUT)
