# T-630.4 fase 6: Action relaxed_pose_outfit (mano izquierda en la manivela), comprobaciones (metal %, siluetas), guarda v2.blend y exporta el glb.
import bpy, math, os, re, json, numpy as np
from mathutils import Vector, Matrix, Quaternion
M = 0.001; W = "C:/Users/usuario/humano_lab/t4/"; OUTB = "./art/source/3d/characters/tiny_human_v2.blend"
GLB = "./art/source/3d/characters/_export/tiny_human_v2.glb"
bpy.ops.wm.open_mainfile(filepath=W + "t4_c.blend")
sc = bpy.context.scene; rig = bpy.data.objects['TinyHuman_body.rig']; body = bpy.data.objects['TinyHuman_body']
ad = rig.animation_data or rig.animation_data_create()
for n_ in ('upperarm_l', 'lowerarm_l', 'hand_l', 'upperarm_r', 'lowerarm_r', 'hand_r'): rig.pose.bones[n_].rotation_mode = 'QUATERNION'
base = bpy.data.actions['relaxed_pose']; print("acciones", [a.name for a in bpy.data.actions], "slots", [s.name_display for s in base.slots], "ad.action", ad.action.name if ad.action else None)
for a in bpy.data.actions: a.use_fake_user = True
new = base.copy(); new.name = 'relaxed_pose_outfit'; new.use_fake_user = True
ad.action = base; ad.action_slot = base.slots[0]; sc.frame_set(1); bpy.context.view_layer.update(); H0 = rig.pose.bones['hand_l'].head.copy(); print('hand_l base antes (mm)', [round(c / M, 2) for c in H0]); ad.action = new
try: ad.action_slot = new.slots[0]
except Exception as e: print("slot", e)
sc.frame_start = 1; sc.frame_end = 2; sc.frame_set(1); bpy.context.view_layer.update()
P = rig.pose.bones
print("modos rot:", {n: P[n].rotation_mode for n in ('upperarm_l', 'lowerarm_l', 'hand_l', 'index_01_l', 'index_01_r') if n in P})
# ---- asa de la manivela
wv = [rig.matrix_world.inverted() @ bpy.data.objects['equip_winch'].matrix_world @ v.co for v in bpy.data.objects['equip_winch'].data.vertices]
top = [v for v in wv if v.z > 51.2 * M]; H = sum(top, Vector()) / len(top); print("asa (mm)", [round(c / M, 2) for c in H], "n", len(top), "bbox z max", round(max(v.z for v in wv) / M, 2))
ua, la, ha = P['upperarm_l'], P['lowerarm_l'], P['hand_l']
S = ua.head.copy(); L1 = (la.bone.head_local - ua.bone.head_local).length; L2 = (ha.bone.head_local - la.bone.head_local).length
T = H + Vector((0.4, -0.6, 3.6)) * M
d = (T - S).length; d = min(max(d, abs(L1 - L2) + 1e-4), (L1 + L2) * 0.995); dr = (T - S).normalized(); T = S + dr * d
a_ = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h_ = math.sqrt(max(L1 * L1 - a_ * a_, 0)); pole = Vector((1, 0.45, 0)); perp = (pole - dr * pole.dot(dr)).normalized(); E = S + dr * a_ + perp * h_
def aim(pb, dv):
    cur = (pb.tail - pb.head).normalized(); q = cur.rotation_difference(dv.normalized()); hh = pb.head.copy()
    pb.matrix = Matrix.Translation(hh) @ q.to_matrix().to_4x4() @ Matrix.Translation(-hh) @ pb.matrix; bpy.context.view_layer.update()
aim(ua, E - S); aim(la, T - E); aim(ha, H - T + Vector((0, 0, 0)))
# dedos: se cierran alrededor de la asa (los angulos del Action base, multiplicados)
fing = [pb for pb in P if pb.name.endswith('_l') and re.match(r'(thumb|index|middle|ring|pinky)_0[1-3]_l', pb.name)]
for pb in fing:
    pb.rotation_mode = 'QUATERNION'; ex = pb.rotation_quaternion.to_euler('XYZ').x; k = 3.4 if not pb.name.startswith('thumb') else 2.6
    pb.rotation_quaternion = Quaternion((1, 0, 0), ex * k)
bpy.context.view_layer.update()
for fr in (1, 2):
    for pb in [ua, la, ha] + fing: pb.keyframe_insert('rotation_quaternion', frame=fr)
sc.frame_set(1); bpy.context.view_layer.update()
print("muneca-asa", round((ha.head - H).length / M, 2), "mm | codo-brazo", round((la.head - S).length / M, 2), "L1", round(L1 / M, 2), "L2", round(L2 / M, 2))
tips = {pb.name: round((pb.tail - H).length / M, 2) for pb in fing if pb.name.endswith('03_l')}; print("puntas dedos a asa (mm)", tips)
# ---- tris
tr = lambda os_: sum(len(p.vertices) - 2 for o in os_ for p in o.data.polygons)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
grp = lambda pre: [o for o in meshes if o.name.startswith(pre)]
print("TRIS cuerpo", tr([body]), "ropa", tr(grp('outfit_')), "equipo", tr(grp('equip_')), "pelo", tr([o for o in meshes if o.name in ('hair_cards', 'beard_cards', 'brow_cards')]), "huesos", len(rig.data.bones))
# ---- anchura de hombros en REST (v0b), z 78-84
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
xs = [v.co.x / M for v in body.data.vertices if 78 <= v.co.z / M <= 84]; print("hombros REST z78-84: ancho", round(max(xs) - min(xs), 2), "mm")
rig.data.pose_position = 'POSE'; sc.frame_set(1); bpy.context.view_layer.update()
# ---- Workbench: metal visible % y siluetas, en pose
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'OBJECT'; sh.show_cavity = False; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cm', bpy.data.cameras.new('cm')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.125; cam.data.clip_end = 5
def shoot(d, path, res=700):
    sc.render.resolution_x = res; sc.render.resolution_y = res; ctr = Vector((0, 0, 0.052)); d = Vector(d).normalized()
    cam.location = ctr + d * 0.5; cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); a = np.array(im.pixels[:]).reshape(res, res, 4); bpy.data.images.remove(im); return a
sc.render.film_transparent = True
for o in meshes: o.color = (1, 1, 1, 1)
for o in grp('equip_'):
    if any(k in o.name for k in ('hook', 'winch', 'thimble')): o.color = (1, 0, 0, 1)
for nm_, dd in (('front', (0, -1, 0)), ('back', (0, 1, 0))):
    a = shoot(dd, W + "metal_" + nm_ + ".png"); vis = a[..., 3] > 0.5; red = vis & (a[..., 0] > 0.8) & (a[..., 1] < 0.3); print("METAL visible", nm_, round(100 * red.sum() / vis.sum(), 2), "%")
sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes = False; sc.world.color = (1, 1, 1); sc.render.film_transparent = False
sh.color_type = 'SINGLE'; sh.single_color = (0, 0, 0)
shoot((0.7, 0.7, 0.1), W + "sil_a.png", 250); shoot((-0.7, 0.7, 0.1), W + "sil_b.png", 250)
bpy.data.objects.remove(cam); sc.render.engine = 'CYCLES'
for o in meshes: o.color = (0.8, 0.8, 0.8, 1)
ad.action = bpy.data.actions['relaxed_pose']; ad.action_slot = ad.action.slots[0]; sc.frame_set(1); bpy.context.view_layer.update(); print('hand_l base despues (mm)', [round(c / M, 2) for c in P['hand_l'].head], 'modo', P['hand_l'].rotation_mode)
ad.action = new; ad.action_slot = new.slots[0]; sc.frame_set(1); bpy.context.view_layer.update(); print('hand_l outfit', [round(c / M, 2) for c in P['hand_l'].head])
# ---- guardar (accion activa) y exportar con NLA para llevar las dos Actions
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
ad = rig.animation_data; act_keep = ad.action
for nm_ in ('relaxed_pose', 'relaxed_pose_outfit'):
    a = bpy.data.actions[nm_]; ad.action = None; tk = ad.nla_tracks.new(); tk.name = nm_
    st = tk.strips.new(nm_, 1, a)
    try: st.action_slot = a.slots[0]
    except Exception as e: print("strip slot", e)
ad.action = None
sel = [rig] + meshes; bpy.ops.object.select_all(action='DESELECT')
for o in sel: o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_apply=False, export_animations=True, export_yup=True, export_animation_mode='NLA_TRACKS')
print("glb bytes", os.path.getsize(GLB), "objetos", len(sel))
