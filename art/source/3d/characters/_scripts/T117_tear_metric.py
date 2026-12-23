"""T-117: metrica de «desgarro» del hombro. Lee los .npy de t117_measure (rest + frames) y, para pares de vertices
vecinos en reposo (< 2 cm, incluye duplicados de costura UV), mide cuanto cambia su distancia en la pose.
Salida: por lado (R/L) y clip, maximo y percentil 99 de |d_pose - d_rest| en mm, y cuantos pares > 15 mm.
Uso (Python normal o dentro de Blender): python T117_tear_metric.py <prefijo>  (prefijo de before/after)."""
import sys
import numpy as np
from mathutils import kdtree


def metric(prefix, mesh="Tento_game", radius=0.02):
    rest = np.load(prefix + "_rest.npy", allow_pickle=True).item()[mesh]
    data = np.load(prefix + "_data.npy", allow_pickle=True).item()
    kd = kdtree.KDTree(len(rest))
    for i, p in enumerate(rest):
        kd.insert(p, i)
    kd.balance()
    zone = (rest[:, 2] > 0.8) & (rest[:, 2] < 1.25) & (np.abs(rest[:, 0]) > 0.1)
    pairs = []
    for i in np.where(zone)[0]:
        for (_, j, d) in kd.find_range(rest[i], radius):
            if j > i and zone[j]:
                pairs.append((i, j))
    pairs = np.array(pairs)
    d0 = np.linalg.norm(rest[pairs[:, 0]] - rest[pairs[:, 1]], axis=1)
    side = np.where(rest[pairs[:, 0], 0] < 0, "R", "L")
    out = {}
    for clip, (frames, d) in data.items():
        dev = np.zeros(len(pairs))
        for fr in frames:
            V = d[fr]["verts"][mesh]
            dd = np.linalg.norm(V[pairs[:, 0]] - V[pairs[:, 1]], axis=1)
            dev = np.maximum(dev, np.abs(dd - d0))
        for s in ("R", "L"):
            m = side == s
            out[(clip, s)] = (m.sum(), round(float(dev[m].max()) * 1000, 1), round(float(np.percentile(dev[m], 99)) * 1000, 1), int((dev[m] > 0.015).sum()))
    return out


def metric_edges(prefix, mesh="Tento_game"):
    """Igual, pero sobre las ARISTAS reales de la malla (no sobre vecinos por distancia: la cabeza se solapa con el hombro
    en una sola malla y dos capas cercanas pueden separarse sin que sea un desgarro). Cambio de longitud relativo y absoluto."""
    rest = np.load(prefix + "_rest.npy", allow_pickle=True).item()[mesh]
    data = np.load(prefix + "_data.npy", allow_pickle=True).item()
    E = np.load(prefix + "_edges.npy")
    zone = (rest[:, 2] > 0.8) & (rest[:, 2] < 1.25) & (np.abs(rest[:, 0]) > 0.1)
    E = E[zone[E[:, 0]] & zone[E[:, 1]]]
    d0 = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)
    side = np.where(rest[E[:, 0], 0] < 0, "R", "L")
    out = {}
    for clip, (frames, d) in data.items():
        dev = np.zeros(len(E))
        ratio = np.zeros(len(E))
        for fr in frames:
            V = d[fr]["verts"][mesh]
            dd = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
            dev = np.maximum(dev, np.abs(dd - d0))
            ratio = np.maximum(ratio, dd / np.maximum(d0, 1e-4))
        for s in ("R", "L"):
            m = side == s
            out[(clip, s)] = (int(m.sum()), round(float(dev[m].max()) * 1000, 1), round(float(np.percentile(dev[m], 99)) * 1000, 1), int((dev[m] > 0.015).sum()), round(float(np.percentile(ratio[m], 99)), 2), round(float(ratio[m].max()), 2))
    return out


if __name__ == "__main__":
    for k, v in metric(sys.argv[1]).items():
        print("TEAR", k, "pares %d max %.1f mm p99 %.1f mm >15mm: %d" % v)
