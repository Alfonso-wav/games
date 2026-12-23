"""T-628.3h - arreglos de GEOMETRIA del exterior de la casa antes del pase PBR (house_exterior_pbr.py).

Blender SIN interfaz, reentrante (se puede repetir sobre el mismo .blend sin acumular cambios):
  FIX_OUT=<ruta .blend de salida> blender.exe -b <house_exterior.blend> --python house_exterior_fix_3h.py
  (si FIX_OUT no existe no guarda: solo informa; FIX_DRY=1 no toca nada y lista los solapes)

1) Caras coplanares solapadas (L-433): cuadrados negros en las esquinas de los marcos de ventana (walnut.x/walnut.z y
   burnt/walnut.z con distancia 0 mm), remates del porche (oak.y sobre stone2) y tiras de solape de las tablas (clap.*).
   Se buscan caras axiales con la misma normal, a menos de 0.5 mm una de otra, de PIEZAS distintas (componente conexo, aunque
   sean del mismo objeto), cuyo rectangulo comun mida mas de 3 mm en los dos lados. De cada pareja se hunde 1.5 mm la de menor
   prioridad; si hay cadenas (A sobre B sobre C) cada nivel se hunde 1.5 mm mas. Prioridad (de arriba abajo): capas de
   acabado (patina, soot, stain, clap_rot), madera de marcos y puertas (walnut, oak, copper...), tablas y resto, burnt, stone2.
   Desplazamiento por eje de cada vertice, sin sumar: las esquinas no se cancelan ni se multiplican.
2) Hueco del zocalo de piedra a la izquierda de la escalera del porche (x -2.47..-2.125, y -4.51..-4.18, z 0..0.6): faltaba el
   tramo de tres sillares entre el ultimo bloque de cada hilada y el bloque de la escalera. Se copian los 3 sillares vecinos
   (misma geometria biselada) estirados al ancho del hueco y 3 mm adelantados (sin caras coplanares con el vecino). Marca:
   marca en el texto 'fix3h' del .blend (no en propiedades del objeto: saldria como extras del .glb).
"""
import bpy
import bmesh
import os
import collections
from mathutils import Vector

STEP = 0.0015
BIN = 0.0005
SAME_OK = ('clap', 'burnt')      # tablas solapadas entre si (<0.7 mm, tapadas): no se tocan, solo cruces entre tipos
MAXD = 6
SKIP = ('terrain', 'dirt', 'water', 'fogvol', 'steam', 'glass', 'win_', 'fire', 'gas', 'dial')
RANK = {'patina': 5, 'soot': 5, 'stain': 5, 'clap_rot': 5, 'walnut': 4, 'oak': 4, 'copper': 4, 'brass': 4, 'iron': 4, 'rust': 4,
        'burnt': 1, 'stone2': 0}


def marca(nombre, poner=False):
    """Marcas de reentrada en un bloque de texto del .blend (no en propiedades de objeto: saldrian como extras del .glb)."""
    t = bpy.data.texts.get('fix3h') or bpy.data.texts.new('fix3h')
    if poner:
        if nombre not in t.as_string().split():
            t.write(nombre + chr(10))
        return True
    return nombre in t.as_string().split()


def key(ob):
    return ob.name.split('.')[0]


def components(bm):
    comp = {}
    for f0 in bm.faces:
        if f0.index in comp:
            continue
        comp[f0.index] = f0.index
        st = [f0]
        while st:
            f = st.pop()
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in comp:
                        comp[g.index] = f0.index
                        st.append(g)
    return comp


def fill_gap():
    ob = bpy.data.objects['stone2']
    if marca('gap'):
        print('HUECO ya cerrado')
        return 0
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    comp = components(bm)
    byc = collections.defaultdict(list)
    for f in bm.faces:
        byc[comp[f.index]].append(f)
    rows = []
    for cid, fs in byc.items():
        vs = {v for f in fs for v in f.verts}
        mn = [min(v.co[i] for v in vs) for i in range(3)]
        mx = [max(v.co[i] for v in vs) for i in range(3)]
        if -2.5 < mx[0] < -2.38 and -4.6 < mn[1] and mx[1] < -4.15 and mx[2] < 0.62 and mx[0] - mn[0] > 0.4 and mx[0] - mn[0] < 1.0:
            rows.append((mn, mx, fs))
    print('HUECO vecinos', len(rows))
    if len(rows) != 3:
        bm.free()
        raise SystemExit('No encuentro los 3 sillares vecinos del hueco: ' + str([(r[0], r[1]) for r in rows]))
    nx1 = -2.105
    for mn, mx, fs in rows:
        r = bmesh.ops.duplicate(bm, geom=list(fs) + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts}))
        nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]
        nx0 = mx[0] - 0.03
        for v in nv:
            t = (v.co.x - mn[0]) / (mx[0] - mn[0])
            v.co.x = nx0 + t * (nx1 - nx0)
            v.co.y -= 0.003
    bm.to_mesh(ob.data)
    bm.free()
    marca('gap', True)
    return 3


def collect():
    groups = collections.defaultdict(list)
    info = {}
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.name.startswith(SKIP):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.faces.ensure_lookup_table()
        comp = components(bm)
        M = ob.matrix_world
        M3 = M.to_3x3()
        rk = RANK.get(key(ob), 2)
        for f in bm.faces:
            n = (M3 @ f.normal).normalized()
            ax = max(range(3), key=lambda i: abs(n[i]))
            if abs(n[ax]) < .99:
                continue
            pts = [M @ v.co for v in f.verts]
            o = [i for i in range(3) if i != ax]
            r = (min(p[o[0]] for p in pts), max(p[o[0]] for p in pts), min(p[o[1]] for p in pts), max(p[o[1]] for p in pts))
            c = sum(p[ax] for p in pts) / len(pts)
            fid = (ob.name, f.index)
            info[fid] = dict(ax=ax, sg=1 if n[ax] > 0 else -1, rank=(rk, ob.name, comp[f.index], f.index), comp=(ob.name, comp[f.index]))
            groups[(ax, n[ax] > 0, round(c / BIN))].append((fid, r))
        bm.free()
    above = collections.defaultdict(set)       # cara -> caras que la tapan
    for (ax, sg, k), lst in groups.items():
        cand = lst + groups.get((ax, sg, k + 1), [])
        for i, (fa, ra) in enumerate(lst):
            for fb, rb in cand:
                if fa == fb or info[fa]['comp'] == info[fb]['comp']:
                    continue
                if key(bpy.data.objects[fa[0]]) == key(bpy.data.objects[fb[0]]) and key(bpy.data.objects[fa[0]]) in SAME_OK:
                    continue
                if (fb, rb) in lst and lst.index((fb, rb)) <= i:
                    continue
                w = min(ra[1], rb[1]) - max(ra[0], rb[0])
                h = min(ra[3], rb[3]) - max(ra[2], rb[2])
                if w > .003 and h > .003:
                    lo, hi = (fa, fb) if info[fa]['rank'] < info[fb]['rank'] else (fb, fa)
                    above[lo].add(hi)
    depth = {}
    for fid in sorted(info, key=lambda x: info[x]['rank'], reverse=True):      # de arriba (rank alto) a abajo
        if fid in above:
            depth[fid] = min(MAXD, 1 + max(depth.get(h, 0) for h in above[fid]))
    return depth, info


def nudge(depth, info):
    byob = collections.defaultdict(dict)
    for (name, fi), d in depth.items():
        byob[name][fi] = d
    for name, fd in byob.items():
        ob = bpy.data.objects[name]
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.faces.ensure_lookup_table()
        M3i = ob.matrix_world.to_3x3().inverted()
        disp = {}
        for fi, d in fd.items():
            inf = info[(name, fi)]
            for v in bm.faces[fi].verts:
                cur = disp.setdefault(v.index, {})
                val = -inf['sg'] * d * STEP
                if inf['ax'] not in cur or abs(val) > abs(cur[inf['ax']]):
                    cur[inf['ax']] = val
        bm.verts.ensure_lookup_table()
        for vi, dd in disp.items():
            w = Vector((dd.get(0, 0.0), dd.get(1, 0.0), dd.get(2, 0.0)))
            bm.verts[vi].co += M3i @ w
        bm.to_mesh(ob.data)
        bm.free()


def main():
    dry = os.environ.get('FIX_DRY') == '1'
    for ob in bpy.data.objects:      # mallas compartidas (users>1): una copia propia antes de tocar nada
        if ob.type == 'MESH' and ob.data.users > 1:
            ob.data = ob.data.copy()
    n_fill = 0 if dry else fill_gap()
    if marca('overlap') and not dry:
        print('SOLAPES ya separados (marca en el texto fix3h): no se repite')
        out = os.environ.get('FIX_OUT')
        if out:
            bpy.ops.wm.save_as_mainfile(filepath=out)
        return
    depth, info = collect()
    cnt = collections.Counter(depth.values())
    print('SOLAPES caras a hundir', len(depth), 'por nivel', dict(cnt), 'bloques de piedra anadidos', n_fill)
    if dry:
        return
    nudge(depth, info)
    marca('overlap', True)
    out = os.environ.get('FIX_OUT')
    if out:
        bpy.ops.wm.save_as_mainfile(filepath=out)
        print('GUARDADO', out)


main()
