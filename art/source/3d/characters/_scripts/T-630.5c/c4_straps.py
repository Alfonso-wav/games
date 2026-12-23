# T-630.5c paso 4: tirantes en t5_a (antes del poke-through) y en v3 (despues). Solo lectura.
import bpy, numpy as np
M = 0.001
for k, f in (("t5a", "C:/Users/usuario/humano_lab/t5/t5_a.blend"), ("v3", "./art/source/3d/characters/tiny_human_v3.blend")):
    bpy.ops.wm.open_mainfile(filepath=f)
    for n in ('outfit_strap_L', 'outfit_strap_R', 'outfit_button', 'outfit_btnthread'):
        o = bpy.data.objects[n]; co = np.array([v.co[:] for v in o.data.vertices]) / M
        print(k, n, "z[%.1f,%.1f] x[%.1f,%.1f] y[%.1f,%.1f]" % (co[:, 2].min(), co[:, 2].max(), co[:, 0].min(), co[:, 0].max(), co[:, 1].min(), co[:, 1].max()), "mat", [m.name for m in o.data.materials])
        if k == 'v3' and 'strap' in n:
            far = np.where(co[:, 2] < 60)[0]; print("   verts z<60:", len(far), co[far][:6].round(1).tolist())
