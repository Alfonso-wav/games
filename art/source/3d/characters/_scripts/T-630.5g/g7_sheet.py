# T-630.5g: hoja de contacto clothes2 (10 vistas) + fila de comparacion con v3d_clothes (pecho, manga, rodilla, bota). Uso: python -I g7_sheet.py
from PIL import Image, ImageDraw
n = ['front', 'front3', 'side', 'back', 'shRf', 'shRb', 'chest', 'sleeve', 'knee', 'legs']
new = [Image.open('C:/Users/usuario/humano_lab/t5g/rf/%s.png' % k).convert('RGB').resize((480, 672)) for k in n]
old = [Image.open('C:/Users/usuario/humano_lab/t5d/r2/%s.png' % k).convert('RGB').resize((480, 672)) for k in ('chest', 'sleeve', 'knee', 'legs')]
S = Image.new('RGB', (480 * 5, 672 * 3), (20, 20, 20))
for i, im in enumerate(new): S.paste(im, ((i % 5) * 480, (i // 5) * 672))
d = ImageDraw.Draw(S)
for i, im in enumerate(old): S.paste(im, (i * 480, 1344)); d.text((i * 480 + 8, 1350), 'v3d_clothes (antes): ' + ('pecho', 'manga', 'rodilla', 'bota')[i], fill=(255, 255, 255))
d.text((4 * 480 + 8, 1350), 'fila 1-2: clothes2 (T-630.5g)', fill=(255, 255, 255))
S.save('./art/source/3d/_previews/T-630/tiny_human_v3d_clothes2_sheet.png')
