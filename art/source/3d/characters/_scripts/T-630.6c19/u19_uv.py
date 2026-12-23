# T-630.6c19 u19: UVs de todas las mallas visibles en tres cubos de atlas: B (tela y cuero), C (metal y equipo), N (sin imagen: vidrio, llama, parpados).
# La piel (cuerpo, slot 0), ojos y pelo conservan sus UV y texturas. El cuerpo recibe UV_cloth para su slot de tela (288 caras).
# Mismo UV space para B y C: son imagenes distintas, no se pisan. Reentrante: reescribe siempre 'UVMap' (o 'UV_cloth' en el cuerpo).
# blender -b --python u18_uv.py -- <v6.blend>
import sys, math, bpy, bmesh
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
B = {'c2_cuero', 'c2_lana', 'c2_lona', 'c7_fieltro', 'v4_tela_paraguas', 'c2_goma', 'v4_goma', 'c17_puntada', 'c18_remiendo', 'v4_lino', 'c2_membrana', 'drill_madera'}
C = {'c2_acero', 'c2_laton', 'c3_laton_torno', 'v5_laton_roce', 'drill_acero', 'drill_filo', 'drill_laton', 'drill_barro', 'c7_cal', 'c7_carburo', 'c7_reflector'}
SKIP = {'beard_strands', 'brow_strands', 'hair_cards', 'hair_cards_full', 'eye_L', 'eye_R'}
BOOST = {'c7_casco_cupula': 1.5, 'c7_casco_rosca': 1.5, 'c7_casco_contacto': 1.5, 'c7_casco_forro': 1.35, 'c7_barbuquejo': 1.35, 'c7_banda_nuca': 1.2, 'c7_lampara_horquilla': 1.4, 'c7_lampara_reflector': 1.4, 'c7_lampara_rueda': 1.4}
def mname(o, f):
    if 'c18_orig_mats' in o:    # v6+: los slots ya llevan los materiales de atlas; los de origen estan guardados
        on = o['c18_orig_mats']; return on[f.material_index] if f.material_index < len(on) else None
    s = o.material_slots[f.material_index] if f.material_index < len(o.material_slots) else None
    return s.material.name if s and s.material else None
def grp(o, f):
    if o.name == 'TinyHuman_body': return 'B' if mname(o, f) == 'v4_tela_paraguas' else None
    m = mname(o, f); return 'B' if m in B else 'C' if m in C else 'N'
objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in SKIP and not o.hide_render and o.visible_get()]
bpy.context.scene.tool_settings.use_uv_select_sync = True
for o in objs:
    nm = 'UV_cloth' if o.name == 'TinyHuman_body' else 'UVMap'
    if nm not in o.data.uv_layers: o.data.uv_layers.new(name=nm)
    o.data.uv_layers.active = o.data.uv_layers[nm]
def objmode():
    if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
for G in ('B', 'C', 'N'):
    objmode(); bpy.ops.object.select_all(action='DESELECT')
    sel = [o for o in objs if any(grp(o, p) == G for p in o.data.polygons)]
    for o in sel: o.select_set(True)
    bpy.context.view_layer.objects.active = sel[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT')
    for o in sel:
        bm = bmesh.from_edit_mesh(o.data); bm.faces.ensure_lookup_table()
        for f in bm.faces: f.select_set(grp(o, o.data.polygons[f.index]) == G)
        bm.select_flush_mode(); bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, scale_to_bounds=False)
    # c19: rodete y espiral se pliegan sobre si mismos con 66 grados (solapes): segunda pasada solo en ellos con isla mas pequena
    FINE = {'v4_rodete': 28, 'carburo_drill_spiral': 28}
    fsel = [o for o in sel if o.name in FINE]
    if fsel:
        for o in sel:
            bm = bmesh.from_edit_mesh(o.data); bm.faces.ensure_lookup_table()
            for f in bm.faces: f.select_set(o.name in FINE and grp(o, o.data.polygons[f.index]) == G)
            bm.select_flush_mode(); bmesh.update_edit_mesh(o.data)
        bpy.ops.uv.smart_project(angle_limit=math.radians(28), island_margin=0.0, scale_to_bounds=False)
        for o in sel:
            bm = bmesh.from_edit_mesh(o.data); bm.faces.ensure_lookup_table()
            for f in bm.faces: f.select_set(grp(o, o.data.polygons[f.index]) == G)
            bm.select_flush_mode(); bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.average_islands_scale()
    for o in sel:
        k = BOOST.get(o.name, 1.0)
        if k == 1.0: continue
        bm = bmesh.from_edit_mesh(o.data); uvl = bm.loops.layers.uv.active; fs = [f for f in bm.faces if f.select]
        if not fs: continue
        us = [l[uvl].uv.copy() for f in fs for l in f.loops]; c = sum(us, Vector((0, 0))) / len(us)
        for f in fs:
            for l in f.loops: l[uvl].uv = c + (l[uvl].uv - c) * k
        bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.pack_islands(rotate=True, margin=0.0025)
    objmode(); print('[U] grupo', G, 'objetos', len(sel))
for o in objs:      # el cuerpo vuelve a UVMap como capa activa (piel)
    if o.name == 'TinyHuman_body': o.data.uv_layers.active = o.data.uv_layers['UVMap']
# densidad: px/mm a 2048 por objeto y grupo
import statistics
for G in ('B', 'C', 'N'):
    rows = []
    for o in objs:
        me = o.data; uvl = me.uv_layers['UV_cloth' if o.name == 'TinyHuman_body' else 'UVMap']; ua = 0.0; a3 = 0.0
        for p in me.polygons:
            if grp(o, p) != G: continue
            uv = [uvl.data[l].uv for l in p.loop_indices]; ua += abs(sum(uv[i].x * uv[(i + 1) % len(uv)].y - uv[(i + 1) % len(uv)].x * uv[i].y for i in range(len(uv)))) / 2; a3 += p.area
        if a3 > 0 and ua > 0: rows.append((math.sqrt(ua / (a3 * 1e6)) * 2048, o.name, ua))
    if rows:
        d = sorted(r[0] for r in rows); print('[D] grupo %s px/mm en 2048: min %.1f mediana %.1f max %.1f; uv cubierto %.2f' % (G, d[0], d[len(d) // 2], d[-1], sum(r[2] for r in rows)))
        print('[D]   ', ', '.join('%s %.1f' % (r[1], r[0]) for r in sorted(rows) if r[1] in BOOST or r[1] in ('c7_gasogeno', 'c17_guantes', 'outfit_boots', 'TinyHuman_body', 'v4_mangas', 'outfit_trousers')))
bpy.ops.wm.save_mainfile(); print('[DONE] UV guardadas')
