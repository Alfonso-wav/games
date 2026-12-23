# T-630.6c2 d00: tabla de triangulos por malla (evaluada) desde el .blend guardado, con bloques del brief.
# blender -b --python d00_count.py -- <fichero.blend> [salida.json]
import sys, os, json
import bpy, bmesh
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
dg = bpy.context.evaluated_depsgraph_get()
rows = {}
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH': continue
    oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles()
    T = len(me.loop_triangles)
    oe.to_mesh_clear()
    sk = len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0
    mods = ",".join(m.type for m in o.modifiers)
    cols = ",".join(c.name for c in o.users_collection)
    rows[o.name] = T
    print("[T]", o.name.ljust(26), str(T).rjust(6), "verts", len(o.data.vertices), "vg", len(o.vertex_groups), "sk", sk, "mods", mods, "col", cols, "hide", o.hide_viewport, o.hide_render)
BLOCKS = {
    'cuerpo (piel) + ojos': ['TinyHuman_body'],
    'ojos': [n for n in rows if n.startswith('eye')],
    'pelo (aparte)': ['beard_strands', 'brow_strands', 'hair_cards'],
    'ropa 1-6': ['v4_coraza', 'v4_rodete', 'v4_mangas', 'outfit_trousers', 'outfit_boots', 'outfit_soles', 'v4_cana_botas', 'v4_rodilleras', 'v4_rodilleras_tiras', 'v4_ataduras_mangas', 'v4_pantalon_pliegues', 'v4_yugo'],
    'torno': ['equip_winch', 'equip_thread'],
    'geofono y cartuchos': ['v4_geofono', 'v4_geofono_membrana', 'v4_geofono_tubo', 'v4_geofono_oliva'],
    'correaje y hombrera': ['v4_cinturon', 'v4_diagonal', 'v4_hebilla', 'v4_hombrera', 'v4_hombrera_remaches', 'v4_parche', 'v4_grapas', 'v4_correa_muslo'],
}
used = set(); res = {}
for k, v in BLOCKS.items():
    res[k] = sum(rows.get(n, 0) for n in v)
    if k not in ('ojos',): used |= set(v)
    print("[B]", k.ljust(28), res[k])
rest = {n: t for n, t in rows.items() if n not in used and not n.startswith('eye')}
print("[B] sin asignar", rest)
sin_pelo = sum(t for n, t in rows.items() if n not in BLOCKS['pelo (aparte)'])
print("[B] TOTAL sin pelo (incluye ojos y todo lo demas)", sin_pelo, " TOTAL escena", sum(rows.values()))
if len(a) > 1:
    json.dump({'por_malla': rows, 'bloques': res, 'sin_pelo': sin_pelo}, open(a[1], 'w'), indent=1)
