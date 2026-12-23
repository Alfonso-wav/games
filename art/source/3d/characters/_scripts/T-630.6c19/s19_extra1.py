# T-630.6c19 s19: entorno para que el metal tenga algo que reflejar (tarjetas emisivas invisibles a la camara) y contraluz frio tenue para el panel oscuro.
CARDS = []
def _card(name, loc, size, col, strength, aim=(0, 0, .06)):
    bm_ = bmesh.new(); hx, hy = size; vs_ = [bm_.verts.new((sx * hx / 2, sy * hy / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm_.faces.new(vs_)
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free()
    m_ = bpy.data.materials.new(name); m_.use_nodes = True; nt_ = m_.node_tree; nt_.nodes.clear(); out_ = nt_.nodes.new('ShaderNodeOutputMaterial'); em_ = nt_.nodes.new('ShaderNodeEmission')
    em_.inputs['Color'].default_value = (col[0], col[1], col[2], 1); em_.inputs['Strength'].default_value = strength; nt_.links.new(em_.outputs[0], out_.inputs[0])
    me_.materials.append(m_); o_ = bpy.data.objects.new(name, me_); sc.collection.objects.link(o_); o_.location = loc
    o_.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('Z', 'Y').to_euler(); o_.visible_camera = False; o_.visible_shadow = False; CARDS.append(o_); return o_
_card('c19_card_top', (.10, -.18, .30), (.25, .25), (1.0, .82, .60), 9.0)        # softbox calido arriba delante
_card('c19_card_warm_l', (.26, -.20, .06), (.05, .25), (1.0, .78, .55), 14.0)     # tira calida a la izquierda del personaje
_card('c19_card_cool_r', (-.28, .12, .10), (.06, .30), (.55, .72, 1.0), 14.0)     # tira fria detras a la derecha
_card('c19_flag_floor', (0, 0, -.02), (.7, .7), (0, 0, 0), 0.0)                   # banderas negras: suelo y lado derecho
_card('c19_flag_right', (-.32, -.05, .08), (.25, .3), (0, 0, 0), 0.0)
for _sx in (1, -1):
    rl_ = bpy.data.lights.new('c19_rim%d' % _sx, 'AREA'); rl_.energy = float(os.environ.get('C19_RIM', '0.07')); rl_.color = (.55, .70, 1.0); rl_.size = .08
    ro_ = bpy.data.objects.new('c19_rim%d' % _sx, rl_); sc.collection.objects.link(ro_); ro_.location = (_sx * .13, .14, .12); ro_.rotation_euler = (Vector((0, 0, .07)) - ro_.location).to_track_quat('-Z', 'Y').to_euler(); DARK.append(ro_); ro_.hide_render = True
