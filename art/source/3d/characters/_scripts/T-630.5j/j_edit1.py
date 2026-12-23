s = open("j_hair.py", encoding="utf-8").read()
def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)
rep('TESTM = bool(os.environ.get("E2_TEST")); TEXD = (LAB + "/test_tex") if TESTM else TEX',
    'TESTM = bool(os.environ.get("E2_TEST")); TEXD = (LAB + "/test_tex") if TESTM else TEX\nSRC = os.environ.get("J_SRC", CH + "/tiny_human_v3d_head2.blend"); OUT = os.environ.get("J_OUT", LAB + "/hair_test.blend")\nLIFTM = float(os.environ.get("J_LIFTM", "1")); LIFT0 = float(os.environ.get("J_LIFT0", "0.06")); ATLAS = os.environ.get("J_ATLAS", "0") == "1"')
rep('bpy.ops.wm.open_mainfile(filepath=LAB + ("/stageS_test.blend" if TESTM else "/stageS.blend"))', 'bpy.ops.wm.open_mainfile(filepath=SRC)')
rep('lift=rs.uniform(0.15, 0.35) if var != 7 else rs.uniform(0.20, 0.45), lift0=0.06))', 'lift=LIFTM * (rs.uniform(0.15, 0.35) if var != 7 else rs.uniform(0.20, 0.45)), lift0=LIFT0))')
rep('bpy.ops.wm.save_as_mainfile(filepath=(LAB + "/hair_test.blend") if TESTM else (CH + "/tiny_human_v3d_head2.blend"))', 'bpy.ops.wm.save_as_mainfile(filepath=OUT)')
# sin atlas: reutiliza imagen y material del .blend de origen
rep('nm_img = "tiny_human_v3d_head2_hair_albedo"\nif nm_img in bpy.data.images: bpy.data.images.remove(bpy.data.images[nm_img])',
    'nm_img = "tiny_human_v3d_head2_hair_albedo"\nif ATLAS and nm_img in bpy.data.images: bpy.data.images.remove(bpy.data.images[nm_img])')
rep('img = bpy.data.images.new(nm_img, NV * WC, HA, alpha=True)', 'if ATLAS:\n  img = bpy.data.images.new(nm_img, NV * WC, HA, alpha=True)\nelse:\n  img = bpy.data.images[nm_img]\nif ATLAS:\n  pass\nimg_unused = 0\nif ATLAS: img = bpy.data.images[nm_img]\nif False: img = None\nif ATLAS: img = img')
open("j_hair.py", "w", encoding="utf-8").write(s)
