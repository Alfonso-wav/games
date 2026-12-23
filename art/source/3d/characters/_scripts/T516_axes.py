# T-516: solo lectura. Ejes locales de huesos en espacio armature y pesos Tento_game por hueso de cabeza.
import bpy
arm = bpy.data.objects['Tento_rig']
for n in ['Hips','Neck','Head','snout','whisker_L','whisker_R']:
    b = arm.data.bones[n]; m = b.matrix_local
    f = lambda v: tuple(round(x,2) for x in v)
    print(n, 'tail', f(b.tail_local), 'X->', f(m.col[0][:3]), 'Y->', f(m.col[1][:3]), 'Z->', f(m.col[2][:3]))
ob = bpy.data.objects['Tento_game']
vg = {g.index: g.name for g in ob.vertex_groups}
import collections
dom = collections.Counter(); tot = 0; ninf = collections.Counter()
for v in ob.data.vertices:
    gs = [(g.weight, vg[g.group]) for g in v.groups if g.weight > 0.001 and vg[g.group] in arm.data.bones]
    if not gs: continue
    tot += 1; ninf[len(gs)] += 1
    dom[max(gs)[1]] += 1
print('Tento_game verts with bone weights', tot, 'dominant:', dom.most_common(8), 'n_influences', dict(ninf))
# vertices of the head fur region: cuantos tienen Head+Neck mezclados
mix = sum(1 for v in ob.data.vertices if {vg[g.group] for g in v.groups if g.weight>0.05} >= {'Head','Neck'})
print('verts Head+Neck mezclados >0.05:', mix)
mix2 = sum(1 for v in ob.data.vertices if {vg[g.group] for g in v.groups if g.weight>0.05} >= {'Head','snout'})
print('verts Head+snout mezclados >0.05:', mix2)
