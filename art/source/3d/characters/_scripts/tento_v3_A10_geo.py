# Tento v3 concept v3 (A8e) — shared geometry constants. exec() from 01/02. Facing -Y, up +Z, +X = character left (bad leg).
# Brief T-037.A8c: 1.40 m tall, hip 0.46, arms <= 0.30 visible, flat palas at chin height, flat narrow feet, wedge skull <= 60% shoulders.
import math
from mathutils import Vector, Matrix

# torso loft (z, cx, cy, rx, ry, roll_deg)  roll<0 raises +x (left hip +0.04, trunk leaning right 8deg)
TORSO = [
    (0.31, 0.05, 0.14, 0.10, 0.10, -7),
    (0.38, 0.05, 0.14, 0.19, 0.17, -7),
    (0.48, 0.04, 0.13, 0.235, 0.215, -7),
    (0.62, 0.01, 0.10, 0.275, 0.250, -4),
    (0.78, -0.02, 0.05, 0.305, 0.275, 0),
    (0.94, -0.05, -0.01, 0.325, 0.290, 2),
    (1.08, -0.07, -0.04, 0.308, 0.280, 3),
    (1.20, -0.07, -0.03, 0.205, 0.225, 3),
    (1.32, -0.06, 0.02, 0.110, 0.140, 2),
]
# head / snout cone: nape -> tip (continuous wedge, no step). snout (last 0.32 m) ~5 deg down
HEAD_PTS = [(0, 0.03, 1.18), (0, -0.12, 1.145), (0, -0.30, 1.09), (0, -0.48, 1.045), (0, -0.64, 1.03), (0, -0.80, 1.017)]
HEAD_R = [0.190, 0.160, 0.128, 0.094, 0.062, 0.032]
HEAD_SX, HEAD_SZ = 0.95, 0.88
NOSE_C = (0.0, -0.795, 1.017)
EYE_ORG = (0.0, -0.40, 1.075)

def pala_basis(sx, ydir, nrm, roll_deg):
    y = Vector(ydir).normalized()
    z0 = Vector(nrm); z0 = (z0 - y * z0.dot(y)).normalized()
    R = Matrix.Rotation(math.radians(roll_deg) * sx, 3, y)
    return y, (R @ z0).normalized()
# spades: centre, claw direction (forward, out, a bit down), palm normal (out+back, turned 40deg), roll
_yl, _zl = pala_basis(1, (0.80, -0.58, -0.12), (0.58, 0.80, 0.0), 12)
_yr, _zr = pala_basis(-1, (-0.80, -0.58, -0.12), (-0.58, 0.80, 0.0), 12)
SPD = {1: ((0.355, -0.19, 0.90), tuple(_yl), tuple(_zl)),
       -1: ((-0.375, -0.19, 0.88), tuple(_yr), tuple(_zr))}
PLATE = (0.100, 0.058, 0.022)   # pala plate radii: width 0.20, length 0.116 (+0.06 claws = 0.176), thick 0.044
ARM_PTS = {1: [(0.16, -0.02, 0.98), (0.26, -0.11, 0.93)], -1: [(-0.16, -0.02, 0.98), (-0.27, -0.11, 0.94)]}

# legs
HIP_L = (0.17, 0.07, 0.50); KNEE_L = (0.20, 0.15, 0.30); ANK_L = (0.222, 0.232, 0.125)     # left: rigid, splinted, dragging
HIP_R = (-0.17, 0.08, 0.46); KNEE_R = (-0.185, -0.05, 0.26); ANK_R = (-0.19, 0.00, 0.048)  # right: bears weight
FOOT = {1: (Vector(ANK_L), Vector((0.0, -0.78, -0.62)).normalized()),
        -1: (Vector(ANK_R), Vector((-0.10, -0.995, 0.0)).normalized())}
def foot_basis(s):
    A, f = FOOT[s]
    return basis_(f, (0, 0, 1))
def basis_(ydir, znorm):
    y = Vector(ydir).normalized(); z = Vector(znorm); z = (z - y * z.dot(y)).normalized(); x = y.cross(z).normalized()
    return Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))
def toe_tips(s):
    """list of (base, tip) per toe in world space"""
    A, f = FOOT[s]; M = foot_basis(s); up = M @ Vector((0, 0, 1)); X = M @ Vector((1, 0, 0))
    out = []
    for k in range(5):
        b = A + f * 0.10 + X * ((k - 2) * 0.0215) - up * 0.026
        t = b + f * (0.075 - abs(k - 2) * 0.006)
        out.append((b, t))
    return out
