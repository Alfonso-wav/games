# T-630.5b: deriva f1_assemble.py de c20_assemble.py (T-630.5c) con las rutas y texturas de v3c. Se ejecuta con python normal.
s = open("./art/source/3d/characters/_scripts/T-630.5c/c20_assemble.py", encoding="utf-8").read()
s = s.replace("tiny_human_v3b.blend", "tiny_human_v3c.blend").replace("tiny_human_v3b.glb", "tiny_human_v3c.glb")
s = s.replace("humano_lab/t5c/stage2.blend", "humano_lab/t5b/stageC.blend")
s = s.replace('new = TXD + "tiny_human_v3b_" + tag + "_" + suf + ".png"', 'new = TXD + ("tiny_human_v3c_" if tag == "clothes_c" else "tiny_human_v3b_") + tag + "_" + suf + ".png"')
a = s.index("bm_ = bpy.data.materials.new('v3_button_bone')"); b = s.index("ob = bpy.data.objects['outfit_button']")
s = s[:a] + "bm_ = bpy.data.materials['v3_button_bone']\n" + s[b:]
open("./art/source/3d/characters/_scripts/T-630.5b/f1_assemble.py", "w", encoding="utf-8").write(s)
# ---- parche de pesos del bajo del peto (el pliegue diagonal en pose era compresion de la piel entre pelvis y muslo)
s = open("./art/source/3d/characters/_scripts/T-630.5b/f1_assemble.py", encoding="utf-8").read()
fix = '''
def pinch(label):
    o = bpy.data.objects['outfit_peto_front']; rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); res = []
    for mode in ('REST', 'POSE'):
        rig.data.pose_position = mode
        if mode == 'POSE': ad.action = bpy.data.actions['relaxed_pose_outfit']; ad.action_slot = ad.action.slots[0]; sc.frame_set(1)
        bpy.context.view_layer.update(); eo = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = eo.to_mesh(); res.append(np.array([v.co[:] for v in me.vertices])); E = np.array([(e.vertices[0], e.vertices[1]) for e in me.edges]); eo.to_mesh_clear()
    lr = np.linalg.norm(res[0][E[:, 0]] - res[0][E[:, 1]], axis=1); lq = np.linalg.norm(res[1][E[:, 0]] - res[1][E[:, 1]], axis=1); r = lq / np.maximum(lr, 1e-9)
    print("PINCH", label, "compresion min %.2f, aristas <0.8: %d" % (r.min(), int((r < 0.8).sum())))
pinch("antes")
_o = bpy.data.objects['outfit_peto_front']; _bm = bmesh.new(); _bm.from_mesh(_o.data); _bm.verts.ensure_lookup_table(); _names = [g.name for g in _o.vertex_groups]
_W = np.zeros((len(_bm.verts), len(_names)))
for v in _o.data.vertices:
    for g in v.groups: _W[v.index, g.group] = g.weight
_zone = np.array([v.co.z / M < 58.0 for v in _o.data.vertices]); _nb = [[e.other_vert(v).index for e in v.link_edges] for v in _bm.verts]
for _it in range(14):
    _N = _W.copy()
    for i in np.nonzero(_zone)[0]: _N[i] = 0.5 * _W[i] + 0.5 * _W[_nb[i]].mean(0)
    _W = _N
_W = _W / np.maximum(_W.sum(1, keepdims=True), 1e-9)
for v in _o.data.vertices:
    for gi, g in enumerate(_o.vertex_groups):
        w = float(_W[v.index, gi])
        if w > 0.01: g.add([v.index], w, 'REPLACE')
        elif any(x.group == gi for x in v.groups): g.remove([v.index])
_bm.free(); pinch("despues")
'''
key = "rig.data.pose_position = 'REST'; bpy.context.view_layer.update()\nfor it in range(6):"
assert key in s; s = s.replace(key, fix + key)
open("./art/source/3d/characters/_scripts/T-630.5b/f1_assemble.py", "w", encoding="utf-8").write(s)
