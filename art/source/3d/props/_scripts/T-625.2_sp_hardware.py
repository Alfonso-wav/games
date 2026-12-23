# T-625.2: herrajes compartidos (sp_hardware.blend). Materiales ENLAZADOS de sp_materials.blend.
exec(open("./art/source/3d/props/_scripts/T-625.2_common.py", encoding="utf-8").read())
reset_scene()
with bpy.data.libraries.load(LIB + "sp_materials.blend", link=True, relative=True) as (s, d):
    d.materials = list(s.materials)
M = {m.name: m for m in bpy.data.materials}
BR, CU, EN = M["sp_brass"], M["sp_copper"], M["sp_enamel"]
IRON = (0.30, 0.28, 0.26, 1); RUST = (0.40, 0.14, 0.06, 1); W = (1, 1, 1, 1)
col = bpy.data.collections.new("sp_hardware"); bpy.context.scene.collection.children.link(col)
X = [0.0]


def put(name, bm, mats):
    ob = to_obj(bm, name, mats, col, (X[0], 0, 0)); X[0] += 0.2; smooth(ob); ob.data.use_fake_user = True; return ob


# tirador de cazoleta: placa plana + cazoleta facetada (sin arcos); +Y local = hacia dentro, -Y = hacia el frente
def pull(name, porcelain):
    bm = new_bm()
    box(bm, (0, -0.0015, 0), (0.085, 0.003, 0.034), 0.0008, color=W)
    prof = [(-0.003, 0.013), (-0.012, 0.013), (-0.024, 0.002), (-0.024, -0.006), (-0.003, -0.006)]
    prism(bm, prof, -0.030, 0.030, color=W, b=0.0012)
    if not porcelain:
        for sx in (-1, 1): dome(bm, (sx * 0.037, -0.003, 0.0), 0.0035, 'Y', -1, W, 6)
    ob = put(name, bm, [BR])
    return ob


def pull_porcelain():
    bm = new_bm()
    box(bm, (0, -0.0015, 0), (0.085, 0.003, 0.034), 0.0008, color=W)
    for sx in (-1, 1): dome(bm, (sx * 0.037, -0.003, 0.0), 0.0035, 'Y', -1, W, 6)
    n0 = len(bm.faces)
    prof = [(-0.003, 0.013), (-0.012, 0.013), (-0.024, 0.002), (-0.024, -0.006), (-0.003, -0.006)]
    fs = prism(bm, prof, -0.030, 0.030, color=W, b=0.0012)
    me = to_obj(bm, "sp_pull_porcelain", [BR, EN], col, (X[0], 0, 0)); X[0] += 0.2
    for p in list(me.data.polygons)[-len(fs):]: p.material_index = 1
    smooth(me); me.data.use_fake_user = True


pull("sp_pull_brass", False); pull_porcelain()
# bocallave
bm = new_bm(); box(bm, (0, -0.001, 0), (0.026, 0.002, 0.044), 0.0006, color=W)
box(bm, (0, -0.0022, 0.008), (0.009, 0.0008, 0.009), 0.0, color=(0.02, 0.02, 0.02, 1)); box(bm, (0, -0.0022, -0.004), (0.004, 0.0008, 0.016), 0.0, color=(0.02, 0.02, 0.02, 1))
put("sp_keyhole", bm, [BR])
# remaches
for nm, r in (("sp_rivet_6", 0.003), ("sp_rivet_9", 0.0045)):
    bm = new_bm(); dome(bm, (0, 0, 0), r, 'Y', -1, W, 8); put(nm, bm, [BR])


# cantonera 0.06: aletas +X y +Y desde la esquina (origen); 3 remaches de 6 mm
def cantonera(name, missing):
    bm = new_bm(); t = 0.0025
    box(bm, (0.0125, -t / 2 + 0.0005, 0.03), (0.025, t, 0.06), 0.0008, color=W)   # aleta frontal (cara -Y)
    box(bm, (-t / 2 + 0.0005, 0.0125, 0.03), (t, 0.025, 0.06), 0.0008, color=W)   # aleta lateral (cara -X)
    for i, z in enumerate((0.010, 0.030, 0.050)):
        if i == 1 and missing:
            cyl(bm, (0.018, -t - 0.0003, z), 0.0026, 0.0006, 'Y', 8, color=RUST)   # agujero oxidado (tinte dy_rust)
            continue
        dome(bm, (0.0125 if i != 1 else 0.0125, -t - 0.0003, z), 0.003, 'Y', -1, W, 8)
    ob = put(name, bm, [BR]); return ob


cantonera("sp_cantonera", False); cantonera("sp_cantonera_missing", True)
# manometro 63 mm: bisel de laton, esfera de esmalte, 11 marcas inventadas y aguja (cara hacia -Y)
bm = new_bm(); nfaces = []
cyl(bm, (0, 0.009, 0), 0.0315, 0.018, 'Y', 20, color=W)
cyl(bm, (0, -0.0003, 0), 0.0275, 0.0006, 'Y', 20, color=W)
nb = len(bm.faces)
for i in range(11):
    a = math.radians(-120 + i * 24)
    box(bm, (math.sin(a) * 0.0235, -0.0012, math.cos(a) * 0.0235), (0.0012, 0.0006, 0.0045 if i % 5 == 0 else 0.0028), 0.0, color=(0.05, 0.04, 0.04, 1), rotx=0.0, rotz=0.0)
box(bm, (0.007, -0.0016, 0.009), (0.0012, 0.0006, 0.022), 0.0, color=(0.03, 0.03, 0.03, 1), rotz=0.0)
mo = to_obj(bm, "sp_manometer_63", [BR, EN], col, (X[0], 0, 0)); X[0] += 0.2
# material: cuerpo laton, esfera esmalte (caras con normal -Y y y > -0.002 cerca del centro)
for p in mo.data.polygons:
    if p.center.y < 0.0 and p.normal.y < -0.5: p.material_index = 1
smooth(mo); mo.data.use_fake_user = True
# abrazadera de tubo (eje del tubo = Z, origen en el eje, pared hacia +Y)
bm = new_bm()
cyl(bm, (0, 0, 0), 0.0275, 0.016, 'Z', 12, color=W)
box(bm, (0, 0.03, 0), (0.05, 0.012, 0.016), 0.001, color=W)
for sx in (-1, 1): cyl(bm, (sx * 0.02, 0.0245, 0.0), 0.0035, 0.004, 'Y', 6, color=IRON)
put("sp_clamp_tube", bm, [BR])
# racor de latón que cruza el tablero (eje Z)
bm = new_bm(); cyl(bm, (0, 0, 0), 0.032, 0.05, 'Z', 12, color=W); cyl(bm, (0, 0, 0.02), 0.036, 0.008, 'Z', 6, color=W); cyl(bm, (0, 0, -0.02), 0.036, 0.008, 'Z', 6, color=W)
put("sp_fitting_tube", bm, [BR])
for o in bpy.data.objects: o.use_fake_user = True
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=LIB + "sp_hardware.blend", compress=True)
print("HW", [(o.name, len(o.data.polygons)) for o in bpy.data.objects])
