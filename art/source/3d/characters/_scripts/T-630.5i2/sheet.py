# T-630.5i2: hoja de contacto: fila 1 = clothes3 retocado (5i2), fila 2 = mismas vistas de clothes3 (5i). Luz principal a la mitad en ambas. Uso: python -I sheet.py
from PIL import Image, ImageDraw
L = 'C:/Users/usuario/humano_lab/t5i2/'
rd = lambda p: Image.open(p).convert('RGB').resize((480, 672))
V = (('front', 'frente'), ('front3', '3/4'), ('side', 'perfil'), ('sleeveL', 'manga izq'), ('kneeL', 'rodilla izq'), ('legs', 'botas'))
S = Image.new('RGB', (480 * 6, 672 * 2), (20, 20, 20)); d = ImageDraw.Draw(S)
for r, (fol, pre) in enumerate((('newF', 'NUEVO (T-630.5i2): '), ('oldr', 'ANTERIOR (T-630.5i): '))):
    for i, (k, t) in enumerate(V): S.paste(rd(L + fol + '/' + k + '.png'), (i * 480, r * 672)); d.text((i * 480 + 8, r * 672 + 6), pre + t, fill=(255, 255, 255))
S.save('./art/source/3d/_previews/T-630/tiny_human_v3d_clothes3b_sheet.png'); print(S.size)
