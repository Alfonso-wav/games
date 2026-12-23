import re
s = open('rlib.py', encoding='utf-8').read()
a = s.index('def fit_ring')
b = s.index('def loop_band')
new_fit = '''def fit_ring(tree, c, axis, off, n=24, r0=40.0):
    """Radios por rayos de fuera hacia dentro (superficie mas externa). devuelve [(punto, dir)]."""
    axis, dirs = circ_dirs(axis, n)
    out = []; last = None
    for d in dirs:
        dist, pt = ray(tree, Vector(c) + d * r0, -d, r0 + 20)
        rho = (r0 - dist) if dist is not None else (last if last is not None else 4.0)
        last = rho
        out.append((Vector(c) + d * (rho + off), d))
    return out


def ray_n(tree, o, d, maxd=1e9):
    r = tree.ray_cast(Vector(o) * MM, Vector(d).normalized(), maxd * MM)
    if r[0] is None:
        return None, None, None
    return r[3] / MM, r[0] / MM, r[1]


'''
s = s[:a] + new_fit + s[b:]
s = s.replace('def loop_band(bm, tree, c, axis, off, r, n=24, seg=6, ellip=1.0):', 'def loop_band(bm, tree, c, axis, off, r, n=24, seg=6, ellip=1.0, r0=40.0):')
s = s.replace('P = fit_ring(tree, c, axis, off, n)\n    rings = []', 'P = fit_ring(tree, c, axis, off, n, r0)\n    rings = []')
# stack_fit con cfun
a = s.index('def stack_fit'); b = s.index('def push_out')
new_stack = '''def stack_fit(bm, tree, cfun, zs, offs, thick=0.8, n=24, r0=40.0):
    """Tubo hueco que sigue una superficie: anillos a alturas zs con holgura offs[i]; cfun(z) da el centro."""
    outer = []; inner = []
    for z, of in zip(zs, offs):
        c = Vector(cfun(z)); c.z = z
        P = fit_ring(tree, c, (0, 0, 1), of, n, r0)
        outer.append([bm.verts.new(p) for p, d in P])
        inner.append([bm.verts.new(p - d * thick) for p, d in P])
    for ring_set in (outer, inner):
        for i in range(len(zs) - 1):
            for k in range(n):
                k2 = (k + 1) % n
                bm.faces.new((ring_set[i][k], ring_set[i][k2], ring_set[i + 1][k2], ring_set[i + 1][k]))
    for ring in (0, -1):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((outer[ring][k], outer[ring][k2], inner[ring][k2], inner[ring][k]))
    return outer


'''
s = s[:a] + new_stack + s[b:]
open('rlib.py', 'w', encoding='utf-8').write(s)
print("ok")
