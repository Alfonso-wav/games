# T-630.6c6 i04: hebilla contra cinturon: holgura por vertice (positivo = por fuera) y caja, en REST y POSE. Vecindario del pico de la mano.
# blender -b --python i04_buckle.py -- <blend>
import sys
sys.argv = sys.argv[:sys.argv.index('--') + 2]
exec(open("./art/source/3d/characters/_scripts/T-630.6c6/i01_diag.py", encoding='utf-8').read().split("cz = ob('v4_coraza'); print")[0])
for pz in ('REST', 'POSE'):
    pose(pz); T, _ = bvh_of([ob('v4_cinturon')]); P = world(ob('v4_hebilla')); L = []
    for p in P:
        d = Vector((p.x, p.y - .3, 0)).normalized(); h, _ = ray(T, p + d * 6, -d, 14)
        L.append(None if h is None else round(h - 6, 2))
    v = [x for x in L if x is not None]; print('[U]', pz, len(P), 'verts, holgura min', min(v), 'max', max(v), 'hundidos', sum(x < 0 for x in v), 'fuera del cinturon', L.count(None), 'caja', f1([min(p[i] for p in P) for i in range(3)]), f1([max(p[i] for p in P) for i in range(3)]))
    print('[U] por verts z', ' '.join('%.1f/%.1f/%.1f:%s' % (p.x, p.y, p.z, x) for p, x in list(zip(P, L))[::3]))
