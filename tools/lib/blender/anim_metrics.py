"""Metricas de calidad de animacion en Blender (Q1, Q2, Q4, Q5 y Q8 de T-019 §5).

Version bpy de game/addons/studio_lib/anim/anim_metrics.gd (AnimMetrics): mismos algoritmos,
mismos umbrales por defecto y MISMO JSON (schema_version 1; solo cambia "engine": "blender").
Prueba de equivalencia: tools/lib/blender/test_anim_metrics_bpy.py.

Uso (Blender con interfaz o sin ella: blender.exe -b fichero.blend --python mi_script.py):
    import sys; sys.path.insert(0, "tools/lib/blender")
    import anim_metrics as am
    m = am.AnimMetrics(["Hips", "LeftFoot", "RightFoot"])          # [] = todos los huesos
    m.sample_action(arm, action, root_velocity=(0, -1.2, 0))      # clip in place a 1,2 m/s (Blender: -Y)
    data = m.analyze({"feet": ["LeftFoot", "RightFoot"], "hips": "Hips", "loop_bones": ["Hips"]})
    print(m.to_json({...}))

Ejes: Blender (+Z arriba) se pasa a Godot (+Y arriba) como (x, y, z) -> (x, z, -y) antes de medir;
asi "altura" y plano de suelo XZ son los de Godot y los numeros coinciden con la version GDScript.
- root_start / root_velocity van en ejes de Blender (mundo). Avanzar «hacia delante» en Godot (-Z)
  equivale a +Y en Blender; un personaje que mira a -Y (rig_humanoid_game) avanza en -Y.
- Los offsets de marcadores (Q8) van en ejes locales del hueso en Blender (la rotacion de reposo del
  hueso cuenta); con huesos sin roll ni giro de reposo coinciden con los de Godot tras la conversion.
- Los frames se muestrean a rate_hz (120 por defecto) evaluando la accion con
  scene.frame_set(frame, subframe) a la fps de la escena: interpola como Blender, no usa solo las claves.
Configuracion: las mismas claves y valores por defecto que AnimMetrics.DEFAULT_CONFIG.
"""
import json
import math

import bpy
from mathutils import Matrix, Vector

SCHEMA_VERSION = 1
DEFAULT_SAMPLE_RATE_HZ = 120.0
DEFAULT_CONFIG = {
    "feet": [],
    "contact_height_tolerance_m": 0.02,
    "contact_max_speed_mps": 0.5,
    "min_contact_frames": 3,
    "skate_max_m": 0.02,
    "speed_error_max": 0.05,
    "min_moving_speed_mps": 0.05,
    "hips": "",
    "cycle_s": 0.0,
    "hip_extrema_per_cycle": 2,
    "hip_min_amplitude_m": 0.03,
    "hip_hysteresis_ratio": 0.1,
    "loop_bones": [],
    "loop_length_s": 0.0,
    "loop_max_deg": 0.5,
    "markers": [],
    "marker_tolerance_s": 1.0 / 30.0,
}
_ROUND = 0.0001


def _g(v):
    """Vector de Blender (Z arriba) -> tupla estilo Godot (Y arriba)."""
    return (v[0], v[2], -v[1])


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _xz_len(v):
    return math.hypot(v[0], v[2])


def _len3(v):
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def _r(v):
    """snappedf(v, 0.0001) de Godot."""
    return round(math.floor(v / _ROUND + 0.5) * _ROUND, 4)


def _skipped(reason):
    return {"evaluated": False, "pass": None, "reason": reason}


class AnimMetrics:
    def __init__(self, bone_names=None, rate_hz=DEFAULT_SAMPLE_RATE_HZ):
        self._requested = list(bone_names or [])
        self.sample_rate_hz = float(rate_hz)
        self.missing_bones = []
        self.clear()

    def clear(self):
        self._times = []
        self._root = []  # tupla estilo Godot
        self._world = {}  # hueso -> [Matrix mundo en Blender]
        self._origin = {}  # hueso -> [tupla estilo Godot del origen del hueso]
        self._local_rot = {}  # hueso -> [Quaternion local de la pose]

    # --- Captura ---------------------------------------------------------------------------------

    def frame_count(self):
        return len(self._times)

    def duration_s(self):
        return self._times[-1] - self._times[0] if len(self._times) > 1 else 0.0

    def _resolve(self, armature):
        names = self._requested or [b.name for b in armature.pose.bones]
        for n in names:
            if n in armature.pose.bones:
                self._world[n], self._origin[n], self._local_rot[n] = [], [], []
            else:
                self.missing_bones.append(n)

    def capture(self, armature, time_s, root_offset=(0.0, 0.0, 0.0)):
        """Anota el frame ya evaluado de la escena. root_offset: traslacion de la raiz en mundo Blender."""
        if not self._world:
            self._resolve(armature)
        root = Matrix.Translation(Vector(root_offset))
        self._times.append(time_s)
        self._root.append(_g(Vector(root_offset)))
        for n in self._world:
            pb = armature.pose.bones[n]
            m = root @ armature.matrix_world @ pb.matrix
            self._world[n].append(m.copy())
            self._origin[n].append(_g(m.translation))
            self._local_rot[n].append(pb.matrix_basis.to_quaternion())

    def sample_action(self, armature, action=None, root_start=(0.0, 0.0, 0.0), root_velocity=(0.0, 0.0, 0.0),
                      length_s=None, scene=None):
        """Evalua la accion de 0 a su duracion (ambos incluidos) a sample_rate_hz. Mismos tiempos que
        AnimMetrics.sample_animation: frame*paso mientras frame*paso < length - 1e-6, y length al final.
        La raiz avanza a root_velocity (ejes de Blender) desde root_start. Devuelve los frames anotados."""
        scene = scene or bpy.context.scene
        fps = scene.render.fps / scene.render.fps_base
        ad = armature.animation_data or armature.animation_data_create()
        prev_action, prev_frame = ad.action, scene.frame_current
        if action is not None:
            ad.action = action
        act = ad.action
        if act is None:
            raise RuntimeError("anim_metrics: el armature no tiene accion")
        f0, f1 = act.frame_range
        length = float(length_s) if length_s is not None else (f1 - f0) / fps
        step = 1.0 / self.sample_rate_hz
        times, k = [], 0
        while k * step < length - 1e-6:
            times.append(k * step)
            k += 1
        times.append(length)
        rs, rv = Vector(root_start), Vector(root_velocity)
        try:
            for t in times:
                fl = f0 + t * fps
                fi = math.floor(fl + 1e-9)
                scene.frame_set(int(fi), subframe=max(0.0, fl - fi))
                bpy.context.view_layer.update()
                self.capture(armature, t, tuple(rs + rv * t))
        finally:
            ad.action = prev_action
            scene.frame_set(prev_frame)
        return len(times)

    # --- Analisis --------------------------------------------------------------------------------

    def analyze(self, config=None):
        c = dict(DEFAULT_CONFIG)
        c.update(config or {})
        res = {
            "tool": "anim_metrics",
            "schema_version": SCHEMA_VERSION,
            "engine": "blender",
            "sample_rate_hz": self.sample_rate_hz,
            "frames": self.frame_count(),
            "duration_s": _r(self.duration_s()),
            "q1_foot_skate": self._q1(c),
            "q2_speed_error": self._q2(c),
            "q4_hip_curve": self._q4(c),
            "q5_loop_continuity": self._q5(c),
            "q8_timing": self._q8(c),
        }
        overall = None
        for key in ("q1_foot_skate", "q2_speed_error", "q4_hip_curve", "q5_loop_continuity", "q8_timing"):
            mt = res[key]
            if mt["evaluated"]:
                overall = bool(mt["pass"]) and (overall is None or overall)
        res["pass"] = overall
        return res

    def to_json(self, config=None):
        return json.dumps(self.analyze(config), indent="\t")

    def save_json(self, path, config=None):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.to_json(config))

    def _contact_phases(self, foot, c):
        xs = self._origin[foot]
        n = len(xs)
        if n < 2:
            return []
        max_y = min(p[1] for p in xs) + float(c["contact_height_tolerance_m"])
        max_speed = float(c["contact_max_speed_mps"])
        min_frames = int(c["min_contact_frames"])
        phases, run_start = [], -1
        for i in range(n + 1):
            contact = False
            if i < n:
                j = i - 1 if i > 0 else 1
                p = xs[i]
                dt = abs(self._times[i] - self._times[j])
                speed = _xz_len(_sub(p, xs[j])) / dt if dt > 0.0 else 0.0
                contact = p[1] <= max_y and speed <= max_speed
            if contact and run_start < 0:
                run_start = i
            elif not contact and run_start >= 0:
                if i - run_start >= min_frames:
                    phases.append((run_start, i - 1))
                run_start = -1
        return phases

    def _q1(self, c):
        feet = c["feet"]
        thr = float(c["skate_max_m"])
        if not feet:
            return _skipped("no_feet")
        per_foot, worst, ok = {}, 0.0, True
        for foot in feet:
            if foot not in self._origin:
                per_foot[foot] = {"contacts": 0, "max_skate_m": None, "contact_ratio": 0.0, "reason": "unknown_bone"}
                ok = False
                continue
            xs = self._origin[foot]
            phases = self._contact_phases(foot, c)
            foot_max, contact_frames = 0.0, 0
            for a, b in phases:
                start = xs[a]
                contact_frames += b - a + 1
                for i in range(a, b + 1):
                    foot_max = max(foot_max, _xz_len(_sub(xs[i], start)))
            per_foot[foot] = {"contacts": len(phases), "max_skate_m": _r(foot_max),
                              "contact_ratio": _r(contact_frames / max(1.0, len(xs)))}
            worst = max(worst, foot_max)
            ok = ok and bool(phases) and foot_max <= thr
        return {"evaluated": True, "pass": ok, "threshold_m": thr, "max_skate_m": _r(worst), "feet": per_foot}

    def _q2(self, c):
        feet = c["feet"]
        if not feet:
            return _skipped("no_feet")
        implied = real = elapsed = 0.0
        for foot in feet:
            if foot not in self._origin:
                continue
            xs = self._origin[foot]
            for a, b in self._contact_phases(foot, c):
                for i in range(a + 1, b + 1):
                    rel = _sub(xs[i], self._root[i])
                    rel_prev = _sub(xs[i - 1], self._root[i - 1])
                    implied += _xz_len(_sub(rel, rel_prev))
                    real += _xz_len(_sub(self._root[i], self._root[i - 1]))
                    elapsed += self._times[i] - self._times[i - 1]
        if elapsed <= 0.0:
            return _skipped("no_contacts")
        real_mps, implied_mps = real / elapsed, implied / elapsed
        if real_mps < float(c["min_moving_speed_mps"]):
            return _skipped("not_moving")
        err = abs(implied_mps - real_mps) / real_mps
        thr = float(c["speed_error_max"])
        return {"evaluated": True, "pass": err <= thr, "threshold": thr,
                "real_mps": _r(real_mps), "implied_mps": _r(implied_mps), "error": _r(err)}

    @staticmethod
    def _count_extrema(ys, mid, band):
        states = []
        for y in ys:
            s = 1 if y > mid + band else (-1 if y < mid - band else 0)
            if s != 0 and (not states or states[-1] != s):
                states.append(s)
        if len(states) > 1 and states[0] == states[-1]:
            states.pop()
        return states.count(-1), states.count(1)

    def _q4(self, c):
        hips = c["hips"]
        if not hips:
            return _skipped("no_hips")
        if hips not in self._origin:
            return _skipped("unknown_bone")
        cycle = float(c["cycle_s"])
        times = self._times
        start_t = times[0] if times else 0.0
        feet = c["feet"]
        if feet and feet[0] in self._origin:
            phases = self._contact_phases(feet[0], c)
            if phases:
                start_t = times[phases[0][0]]
            if cycle <= 0.0 and len(phases) >= 2:
                cycle = (times[phases[-1][0]] - times[phases[0][0]]) / float(len(phases) - 1)
        if cycle <= 0.0:
            return _skipped("cycle_unknown")
        tol = 0.5 / self.sample_rate_hz
        if times[-1] < start_t + cycle - tol:
            start_t = times[0]
            if times[-1] < start_t + cycle - tol:
                return _skipped("capture_shorter_than_cycle")
        xs = self._origin[hips]
        ys, ts = [], []
        for i, t in enumerate(times):
            if start_t - tol <= t < start_t + cycle - tol:
                ys.append(xs[i][1])
                ts.append(t - start_t)
        y_min, y_max = min(ys), max(ys)
        amp = y_max - y_min
        minima, maxima = self._count_extrema(ys, (y_max + y_min) * 0.5, amp * 0.5 * float(c["hip_hysteresis_ratio"]))
        down_t, lowest = 0.0, math.inf
        for i, y in enumerate(ys):
            if ts[i] <= cycle * 0.5 and y < lowest:
                lowest, down_t = y, ts[i]
        wanted = int(c["hip_extrema_per_cycle"])
        min_amp = float(c["hip_min_amplitude_m"])
        return {"evaluated": True, "pass": minima == wanted and maxima == wanted and amp >= min_amp,
                "bone": hips, "cycle_s": _r(cycle), "minima": minima, "maxima": maxima,
                "amplitude_m": _r(amp), "min_amplitude_m": min_amp,
                "down_after_contact_s": _r(down_t), "down_phase_of_step": _r(down_t / (cycle * 0.5))}

    def _nearest_frame(self, t):
        best = 0
        for i, ti in enumerate(self._times):
            if abs(ti - t) < abs(self._times[best] - t):
                best = i
        return best

    def _q5(self, c):
        if len(self._times) < 2:
            return _skipped("too_few_frames")
        last = len(self._times) - 1
        loop_length = float(c["loop_length_s"])
        if loop_length > 0.0:
            last = self._nearest_frame(self._times[0] + loop_length)
            if abs(self._times[last] - self._times[0] - loop_length) > 1.0 / self.sample_rate_hz:
                return _skipped("capture_shorter_than_loop")
        bones = list(c["loop_bones"]) or list(self._local_rot.keys())
        worst_deg, worst_bone = 0.0, ""
        for b in bones:
            if b not in self._local_rot:
                continue
            rots = self._local_rot[b]
            d = rots[0].dot(rots[last])
            deg = math.degrees(math.acos(max(-1.0, min(1.0, d * d * 2.0 - 1.0))))  # Quaternion.angle_to
            if deg > worst_deg or not worst_bone:
                worst_deg, worst_bone = deg, b
        if not worst_bone:
            return _skipped("no_bones")
        thr = float(c["loop_max_deg"])
        return {"evaluated": True, "pass": worst_deg <= thr, "threshold_deg": thr,
                "max_deg": _r(worst_deg), "worst_bone": worst_bone,
                "compared_times_s": [_r(self._times[0]), _r(self._times[last])]}

    def _q8(self, c):
        markers = c["markers"]
        if not markers:
            return _skipped("no_markers")
        if len(self._times) < 3:
            return _skipped("too_few_frames")
        tol = float(c["marker_tolerance_s"])
        out, ok = {}, True
        for mk in markers:
            name = mk.get("name", "marker")
            bone = mk.get("bone", "")
            expected = float(mk.get("expected_s", 0.0))
            if bone not in self._world:
                out[name] = {"bone": bone, "expected_s": expected, "measured_s": None, "error_s": None,
                             "pass": False, "reason": "unknown_bone"}
                ok = False
                continue
            off = Vector(mk.get("offset", (0.0, 0.0, 0.0)))
            window = mk.get("window_s", [])
            ms = self._world[bone]
            best_speed, best_t = -1.0, 0.0
            for i in range(1, len(self._times) - 1):
                t = self._times[i] - self._times[0]
                if len(window) == 2 and (t < float(window[0]) or t > float(window[1])):
                    continue
                p_next = _sub(_g(ms[i + 1] @ off), self._root[i + 1])
                p_prev = _sub(_g(ms[i - 1] @ off), self._root[i - 1])
                speed = _len3(_sub(p_next, p_prev)) / (self._times[i + 1] - self._times[i - 1])
                if speed > best_speed:
                    best_speed, best_t = speed, t
            err = best_t - expected
            mok = abs(err) <= tol + 1e-6
            out[name] = {"bone": bone, "expected_s": expected, "measured_s": _r(best_t),
                         "error_s": _r(err), "pass": mok}
            ok = ok and mok
        return {"evaluated": True, "pass": ok, "tolerance_s": _r(tol), "markers": out}
