# tento_v31b_extra_wet.py - T-037.A11e / Bruno. Retoque de humedad de la tierra (V<0.75) del mini-atlas; los bigotes no se tocan.
#   blender -b tento_v31b_props_extra.blend --python este_script -- <carpeta con albedo_orig.png y rough_orig.png>  (parte SIEMPRE de los originales: idempotente)
import numpy as np, sys, bpy
T = './art/source/2d/textures/'; N = 1024
src = sys.argv[sys.argv.index('--') + 1].rstrip('/') + '/'
def fbm(seed, beta=1.6, size=N):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(size); fx, fy = np.meshgrid(f, f, indexing='ij'); fr = np.sqrt(fx ** 2 + fy ** 2); fr[0, 0] = 1
    ph = np.exp(2j * np.pi * r.random((size, size))); a = ph / fr ** beta; a[0, 0] = 0; z = np.real(np.fft.ifft2(a)); z -= z.mean(); return z / (np.abs(z).max() + 1e-9) * 0.5 + 0.5
def band(a, lo, hi): return np.clip((a - lo) / (hi - lo), 0, 1)
f1, f2 = fbm(11, 1.3), fbm(12, 2.0); grit = band(fbm(15, 0.4), 0.80, 0.86)
hs = f1 * 0.5 + f2 * 0.3 + fbm(17, 0.6) * 0.25 + grit * 0.4          # mismo campo de altura del build
crust = band(f1 * 0.6 + f2 * 0.4, 0.5, 0.72); wet0 = band(f2, 0.45, 0.2)
p = np.percentile(hs, [12, 40]); crev = band(hs, p[1], p[0])           # grietas = zonas bajas del relieve
wet = np.clip(np.maximum(wet0 * 0.8, crev), 0, 1)
yy = np.mgrid[0:N, 0:N][0]; V = 1 - (yy + 0.5) / N; mS = (V < 0.75)[..., None]; mS2 = mS[..., 0]
def load(f):
    im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(N, N, 4)[::-1, :, :3].copy()
def save(f, a, cs):
    im = bpy.data.images.new('tmp_' + f, N, N, alpha=False); im.colorspace_settings.name = 'Non-Color'; q = np.ones((N, N, 4), np.float32); q[..., :3] = a; im.pixels.foreach_set(q[::-1].ravel()); im.filepath_raw = T + f; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
alb = load(src + 'albedo_orig.png'); rgh = load(src + 'rough_orig.png')   # valores sRGB crudos (Non-Color), 8 bit
s2l = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); l2s = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - 0.055)
lin = s2l(alb); lin2 = lin * 0.91 * (1 - 0.24 * wet[..., None]) * (1 - 0.03 * crust[..., None])   # -9 % base + barro de grieta hasta -24 % extra: total ~-15 %
new_a = np.where(mS, l2s(lin2), alb)
r_new = np.clip(0.50 + 0.10 * crust - 0.20 * wet - 0.04 * (f2 - 0.5), 0.25, 0.68)               # media ~0,45; barro brillante ~0,3
new_r = np.where(mS, r_new[..., None], rgh)
save('tento_v31b_extra_albedo.png', np.clip(new_a, 0, 1), 'x'); save('tento_v31b_extra_rough.png', np.clip(new_r, 0, 1), 'x')
for im in bpy.data.images:
    if im.name.startswith('tento_v31b_extra'): im.reload()
bpy.ops.wm.save_as_mainfile(filepath='./art/source/3d/characters/tento_v31b_props_extra.blend')
print('soil lum before', float(lin[mS2].mean()), 'after', float(s2l(new_a)[mS2].mean()), 'ratio', float(s2l(new_a)[mS2].mean() / lin[mS2].mean()), '| rough soil mean', float(rgh[mS2].mean()), '->', float(new_r[mS2].mean()), 'min', float(new_r[mS2].min()), '| whisker untouched', bool(np.allclose(new_a[~mS2], alb[~mS2])))
