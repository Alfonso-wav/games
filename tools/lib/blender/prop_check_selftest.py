"""prop_check_selftest.py - T-431 (Miriam): prueba de prop_check.py con texturas que llegan a la BSDF por Normal Map y Bump.
    python tools/lib/blender/prop_check_selftest.py [--out informe.json] [--work carpeta]
Genera .blend de prueba con `blender -b` (nunca el Blender con interfaz; var BLENDER = exe), los pasa por prop_check con
require_textures y comprueba el veredicto esperado. Sale 0 si TODOS los casos dan lo esperado, 1 si no. Reentrante (regenera todo)."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
# caso -> (como llega el canal normal, veredicto esperado de require_textures sobre base_color+normal+roughness)
CASES = {
    "normalmap_img": ("normalmap_img", True),   # Image -> Normal Map -> BSDF.Normal
    "bump_img": ("bump_img", True),             # Image -> Bump(Height) -> BSDF.Normal
    "bump_normalmap": ("bump_normalmap", True), # Image -> Normal Map -> Bump(Normal) -> BSDF.Normal
    "normalmap_noimg": ("normalmap_noimg", False),  # Normal Map sin imagen: debe FALLAR
    "bump_noimg": ("bump_noimg", False),        # Bump sin imagen: debe FALLAR
    "normal_unlinked": ("normal_unlinked", False),  # nada en Normal: debe FALLAR
}

BUILD = r'''
import bpy, sys
mode, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cylinder_add(radius=0.033, depth=0.12, location=(0, 0, 0.06))
ob = bpy.context.active_object; ob.name = "can_test"
m = bpy.data.materials.new("can_test_mat"); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
def img(name, cs="sRGB"):
    im = bpy.data.images.new(name, 64, 64); im.colorspace_settings.name = cs
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n
nt.links.new(img("t_albedo").outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(img("t_rough", "Non-Color").outputs["Color"], bsdf.inputs["Roughness"])
nrm = lambda: img("t_normal", "Non-Color")
if mode == "normalmap_img":
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nrm().outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
elif mode == "bump_img":
    b = nt.nodes.new("ShaderNodeBump"); nt.links.new(nrm().outputs["Color"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
elif mode == "bump_normalmap":
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nrm().outputs["Color"], nm.inputs["Color"])
    b = nt.nodes.new("ShaderNodeBump"); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"]); nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
elif mode == "normalmap_noimg":
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
elif mode == "bump_noimg":
    b = nt.nodes.new("ShaderNodeBump"); nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])
ob.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=out)
'''


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d
    work = opt("--work", tempfile.mkdtemp(prefix="prop_check_selftest_"))
    out = opt("--out")
    os.makedirs(work, exist_ok=True)
    script = os.path.join(work, "_build.py")
    open(script, "w").write(BUILD)
    lim = os.path.join(work, "limits.json")
    json.dump({"require_applied": True, "require_maps": ["base_color", "normal", "roughness"], "require_textures": True}, open(lim, "w"))
    res, ok_all = {}, True
    for name, (mode, expect) in CASES.items():
        blend = os.path.join(work, name + ".blend").replace("\\", "/")
        subprocess.run([BLENDER, "-b", "--factory-startup", "--python", script, "--", mode, blend], capture_output=True, text=True)
        rep = os.path.join(work, name + ".json")
        r = subprocess.run([sys.executable, os.path.join(HERE, "prop_check.py"), blend, "--limits", lim, "--out", rep], capture_output=True, text=True)
        got = r.returncode == 0
        maps = json.load(open(rep, encoding="utf-8"))["criterios"]["maps"] if os.path.isfile(rep) else None
        ok = got == expect
        ok_all &= ok
        res[name] = {"esperado_pass": expect, "obtenido_pass": got, "ok": ok, "maps": maps}
        print("%s %s: esperado %s, obtenido %s (%s)" % ("OK  " if ok else "MAL ", name, "PASS" if expect else "FAIL", "PASS" if got else "FAIL", (maps or {}).get("detail")))
    summary = {"tarea": "T-431", "work": work, "casos": res, "todos_ok": ok_all}
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        json.dump(summary, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("SELFTEST:", "PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
