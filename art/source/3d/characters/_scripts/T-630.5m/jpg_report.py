"""Dimensiones, submuestreo de croma y estimacion de calidad de los JPEG extraidos. python -I jpg_report.py carpeta"""
import sys, glob, os, struct
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.jpg")) + glob.glob(os.path.join(sys.argv[1], "*.png"))):
    d = open(f, "rb").read()
    if f.endswith(".png"):
        w, h = struct.unpack(">II", d[16:24]); print(os.path.basename(f)[-34:], w, h, "png ct", d[25], "bits", d[24]); continue
    i = 2; sof = None; q0 = None
    while i < len(d):
        if d[i] != 0xFF: break
        m = d[i + 1]; l = struct.unpack(">H", d[i + 2:i + 4])[0]
        if m == 0xDB and q0 is None: q0 = list(d[i + 5:i + 5 + 64])
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", d[i + 5:i + 9]); nc = d[i + 9]
            sf = [(d[i + 10 + 3 * k], hex(d[i + 11 + 3 * k])) for k in range(nc)]
            sof = (w, h, nc, sf, "prog" if m == 0xC2 else "base")
        if m == 0xDA: break
        i += 2 + l
    print(os.path.basename(f)[-34:], sof[0], sof[1], "comp", sof[2], sof[3], sof[4], "q[0:4]", q0[:4], "bytes", len(d))
