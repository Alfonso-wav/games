import bpy, os, numpy as np, mathutils
OUT = r'.\art\source\3d\_previews\tento_v2'

def setup():
    sc = bpy.context.scene
    cam = bpy.data.objects.get('T026cam')
    if not cam:
        cd = bpy.data.cameras.new('T026cam'); cd.type = 'ORTHO'
        cam = bpy.data.objects.new('T026cam', cd); sc.collection.objects.link(cam)
    return cam

def render_view(arm, tgt_name, view, scale, path, res=420):
    """view: 'side' (from char right, looking +X), 'front' (looking +Y), 'back'"""
    sc = bpy.context.scene
    cam = setup()
    cam.data.ortho_scale = scale
    tgt = (arm.matrix_world @ arm.pose.bones[tgt_name].head)
    off = {'side': (-3, 0, 0.0), 'front': (0, -3, 0.0), 'back': (0, 3, 0), 'top': (0, 0, 3), 'q1': (-2, -2, 1.2), 'q2': (2, -2.2, 1.0), 'inner': (3,0,0)}[view]
    cam.location = tgt + mathutils.Vector(off)
    d = tgt - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    old = (sc.camera, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath)
    sc.camera = cam; sc.render.resolution_x = res; sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    sc.camera, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = old

def sheet(arm, action, frames, tgt, path, views=('side', 'front'), scale=0.7, res=380):
    sc = bpy.context.scene
    arm.animation_data.action = bpy.data.actions[action]
    # blender 5 layered: slot assign if needed
    tmp = []
    for v in views:
        for f in frames:
            sc.frame_set(f)
            p = os.path.join(os.environ.get('TEMP', '.'), f't026_{v}_{f}.png')
            render_view(arm, tgt, v, scale, p, res)
            tmp.append(p)
    imgs = []
    for p in tmp:
        im = bpy.data.images.load(p, check_existing=False)
        a = np.array(im.pixels[:]).reshape(res, res, 4)
        imgs.append(a); bpy.data.images.remove(im)
    rows = []
    n = len(frames)
    for i in range(len(views)):
        rows.append(np.concatenate(imgs[i * n:(i + 1) * n], axis=1))
    big = np.concatenate(rows[::-1], axis=0)  # image rows bottom-up in blender
    out = bpy.data.images.new('t026_sheet', big.shape[1], big.shape[0], alpha=True)
    out.pixels = big.ravel().tolist()
    out.filepath_raw = path; out.file_format = 'PNG'; out.save()
    bpy.data.images.remove(out)
