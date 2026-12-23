"""T-026b: hoja de primeros planos del puño derecho de Tento (sin hocico ni bigotes detras).

Usa una camara ortografica por vista y recorta con clip_start/clip_end una losa de +-SLAB m
alrededor del puño, asi lo que esta delante (hocico, bigotes) o detras (cuerpo, otra mano)
queda fuera de cuadro. Sigue al puño en cada frame (centro de la caja de tento_fingers.R).

Uso en Blender:
    exec(open(RUTA).read())
    sheet2(action, frames, path, views=('outer','front','top'), scale=0.7, res=380)
"""
import bpy, os, numpy as np, mathutils

VIEWS = {  # direccion desde el puño hacia la camara (mundo)
    'outer': (-1, 0, 0),      # por el lado derecho (-X) del personaje
    'front': (0, -1, 0),
    'back': (0, 1, 0),
    'top': (0, 0, 1),
    'q_front_out': (-1, -1, 0.45),
    'q_back_out': (-1, 1, 0.45),
}


def fist_center():
    dg = bpy.context.evaluated_depsgraph_get()
    ob = bpy.data.objects['tento_fingers.R'].evaluated_get(dg)
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    mn = mathutils.Vector((min(p[i] for p in pts) for i in range(3)))
    mx = mathutils.Vector((max(p[i] for p in pts) for i in range(3)))
    return (mn + mx) / 2


def _cam():
    sc = bpy.context.scene
    cam = bpy.data.objects.get('T026cam')
    if not cam:
        cd = bpy.data.cameras.new('T026cam')
        cam = bpy.data.objects.new('T026cam', cd)
        sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    return cam


def render_view(view, scale, path, res=380, slab=0.2, center=None):
    sc = bpy.context.scene
    cam = _cam()
    c = center if center is not None else fist_center()
    d = mathutils.Vector(VIEWS[view]).normalized()
    D = 3.0
    cam.data.ortho_scale = scale
    cam.data.clip_start = D - slab
    cam.data.clip_end = D + slab
    cam.location = c + d * D
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    old = (sc.camera, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath)
    sc.camera = cam
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    sc.camera, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = old


def bone_head(name):
    arm = bpy.data.objects['Armature']
    return arm.matrix_world @ arm.pose.bones[name].head


def sheet2(action, frames, path, views=('outer', 'front', 'top'), scale=0.7, res=380, slab=0.2,
           center_fn=None):
    """columnas = frames, filas = vistas (la primera vista queda arriba).
    center_fn: funcion sin argumentos que da el punto de mira (por defecto, centro del puño).
    slab grande (p. ej. 2.9) = sin recorte, como las previews antiguas."""
    sc = bpy.context.scene
    arm = bpy.data.objects['Armature']
    arm.animation_data.action = bpy.data.actions[action]
    tmp = []
    for v in views:
        for f in frames:
            sc.frame_set(f)
            p = os.path.join(os.environ.get('TEMP', '.'), f't026b_{v}_{f}.png')
            render_view(v, scale, p, res, slab, center_fn() if center_fn else None)
            tmp.append(p)
    imgs = []
    for p in tmp:
        im = bpy.data.images.load(p, check_existing=False)
        imgs.append(np.array(im.pixels[:]).reshape(res, res, 4))
        bpy.data.images.remove(im)
    n = len(frames)
    rows = [np.concatenate(imgs[i * n:(i + 1) * n], axis=1) for i in range(len(views))]
    big = np.concatenate(rows[::-1], axis=0)  # pixeles de Blender: fila 0 abajo
    out = bpy.data.images.new('t026b_sheet', big.shape[1], big.shape[0], alpha=True)
    out.pixels = big.ravel().tolist()
    out.filepath_raw = path
    out.file_format = 'PNG'
    out.save()
    bpy.data.images.remove(out)
    return path
