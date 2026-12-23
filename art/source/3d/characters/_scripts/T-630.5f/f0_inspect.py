# T-630.5f f0: inspecciona un blend: objetos, materiales, texturas (cargan?), huesos, reposo. Uso: blender -b --python f0_inspect.py -- <blend> <salida.json>
import bpy, sys, os, json
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
out = {}
rig = bpy.data.objects['TinyHuman_body.rig']; body = bpy.data.objects['TinyHuman_body']
out['bones'] = {b.name: [list(map(lambda x: round(x, 6), b.head_local)), list(map(lambda x: round(x, 6), b.tail_local)), round(b.roll if hasattr(b,'roll') else 0, 5)] for b in rig.data.bones}
out['rig_loc'] = list(rig.location); out['rig_scale'] = list(rig.scale); out['rig_rot'] = list(rig.rotation_euler)
out['body_loc'] = list(body.location); out['body_scale'] = list(body.scale); out['body_parent'] = body.parent.name if body.parent else None
out['pose_position'] = rig.data.pose_position
out['pose_bones_nonrest'] = [pb.name for pb in rig.pose.bones if any(abs(x) > 1e-6 for x in pb.location) or abs(pb.rotation_quaternion[0]-1) > 1e-6 or any(abs(x) > 1e-6 for x in pb.rotation_quaternion[1:]) or any(abs(x-1) > 1e-6 for x in pb.scale)]
out['actions'] = [a_.name for a_ in bpy.data.actions]
out['active_action'] = rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None
out['objs'] = {}
tr = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
for o in bpy.data.objects:
    d = {'type': o.type, 'parent': o.parent.name if o.parent else None, 'hide_render': o.hide_render, 'hide_viewport': o.hide_viewport}
    if o.type == 'MESH':
        d['tris'] = tr(o); d['mats'] = [s.material.name if s.material else None for s in o.material_slots]
        d['mods'] = [(m.type, m.name) for m in o.modifiers]; d['vg'] = len(o.vertex_groups); d['uv'] = [u.name for u in o.data.uv_layers]
        d['loc'] = [round(x, 5) for x in o.location]; d['scale'] = [round(x, 4) for x in o.scale]
        d['dim_mm'] = [round(x * 1000, 2) for x in o.dimensions]
    out['objs'][o.name] = d
out['mats'] = {}
for m in bpy.data.materials:
    if not m.use_nodes: continue
    imgs = []
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            im = n.image; ok = True
            try:
                px = im.pixels[:16]; mean = None
            except Exception as e: ok = False
            imgs.append([os.path.basename(im.filepath), list(im.size), im.colorspace_settings.name, im.source, bool(im.packed_file), os.path.exists(bpy.path.abspath(im.filepath)), n.label or n.name])
    pr = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    extra = {}
    if pr:
        for k in ('Subsurface Weight', 'Subsurface Scale', 'Roughness', 'Metallic', 'Alpha'):
            if k in pr.inputs: extra[k] = round(pr.inputs[k].default_value, 4)
    out['mats'][m.name] = {'imgs': imgs, 'bl': getattr(m, 'blend_method', None), 'users': m.users, 'pr': extra, 'dither': getattr(m, 'surface_render_method', None)}
json.dump(out, open(a[1], 'w'), indent=1)
print("OK", len(out['bones']), "huesos", out['actions'])
