# Tento v2 - T-021.A1c - capturas de comprobacion. Reutiliza las funciones de A1b_03 (turnaround,
# gamecam, gamecam_face, face_closeups, flag_pixels) con el prefijo T-021.A1c_.
# Relanzable sobre el .blend guardado (L-018): exec de este fichero y luego, por ejemplo,
#   face_closeups(); gamecam_face('open', 0, '34front'); turnaround('color'); gamecam('covered', 180, 'covered_back')
import re
_src = open(r"./art/source/3d/characters/_scripts/tento_v2_A1b_03_preview.py", encoding='utf-8').read()
_src = _src.replace("PFX = 'T-021.A1b_'", "PFX = 'T-021.A1c_'")
exec(_src)


def set_prefix(p):
    global PFX
    PFX = p
