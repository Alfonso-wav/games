s = open('b10_common.py', encoding='utf-8').read()
a = s.index("# ---- hombrera derecha ----")
b = s.index("out = os.path.join")
new = '''# ---- hombrera derecha ----
T_SH, _ = bvh_of([ob('TinyHuman_body'), coraza, mangas])
def sh_hit(x):
    return ray_n(T_SH, Vector((x, 0.8, 115)), Vector((0, 0, -1)), 60)[1]
p1, p2 = sh_hit(-3.0), sh_hit(-11.5)
print("[C] hombro derecho", p1, p2)
ax = (p2 - p1).normalized()
yv = Vector((0, 1, 0))
n = ax.cross(yv).normalized()
if n.z < 0: n = -n
fr = frame_from(n, (0, -1, 0))
ctr = (p1 + p2) * 0.5 + n * 0.9 + Vector((0, 0, 0))
bm = bmesh.new()
box(bm, ctr, (14, 11, 1.5), fr)
new_obj('v4_hombrera', bm, Mx['leather'], C_COM, smooth=False)

'''
s = s[:a] + new + s[b:]
open('b10_common.py', 'w', encoding='utf-8').write(s)
