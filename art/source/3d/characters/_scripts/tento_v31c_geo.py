# Tento v3 concept v3 (A8e) — shared geometry constants. exec() from 01/02. Facing -Y, up +Z, +X = character left (bad leg).
# Brief T-037.A8c: 1.40 m tall, hip 0.46, arms <= 0.30 visible, flat palas at chin height, flat narrow feet, wedge skull <= 60% shoulders.
import math
from mathutils import Vector, Matrix

# torso loft (z, cx, cy, rx, ry, roll_deg)  roll<0 raises +x (left hip +0.04, trunk leaning right 8deg)
TORSO = [
    (0.365, 0.05, 0.14, 0.09, 0.09, -7),   # v3.1: belly hem +0.055 m, rounded (U, not V)
    (0.385, 0.05, 0.14, 0.165, 0.15, -7),
    (0.42, 0.05, 0.135, 0.21, 0.19, -7),
    (0.48, 0.04, 0.13, 0.235, 0.215, -7),
    (0.62, 0.01, 0.10, 0.275, 0.250, -4),
    (0.78, -0.02, 0.05, 0.305, 0.275, 0),
    (0.94, -0.05, -0.01, 0.325, 0.290, 2),
    (1.04, -0.07, -0.04, 0.312, 0.280, 3),
    (1.075, -0.07, -0.035, 0.285, 0.265, 3),   # v3.1: shoulder shelf top
    (1.125, -0.04, -0.025, 0.135, 0.215, 3),   # step 0.05 m: dome <= 0.36 m wide
    (1.22, -0.04, -0.03, 0.140, 0.222, 3),
    (1.32, -0.05, 0.02, 0.105, 0.140, 2),
]
# head / snout cone: nape -> tip (continuous wedge, no step). snout (last 0.32 m) ~5 deg down
HEAD_PTS = [(0, 0.03, 1.18), (0, -0.12, 1.145), (0, -0.30, 1.09), (0, -0.48, 1.045), (0, -0.64, 1.03), (0, -0.80, 1.017)]
HEAD_R = [0.190, 0.160, 0.128, 0.094, 0.062, 0.032]
HEAD_SX, HEAD_SZ = 0.94, 0.88
NOSE_C = (0.0, -0.795, 1.017)
EYE_ORG = (0.0, -0.40, 1.075)

def pala_basis(sx, ydir, nrm, roll_deg):
    y = Vector(ydir).normalized()
    z0 = Vector(nrm); z0 = (z0 - y * z0.dot(y)).normalized()
    R = Matrix.Rotation(math.radians(roll_deg) * sx, 3, y)
    return y, (R @ z0).normalized()
# spades: centre, claw direction (forward, out, a bit down), palm normal (out+back, turned 40deg), roll
_yl, _zl = pala_basis(1, (0.36, -0.36, -0.86), (0.64, 0.77, 0.0), 8)     # v3.1: hand hangs out of the flank, fan of claws open to front and back
_yr, _zr = pala_basis(-1, (-0.36, -0.36, -0.86), (-0.64, 0.77, 0.0), 8)
# A8j (Carla, B): pala centre x ~0.40, forearm 28 deg below horizontal (front view), outer ARM_PTS point stays on the 53 deg line from the shoulder
def _arm(s, O, Px, Pz_off=0.0):
    """O outer point (x,y,z) on 53deg line; forearm O->E at 28deg in the x-z plane; E = P - y*0.045 (tube end); returns pala centre P"""
    yv = Vector((0.36 * s, -0.36, -0.86)).normalized(); Ex = Px - yv.x * 0.045 * 1.0
    Ez = O[2] - math.tan(math.radians(28.0)) * abs(Ex - O[0]) * 1.0
    return (Px, -0.15, Ez + 0.045 * yv.z)
_PL = _arm(1, (0.28, -0.07, 0.82), 0.40); _PR = _arm(-1, (-0.29, -0.07, 0.81), -0.40)
SPD = {1: (_PL, tuple(_yl), tuple(_zl)),
       -1: (_PR, tuple(_yr), tuple(_zr))}
PLATE = (0.100, 0.058, 0.022)   # pala plate radii: width 0.20, length 0.116 (+0.06 claws = 0.176), thick 0.044
ARM_PTS = {1: [(0.16, -0.02, 0.98), (0.28, -0.07, 0.82)], -1: [(-0.16, -0.02, 0.98), (-0.29, -0.07, 0.81)]}   # A8j: outer point unchanged (53 deg); the 28 deg forearm slope comes from the spade position

# legs
HIP_L = (0.17, 0.07, 0.50); KNEE_L = (0.20, 0.15, 0.30); ANK_L = (0.222, 0.232, 0.150)     # left: rigid, splinted, dragging
HIP_R = (-0.17, 0.08, 0.46); KNEE_R = (-0.185, -0.05, 0.26); ANK_R = (-0.19, 0.00, 0.048)  # right: bears weight
FOOT = {1: (Vector(ANK_L), Vector((0.0, -0.78, -0.62)).normalized()),
        -1: (Vector(ANK_R), Vector((-0.30, -0.954, 0.0)).normalized())}   # v3.1: right foot turned out 17 deg so 5 toes read from the front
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
        b = A + f * 0.10 + X * ((k - 2) * 0.030) - up * 0.026
        t = b + f * (0.075 - abs(k - 2) * 0.006) + X * ((k - 2) * 0.007)   # v3.1: splayed toes, gaps between them
        out.append((b, t))
    return out
