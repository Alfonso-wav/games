# T-630.5f f3: abre clothes3 y comprueba que cada textura carga y su media; compara fecha con el .blend
import bpy, os, numpy as np, time
bpy.ops.wm.open_mainfile(filepath="./art/source/3d/characters/tiny_human_v3d_clothes3.blend")
for m in bpy.data.materials:
    if not m.use_nodes: continue
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            im = n.image; im.reload(); p = bpy.path.abspath(im.filepath); w, h = im.size
            px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, 4)
            print(m.name, os.path.basename(p), (w, h), "media rgb", px[:, :3].mean(0).round(3).tolist(), "mtime", time.strftime('%H:%M', time.localtime(os.path.getmtime(p))))
