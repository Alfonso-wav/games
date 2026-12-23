# tento_v31_props_06_toefix_flat.py - T-037.A11 bonus. Toes 2 and 3 of the left foot bake garbage even with a small cage (the high mesh has no clean toe there):
# flatten their normal and AO islands in the *_toefix maps (36-tri toes, no visible loss). blender -b --python this
import bpy, numpy as np
T = './art/source/2d/textures/'; R = 2048
def fix(name, val):
    im = bpy.data.images.load(T + name); a = np.empty(R * R * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(R, R, 4)   # rows bottom-up
    ao = bpy.data.images.load(T + 'tento_v31_ao_toefix.png'); b = np.empty(R * R * 4, np.float32); ao.pixels.foreach_get(b); b = b.reshape(R, R, 4)
    ys = slice(R - 180, R); xs = slice(85, 224); m = b[ys, xs, 0] > 0.024
    for _ in range(7): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    m[:, :3] = False; m[:, -3:] = False
    reg = a[ys, xs]; reg[m] = val; a[ys, xs] = reg
    im.pixels.foreach_set(a.reshape(-1)); im.filepath_raw = T + name; im.file_format = 'PNG'; im.save(); print('FLAT', name, int(m.sum()))
# the island mask is dilated 7 px (dark AO texels inside the island would otherwise survive). AO must be read before it is modified: flatten the normal first, then the AO
fix('tento_v31_normal_toefix.png', (0.5, 0.5, 1.0, 1.0)); fix('tento_v31_ao_toefix.png', (0.925, 0.925, 0.925, 1.0))
