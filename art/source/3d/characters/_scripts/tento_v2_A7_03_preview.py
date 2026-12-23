# Tento v2 - T-021.A7 - capturas de revision del modelo de detalle (Paco).
# Reutiliza las funciones de A1b_03 (turnaround, gamecam, gamecam_face, face_closeups, flag_pixels)
# con el prefijo T-021.A7_. Relanzable sobre mole_v2.blend (L-018):
#   exec(open(r"./art/source/3d/characters/_scripts/tento_v2_A7_03_preview.py", encoding='utf-8').read())
#   turnaround('color'); turnaround('matcap'); gamecam('covered', 180, 'covered_back')
#   gamecam('covered', 135, 'covered_34back'); face_closeups(); gamecam_face('open', 0, '34front')
#   cleanup_preview()
_src = open(r"./art/source/3d/characters/_scripts/tento_v2_A1b_03_preview.py", encoding='utf-8').read()
_src = _src.replace("PFX = 'T-021.A1b_'", "PFX = 'T-021.A7_'")
exec(_src)
