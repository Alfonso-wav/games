# T-630.6c20 w20: pesos de skin de todas las mallas con modificador Armature (hijas o sueltas): sin peso, suma != 1, >4 influencias, grupos sin hueso.
# Con 'fix': recorta a 4 influencias, normaliza a 1 y guarda. Los vertices sin peso se listan (no se inventan).
# blender -b --python w20_weights.py -- <v8.blend> [fix]
import sys, bpy
a = sys.argv[sys.argv.index('--') + 1:]; SRC = a[0]; FIX = len(a) > 1 and a[1] == 'fix'
bpy.ops.wm.open_mainfile(filepath=SRC)
rig = bpy.data.objects['TinyHuman_body.rig']; deform = {b.name for b in rig.data.bones if b.use_deform}
print('[W] huesos', len(rig.data.bones), 'deform', len(deform))
tot = dict(verts=0, nowt=0, sumbad=0, gt4=0, orphan=0, meshes=0); fixed = 0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH' or not any(m.type == 'ARMATURE' and m.object == rig for m in o.modifiers): continue
    names = {g.index: g.name for g in o.vertex_groups}; me = o.data; nowt = sumbad = gt4 = 0; orphan = {g.name for g in o.vertex_groups if g.name not in deform}
    tot['meshes'] += 1; tot['verts'] += len(me.vertices)
    for v in me.vertices:
        ws = [(g.group, g.weight) for g in v.groups if names[g.group] in deform and g.weight > 1e-4]
        s = sum(w for _, w in ws)
        if not ws: nowt += 1; continue
        bad = abs(s - 1) > .01; many = len(ws) > 4
        sumbad += bad; gt4 += many
        if FIX and (bad or many):
            keep = sorted(ws, key=lambda t: -t[1])[:4]; s2 = sum(w for _, w in keep)
            for g in v.groups:
                if names[g.group] in deform and g.weight > 1e-4 and g.group not in {k for k, _ in keep}: o.vertex_groups[g.group].remove([v.index])
            for gi, w in keep: o.vertex_groups[gi].add([v.index], w / s2, 'REPLACE')
            fixed += 1
    tot['nowt'] += nowt; tot['sumbad'] += sumbad; tot['gt4'] += gt4; tot['orphan'] += len(orphan)
    if nowt or sumbad or gt4 or orphan: print('[W] %-28s verts %5d sinpeso %4d suma!=1 %4d >4 %4d gruposSinHueso %s' % (o.name, len(me.vertices), nowt, sumbad, gt4, sorted(orphan)[:4]))
print('[W] TOTAL', tot, 'reparados', fixed)
if FIX: bpy.ops.wm.save_mainfile(); print('[DONE] guardado')
