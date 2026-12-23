# T-630.5i: hoja de contacto clothes3: fila 1-2 vistas nuevas, fila 3 las mismas vistas de clothes2 (T-630.5g). Uso: python -I i13_sheet.py
from PIL import Image, ImageDraw
L = 'C:/Users/usuario/humano_lab/t5i/'; G = 'C:/Users/usuario/humano_lab/t5g/rf/'
rd = lambda p: Image.open(p).convert('RGB').resize((480, 672))
row1 = [(L + 'rf3/%s.png' % k, t) for k, t in (('front', 'frente'), ('front3', '3/4'), ('side', 'perfil'), ('back', 'espalda'), ('chest', 'pecho'))]
row2 = [(L + 'rf3/%s.png' % k, t) for k, t in (('sleeveL', 'manga izq'), ('kneeL', 'rodilla izq'), ('legs', 'botas'), ('winch', 'winch'), ('winchB', 'winch esquina'))]
row3 = [(G + 'chest.png', 'clothes2: pecho'), (L + 'r1/sleeveL.png', 'clothes2: manga izq'), (L + 'r1/kneeL.png', 'clothes2: rodilla izq'), (G + 'legs.png', 'clothes2: botas'), (L + 'r0t/winchB.png', 'clothes2: winch esquina')]
S = Image.new('RGB', (480 * 5, 672 * 3), (20, 20, 20)); d = ImageDraw.Draw(S)
for r, row in enumerate((row1, row2, row3)):
    for i, (p, t) in enumerate(row): S.paste(rd(p), (i * 480, r * 672)); d.text((i * 480 + 8, r * 672 + 6), ('clothes3 (T-630.5i): ' if r < 2 else '') + t, fill=(255, 255, 255))
S.save('./art/source/3d/_previews/T-630/tiny_human_v3d_clothes3_sheet.png'); print(S.size)
