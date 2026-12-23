# T-209.4 f5: busca R_CREST / variacion para que TODAS las crestas F4 midan 10-25 mm (solo numpy, no escribe el .blend)
import sys, json
src = open("./art/source/3d/characters/_scripts/orox_v3_fold_bake.py", encoding="utf-8").read()
head = src.split("# ------------------------------------------------------------ partes")[0]
head = head.replace("bpy.ops.wm.open_mainfile", "pass #").replace('exec(open("./tools/lib/blender/bake.py", encoding="utf-8").read())', "")
import bpy
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/orox_v3.blend")
args = sys.argv[sys.argv.index("--") + 1:]
RC, VA, VB, NS = [float(x) for x in args]
head = head.replace("R_CREST = 0.0098", "R_CREST = %f" % RC)
head = head.replace("0.8 + 0.4 * nz(P * 1.7 + 3.0)", "%f + %f * nz(P * 1.7 + 3.0)" % (VA, VB)).replace("0.004 * nz(P)", "%f * nz(P)" % NS)
exec(head)
res = {}
allr = []
for name, C, A, D, lam, amp in ZONES:
    ss = np.linspace(-0.13, 0.13, 521)
    Pp = C[None, :] + ss[:, None] * A[None, :] + 0.05 * D[None, :]
    Nn = np.tile(D, (len(ss), 1))
    hh = fold_field(Pp, Nn, [z for z in ZONES if z[0] == name])
    crest = [i for i in range(2, len(ss) - 2) if hh[i] > hh[i - 1] and hh[i] >= hh[i + 1] and hh[i] > 0.0025]
    rad = [1 / abs((hh[i + 1] - 2 * hh[i] + hh[i - 1]) / (ss[1] - ss[0]) ** 2) for i in crest]
    dep = [hh[a:b + 1].max() - hh[a:b + 1].min() for a, b in zip(crest[:-1], crest[1:])]
    res[name] = (len(crest), [round(r * 1000, 1) for r in rad], [round(d * 1000, 1) for d in dep]); allr += rad
print("TUNE", args, "min", round(min(allr) * 1000, 1), "max", round(max(allr) * 1000, 1), "n<10", sum(r < .01 for r in allr))
for k, v in res.items(): print(" ", k, v)
