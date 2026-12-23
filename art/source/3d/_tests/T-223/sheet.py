import bpy, numpy as np, os
d = r"./art/source/3d/_tests/T-223"
def load(n):
    im = bpy.data.images.load(os.path.join(d, n)); im.colorspace_settings.name='Non-Color'
    return np.array(im.pixels[:], dtype=np.float32).reshape(512,512,4)[:,:,:3]
n = load("ledge_t_normal_2.png"); ao = load("ledge_t_ao_2.png")
cov = ao.sum(axis=2) > 0.0
print("T223 covered_frac", cov.mean().round(3))
print("T223 normal masked std", n[cov].std(axis=0).round(4), "mean", n[cov].mean(axis=0).round(4))
print("T223 ao masked std", ao[cov].std(axis=0).round(4), "mean", ao[cov].mean(axis=0).round(4), "min", ao[cov].min().round(3), "max", ao[cov].max().round(3))
sheet = np.concatenate([n, np.full((512,8,3),0.1,np.float32), ao], axis=1)
H,W,_ = sheet.shape
im = bpy.data.images.new("sheet", W, H, alpha=False); im.colorspace_settings.name='Non-Color'
im.pixels = np.concatenate([sheet, np.ones((H,W,1),np.float32)], axis=2).ravel().tolist()
im.filepath_raw = r"./art/source/3d/_previews/T-223-bake.png"; im.file_format='PNG'; im.save()
