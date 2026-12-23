# T-630.5c: boton: albedo nuevo muestreado con cada capa UV y comparado con la UV del npz (solo lectura).
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath="C:/Users/usuario/humano_lab/t5c/stage2.blend")
_i = bpy.data.images.load("./art/source/2d/textures/tiny_human_v3b_clothes_c_albedo.png"); _i.colorspace_settings.name = "Non-Color"; T = _i.size[0]; im = (np.array(_i.pixels[:]).reshape(T, T, 4)[::-1, :, :3] * 255).astype(int)
o = bpy.data.objects['outfit_button']; me = o.data
D = np.load("C:/Users/usuario/humano_lab/t5/t5_tris.npz"); names = list(D['names']); k = names.index('outfit_button')
sel = np.where((D['A'] == 3) & (D['I'] == k))[0]; print("tris npz boton", len(sel), "tris malla", sum(len(p.vertices) - 2 for p in me.polygons))
Un = D['U'][sel].reshape(-1, 2); print("npz uv bbox", Un.min(0).round(3).tolist(), Un.max(0).round(3).tolist())
for ly in me.uv_layers:
    u = np.array([l.uv[:] for l in ly.data]); px = np.clip((u[:, 0] * T).astype(int), 0, T - 1); py = np.clip(((1 - u[:, 1]) * T).astype(int), 0, T - 1)
    print(ly.name, "uv bbox", u.min(0).round(3).tolist(), u.max(0).round(3).tolist(), "media", im[py, px].mean(0).round(0).tolist())
# posicion de la malla vs npz
P = D['P'][sel].reshape(-1, 3) / 1.0
co = np.array([v.co[:] for v in me.vertices]) / 0.001
print("npz P bbox", P.min(0).round(2).tolist(), P.max(0).round(2).tolist(), "malla bbox (rest)", co.min(0).round(2).tolist(), co.max(0).round(2).tolist())
