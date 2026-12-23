# fur L*a*b* probe: blender -b --python this -- img.png x0 y0 [x1 y1 ...]   (20x20 px patches, top-left origin) ; no args = scan dark patches
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--')+1:]
im = bpy.data.images.load(a[0]); W, H = im.size
px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1, :, :3]   # rows top-down, scene-referred sRGB 0..1 after view transform
def lab(c):
    c = np.clip(c, 0, 1); c = np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
    M = np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]]); xyz = c @ M.T / np.array([0.95047, 1, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787*xyz + 16/116); return 116*f[1]-16, 500*(f[0]-f[1]), 200*(f[1]-f[2])
def patch(x, y):
    # pixels in file are already display-referred; image colorspace sRGB -> pixels are linear in Blender API? use float buffer as stored (linear)
    m = px[y:y+20, x:x+20].reshape(-1, 3).mean(0); return m
vals = a[1:]
if vals:
    for i in range(0, len(vals), 2):
        x, y = int(vals[i]), int(vals[i+1]); m = patch(x, y); L, aa, bb = lab(m)
        print('PATCH x%d y%d  L*=%.1f a*=%.1f b*=%.1f' % (x, y, L, aa, bb))
else:
    print('bg', lab(patch(5, 5)))
    for y in range(0, H-20, 40):
        for x in range(0, W-20, 40):
            L, aa, bb = lab(patch(x, y))
            if L < 40: print('x%d y%d L%.1f a%.1f b%.1f' % (x, y, L, aa, bb))
