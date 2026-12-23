"""Hoja de contacto del paseo (T-628.5b): filas = carpetas de PNG (v1, v2...), columnas = segundos.
uso: python -I tools/rtx/walk_sheet.py salida.png seg1,seg2,... etiqueta=carpeta [etiqueta=carpeta ...]
Con una sola carpeta, rejilla de 3 columnas; con varias, una fila por carpeta y columnas = segundos (parejas v1|v2 apiladas por segundo con "pairs=1" en el entorno).
Cada carpeta tiene 00000000.png... (n = seg*30); si falta el fotograma se deja hueco."""
import os, sys
from PIL import Image, ImageDraw

def main():
    out, secs = sys.argv[1], [float(s) for s in sys.argv[2].split(",")]
    rows = [a.split("=", 1) for a in sys.argv[3:]]
    w, h = 384, 216
    if os.environ.get("PAIRS") == "1":
        # una celda por segundo: v1 arriba, v2 debajo; 3 segundos por fila
        per = 3
        nrow = (len(secs) + per - 1) // per
        cell_h = len(rows) * (h + 14)
        sheet = Image.new("RGB", (per * w, nrow * cell_h), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for c, s in enumerate(secs):
            for r, (lab, folder) in enumerate(rows):
                x, y = (c % per) * w, (c // per) * cell_h + r * (h + 14)
                d.text((x + 3, y + 1), "%s %.1fs" % (lab, s), fill=(255, 255, 255))
                p = os.path.join(folder, "%08d.png" % int(round(s * 30)))
                if os.path.exists(p):
                    sheet.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, y + 14))
        sheet.save(out)
        return
    sheet = Image.new("RGB", (len(secs) * w, len(rows) * (h + 14)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for r, (lab, folder) in enumerate(rows):
        for c, s in enumerate(secs):
            p = os.path.join(folder, "%08d.png" % int(round(s * 30)))
            x, y = c * w, r * (h + 14)
            d.text((x + 3, y + 1), "%s %.1fs" % (lab, s), fill=(255, 255, 255))
            if os.path.exists(p):
                sheet.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x, y + 14))
    sheet.save(out)

main()
