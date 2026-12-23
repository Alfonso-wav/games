"""can_0417_check_selftest.py - T-457 (Miriam): autoprueba de can_0417_check.py con latas SINTETICAS (no es la lata real).
    python tools/lib/blender/can_0417_check_selftest.py [--out informe.json] [--work carpeta]
Genera con `blender -b --factory-startup` (nunca el Blender con interfaz; var BLENDER = exe) en un scratch:
  good.blend + good.glb  -> el comprobador debe dar PASS (exit 0)
  bad.blend              -> grip a Z 0,20 y 0,02 del eje: debe dar FAIL (exit 1) y fallar justo L5/grip_z y L5/grip_xy
  good.blend sin glb     -> debe FALLAR en L11/glb_existe
  good.glb directo       -> debe dar PASS (lectura del glb sin Blender)
Sale 0 si todos los casos dan lo esperado, 1 si no. Reentrante (regenera todo)."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")

BUILD = r'''
import bpy, bmesh, sys
mode, out, glb = (sys.argv[sys.argv.index("--") + 1:] + [""])[:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0375, depth=0.113, location=(0, 0, 0.0565))
body = bpy.context.active_object; body.name = "can_0417_body"
bm = bmesh.new(); bm.from_mesh(body.data)
vert = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.01]
bmesh.ops.subdivide_edges(bm, edges=vert, cuts=4, use_grid_fill=True)
bm.to_mesh(body.data); bm.free()
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.005, depth=0.067, location=(0, 0, 0.1465))
pole = bpy.context.active_object; pole.name = "can_0417_pole"; pole.parent = body; pole.matrix_parent_inverse = body.matrix_world.inverted()
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0.174) if mode == "good" else (0.02, 0, 0.20))
g = bpy.context.active_object; g.name = "can_0417_grip"; g.parent = body; g.matrix_parent_inverse = body.matrix_world.inverted()
m = bpy.data.materials.new("ms_can_0417"); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); o = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(bsdf.outputs["BSDF"], o.inputs["Surface"])
def img(name, cs="sRGB"):
    im = bpy.data.images.new(name, 64, 64); im.colorspace_settings.name = cs
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n
nt.links.new(img("can_0417_albedo").outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(img("can_0417_rough", "Non-Color").outputs["Color"], bsdf.inputs["Roughness"])
nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img("can_0417_normal", "Non-Color").outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
body.data.materials.append(m); pole.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=out)
if glb:
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB")
'''


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d
    work = opt("--work", tempfile.mkdtemp(prefix="can_0417_check_selftest_"))
    out = opt("--out")
    os.makedirs(work, exist_ok=True)
    script = os.path.join(work, "_build.py")
    open(script, "w").write(BUILD)
    p = lambda n: os.path.join(work, n).replace("\\", "/")
    for mode, blend, glb in (("good", p("good.blend"), p("good.glb")), ("bad", p("bad.blend"), "")):
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", script, "--", mode, blend, glb], capture_output=True, text=True)
        if not os.path.isfile(blend):
            print("MAL  build %s: %s" % (mode, (r.stderr or r.stdout)[-800:])); return 1
    # caso: (nombre, args, exit esperado, criterios que deben FALLAR exactamente ('*' = solo comprobar exit))
    cases = [
        ("good_pass", [p("good.blend"), "--glb", p("good.glb")], 0, []),
        ("bad_fail", [p("bad.blend"), "--glb", p("good.glb")], 1, ["L5/grip_z", "L5/grip_xy"]),
        ("sin_glb_fail", [p("good.blend"), "--glb", p("no_existe.glb")], 1, ["L11/glb_existe"]),
        ("glb_directo_pass", [p("good.glb")], 0, []),
    ]
    res, ok_all = {}, True
    for name, args, want_rc, want_fail in cases:
        rep = p(name + ".json")
        r = subprocess.run([sys.executable, os.path.join(HERE, "can_0417_check.py")] + args + ["--out", rep], capture_output=True, text=True)
        fails = sorted(c["id"] for c in json.load(open(rep, encoding="utf-8"))["criterios"] if c["estado"] == "FAIL") if os.path.isfile(rep) else None
        ok = r.returncode == want_rc and fails == sorted(want_fail)
        ok_all &= ok
        res[name] = {"exit": r.returncode, "esperado_exit": want_rc, "fallan": fails, "esperado_fallan": want_fail, "ok": ok}
        print("%s %s: exit %s (esperado %s), fallan %s (esperado %s)" % ("OK  " if ok else "MAL ", name, r.returncode, want_rc, fails, want_fail))
        if not ok:
            print(r.stdout[-1500:], r.stderr[-600:])
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        json.dump({"tarea": "T-457", "work": work, "casos": res, "todos_ok": ok_all}, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("SELFTEST:", "PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
