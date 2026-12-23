# genera j_hair.py (variante parametrizada de e_hair.py) a partir de la copia: ficheros .py editados, no heredoc con python -
import re
s = open("e_hair.py", encoding="utf-8").read()
s = s.replace('sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5e2")\nfrom e_common import *',
              'sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.5j")\nfrom e_common import *')
s = s.replace('TESTM = bool(os.environ.get("E2_TEST")); TEXD = (LAB + "/test_tex") if TESTM else TEX',
              'TESTM = bool(os.environ.get("E2_TEST")); TEXD = (LAB + "/test_tex") if TESTM else TEX\nSRC = os.environ.get("J_SRC", CH + "/tiny_human_v3d_head2.blend"); OUT = os.environ.get("J_OUT", LAB + "/hair_test.blend")\nLIFTM = float(os.environ.get("J_LIFTM", "1")); LIFT0 = float(os.environ.get("J_LIFT0", "0.06")); ATLAS = os.environ.get("J_ATLAS", "0") == "1"')
s = s.replace('bpy.ops.wm.open_mainfile(filepath=LAB + ("/stageS_test.blend" if TESTM else "/stageS.blend"))', 'bpy.ops.wm.open_mainfile(filepath=SRC)')
open("j_hair.py", "w", encoding="utf-8").write(s)
