# hook de medicion de la quemadura: E2_VAR = base | sss0 | sssfix | prem
import bpy, os, numpy as np
v = os.environ.get("E2_VAR", "base"); sk = bpy.data.materials["tiny_human_skin"]; nt = sk.node_tree
bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); ti = [n for n in nt.nodes if n.type == 'TEX_IMAGE']
for n in ti:
    im = n.image; print("[M] nodo", n.name, im.name, "alpha_mode", im.alpha_mode, "cs", im.colorspace_settings.name, "size", tuple(im.size), "packed", bool(im.packed_file))
alb = next(n.image for n in ti if "albedo" in n.image.name)
px = np.empty(alb.size[0] * alb.size[1] * 4, np.float32); alb.pixels.foreach_get(px); px = px.reshape(-1, 4)
m = px[:, 3] < 0.2; print("[M] texels con alfa<0.2:", int(m.sum()), "RGB medio (buffer Blender)", px[m, :3].mean(0).round(3), "alfa medio", float(px[m, 3].mean()))
print("[M] RGB esperado cicatriz #B39A8C lineal", [round(((c / 255 + 0.055) / 1.055) ** 2.4, 3) for c in (0xB3, 0x9A, 0x8C)])
print("[M] SSS weight link", bs.inputs["Subsurface Weight"].is_linked, "default", bs.inputs["Subsurface Weight"].default_value, "radius", tuple(bs.inputs["Subsurface Radius"].default_value), "scale", bs.inputs["Subsurface Scale"].default_value)
print("[M] rough input", bs.inputs["Roughness"].is_linked, "spec", bs.inputs["Specular IOR Level"].default_value, "coat", bs.inputs["Coat Weight"].default_value, "sheen", bs.inputs["Sheen Weight"].default_value)
if v == "sss0":
    for l in list(nt.links):
        if l.to_socket == bs.inputs["Subsurface Weight"]: nt.links.remove(l)
    bs.inputs["Subsurface Weight"].default_value = 0.0
if v == "sssfix":
    for l in list(nt.links):
        if l.to_socket == bs.inputs["Subsurface Weight"]: nt.links.remove(l)
    bs.inputs["Subsurface Weight"].default_value = 0.15
if v == "prem": alb.alpha_mode = 'NONE'
