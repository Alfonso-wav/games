"""T-625.1: mide en un GLB el salto de la punta del baston (vertice de Tento_stick mas lejos de RightHand en reposo)
entre muestras a 60 fps de la accion flag_throw (interpolacion lineal del glb). Solo lectura.
blender -b --python este.py -- <a.glb> [<b.glb> ...]"""
import bpy, sys, json
args = sys.argv[sys.argv.index("--") + 1:]
for path in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    act = next(a for a in bpy.data.actions if a.name.startswith("flag_throw"))
    arm.animation_data_create(); arm.animation_data.action = act
    try: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
    st = next(o for o in bpy.data.objects if o.name.startswith("Tento_stick") and o.type == "MESH")
    hb = next(b for b in arm.pose.bones if b.name.startswith("RightHand"))
    sc.frame_set(0); bpy.context.view_layer.update()
    hand = arm.matrix_world @ hb.head
    me = st.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    idx = max(range(len(me.vertices)), key=lambda i: ((st.matrix_world @ me.vertices[i].co) - hand).length)
    pts = []
    for k in range(0, 31):
        sc.frame_set(k // 2, subframe=(k % 2) / 2); bpy.context.view_layer.update()
        e = st.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh()
        pts.append(e.matrix_world @ m.vertices[idx].co.copy()); e.to_mesh_clear()
    j = [(pts[i + 1] - pts[i]).length for i in range(30)]
    print("GLBTIP", path.split("/")[-1], "max", round(max(j), 3), "at_frame", j.index(max(j)) / 2, "jumps", [round(x, 2) for x in j])
