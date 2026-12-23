"""T-391 can_0417: constantes compartidas por la textura (numpy) y el modelo (bpy). Ejes de Blender, metros."""
import math
N = 24                       # segmentos del cuerpo
H = 0.113                    # alto del cuerpo (FDA 300x407)
# anillos exteriores de abajo arriba: (nombre, z, radio)
RINGS = [("A", 0.0, 0.0355), ("B", 0.0011, 0.0391), ("C", 0.0030, 0.0381), ("G1", 0.0165, 0.0366), ("M1", 0.0380, 0.0375),
         ("M2", 0.0565, 0.0375), ("M3", 0.0750, 0.0375), ("G2", 0.0965, 0.0366), ("F", 0.1100, 0.0392), ("H", 0.1130, 0.0384)]
J_R, J_Z = 0.0340, 0.1127    # borde de corte del abrelatas
FL_R, FL_Z = 0.0342, 0.0030  # fondo interior
BASE_CENTER_Z = 0.0008
HINGE_Y = J_R * math.sin(math.radians(60))   # cuerda de la bisagra (y) a z = J_Z
HINGE_ROWS = (4, 8)          # indices de J (15 grados cada uno): 60..120 grados, +Y
LID_OPEN_DEG = 93.0          # angulo base de apertura; el pliegue suma +FOLD_DEG a la mitad lejana
FOLD_DEG = 9.0
ATLAS = 1024
WALL_ROWS = 480
INWALL = (480, 672)
TILE_Y = 800
TILE_CX = {"base": 128, "floor": 384, "lid_in": 640, "lid_out": 896}
TILE_R = 124
PXM = 3380.0                 # px por metro en los discos
HANDLE_ROWS = (928, 1024)
LABEL_Z = (0.0215, 0.0915)
LABEL_ROWS = (int(round(WALL_ROWS * (1 - LABEL_Z[1] / H))), int(round(WALL_ROWS * (1 - LABEL_Z[0] / H))))  # (91, 389)
DENT_ANG, DENT_Z, DENT_DEPTH = 225.0, 0.0565, 0.0045   # pisoton
SEAMDENT_ANG, SEAMDENT_DEPTH = 195.0, 0.0025
FLAP_ANG = 301.0
HOLE_Z = 0.1000
GRIP_Z = 0.174


def z_to_row(z):
    return WALL_ROWS * (1 - z / H)


def wall_v(z):
    return 1 - z_to_row(z) / ATLAS


def inwall_v(z):
    r = INWALL[0] + (J_Z - z) / (J_Z - FL_Z) * (INWALL[1] - INWALL[0])
    return 1 - r / ATLAS
