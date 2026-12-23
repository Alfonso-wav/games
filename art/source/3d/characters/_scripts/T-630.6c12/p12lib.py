# T-630.6c12 libreria: cinematica propia (FK en mm, espacio armature), IK de 2 huesos, colocacion de la barrena y aplicacion al rig.
import sys, math, random, json, os
sys.path.insert(0, "./art/source/3d/characters/_scripts/T-630.6c10")
from c10lib import *
from mathutils import Matrix, Vector, Quaternion, Euler

rig = bpy.data.objects['TinyHuman_body.rig']
OFF = rig.matrix_world.translation * 1000.0       # armature -> mundo (mm)
RX = lambda a: Matrix.Rotation(math.radians(a), 3, 'X')
RY = lambda a: Matrix.Rotation(math.radians(a), 3, 'Y')
RZ = lambda a: Matrix.Rotation(math.radians(a), 3, 'Z')
FING = ('thumb', 'index', 'middle', 'ring', 'pinky')


class Skel:
    def __init__(self):
        self.R = {}; self.par = {}; self.len = {}; self.B = {}
        for b in rig.data.bones:
            m = b.matrix_local.copy(); m.translation = m.translation * 1000.0
            self.R[b.name] = m; self.par[b.name] = b.parent.name if b.parent else None; self.len[b.name] = b.length * 1000.0
        self.Rel = {n: (self.R[p].inverted() @ self.R[n] if p else self.R[n].copy()) for n, p in self.par.items()}
        for pb in rig.pose.bones:
            m = pb.matrix_basis.copy(); m.translation = m.translation * 1000.0; self.B[pb.name] = m

    def pose(self, n, c):
        if n in c: return c[n]
        p = self.par[n]
        P = (self.pose(p, c) if p else Matrix.Identity(4)) @ self.Rel[n] @ self.B[n]
        c[n] = P; return P

    def set_rot(self, n, Rd3):
        """Fija la orientacion mundo (armature) del hueso n, dada la pose actual de su padre."""
        c = {}; Pp = self.pose(self.par[n], c) if self.par[n] else Matrix.Identity(4)
        A = (Pp @ self.Rel[n]).to_3x3(); B3 = A.inverted() @ Rd3
        B = B3.to_4x4(); B.translation = self.B[n].translation; self.B[n] = B

    def turn(self, n, R3):
        """Gira el hueso n con R3 (en ejes armature) sobre su cabeza; los hijos le siguen."""
        c = {}; P3 = self.pose(n, c).to_3x3(); self.set_rot(n, R3 @ P3)

    def shift(self, n, delta):
        """Traslada n (delta en mm, ejes armature)."""
        c = {}; Pp = self.pose(self.par[n], c) if self.par[n] else Matrix.Identity(4)
        A = (Pp @ self.Rel[n]).to_3x3(); B = self.B[n].copy(); B.translation = A.inverted() @ Vector(delta); self.B[n] = B

    def head(self, n, c=None):
        c = {} if c is None else c; return self.pose(n, c).translation.copy()

    def tail(self, n, c=None):
        c = {} if c is None else c; return self.pose(n, c) @ Vector((0, self.len[n], 0))


def frame(y, x_hint):
    y = Vector(y).normalized(); x = Vector(x_hint) - y * Vector(x_hint).dot(y)
    if x.length < 1e-6: x = Vector((1, 0, 0)) - y * y.x
    x.normalize(); z = x.cross(y).normalized()
    return Matrix((x, y, z)).transposed()      # columnas x,y,z


def two_bone(S, b1, b2, T, hint, swing=0.0, xsign=None):
    """IK analitica: b1 (cabeza fija) y b2 hacia T (punta de b2). hint = direccion preferida del codo/rodilla. Devuelve (codo, alcanzado)."""
    c = {}; Sp = S.pose(b1, c).translation.copy(); L1, L2 = S.len[b1], S.len[b2]
    v = Vector(T) - Sp; d = v.length; u = v / d; dd = min(max(d, abs(L1 - L2) + 0.05), (L1 + L2) * 0.995)
    a = (L1 * L1 - L2 * L2 + dd * dd) / (2 * dd); h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    n0 = Vector(hint) - u * Vector(hint).dot(u)
    if n0.length < 1e-6: n0 = Vector((0, 0, 1)).cross(u)
    n0.normalize(); n = Matrix.Rotation(math.radians(swing), 3, u) @ n0
    E = Sp + u * a + n * h; W = Sp + u * dd
    u1 = (E - Sp).normalized(); u2 = (W - E).normalized(); m = u1.cross(u2)
    if m.length < 1e-6: m = n.cross(u1)
    m.normalize()
    if xsign is None:
        r = S.R[b1].to_3x3().col[0]; xsign = 1.0 if m.dot(r) >= 0 else -1.0
    m = m * xsign
    S.set_rot(b1, frame(u1, m))
    S.set_rot(b2, frame(u2, m))
    return E, d <= (L1 + L2) * 0.995


# ---------- barrena ----------
def drill_R(psi, pitch, roll=0.0):
    d = Vector((math.sin(math.radians(psi)) * math.cos(math.radians(pitch)), -math.cos(math.radians(psi)) * math.cos(math.radians(pitch)), -math.sin(math.radians(pitch))))
    u = (Vector((0, 0, 1)) - d * d.z).normalized(); u = Matrix.Rotation(math.radians(roll), 3, d) @ u
    yw = -d; zw = u; xw = yw.cross(zw)
    return Matrix((xw, yw, zw)).transposed(), d


def drill_place(root, butt_mm, psi, pitch, roll):
    R, d = drill_R(psi, pitch, roll)
    loc = Vector(butt_mm) - R @ Vector((0, 7.0, 0))
    M = R.to_4x4(); M.translation = loc * MM
    root.matrix_world = M; bpy.context.view_layer.update()
    return R, loc


def to_world_local(R, loc, p):
    """punto local de la barrena (mm) -> mundo (mm)"""
    return loc + R @ Vector(p)


# ---------- aplicar al rig ----------
def apply_pose(S, act_name='use_pose', frame_n=1):
    act = bpy.data.actions.new(act_name); rig.animation_data_create(); rig.animation_data.action = act
    try:
        if hasattr(act, 'slots') and len(act.slots): rig.animation_data.action_slot = act.slots[0]
    except Exception as e: print('[W] slot', e)
    for pb in rig.pose.bones:
        B = S.B[pb.name]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = B.to_quaternion(); pb.location = B.translation / 1000.0; pb.scale = (1, 1, 1)
        pb.keyframe_insert('rotation_quaternion', frame=frame_n); pb.keyframe_insert('location', frame=frame_n)
    bpy.context.view_layer.update()
