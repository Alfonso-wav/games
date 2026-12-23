# T-630.6c14 px14: en los dos perfiles de la hoja, marca en magenta el fondo encerrado por la figura (no conectado con el borde) y saca un recorte ampliado.
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert('RGB'); H0 = 1100
for name, x0 in (('pp_r', 0), ('pp_l', 760)):
    c = im.crop((x0, H0, x0 + 760, 2200)); W, H = c.size; bg = c.getpixel((4, 4)); px = c.load()
    is_bg = [[max(abs(a - b) for a, b in zip(px[x, y], bg)) <= 5 for x in range(W)] for y in range(H)]
    seen = [[False] * W for _ in range(H)]; out = []
    for sy in range(H):
        for sx in range(W):
            if not is_bg[sy][sx] or seen[sy][sx]: continue
            st = [(sx, sy)]; seen[sy][sx] = True; pts = []; edge = False
            while st:
                x, y = st.pop(); pts.append((x, y))
                if x in (0, W - 1) or y in (0, H - 1): edge = True
                for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= u < W and 0 <= v < H and is_bg[v][u] and not seen[v][u]: seen[v][u] = True; st.append((u, v))
            if not edge: out.append(pts)
    print(name, 'fondo', bg, 'islas de fondo encerradas', len(out))
    for p in sorted(out, key=len, reverse=True)[:12]:
        xs = [q[0] for q in p]; ys = [q[1] for q in p]; print('  px', len(p), 'x', min(xs), max(xs), 'y', min(ys), max(ys))
    for p in out:
        for q in p: px[q] = (255, 0, 255)
    b = (60, 280, 440, 860) if name == 'pp_r' else (320, 280, 700, 860); c.crop(b).resize((760, 1160), Image.LANCZOS).save(sys.argv[2] + name + '.png')
a, b = (Image.open(sys.argv[2] + n + '.png') for n in ('pp_r', 'pp_l')); s = Image.new('RGB', (1530, 1160), (255, 255, 0)); s.paste(a, (0, 0)); s.paste(b, (770, 0)); s.save(sys.argv[2] + 'gap.png')
