"""fur_fins.py - aletas de silueta para pelo (T-064a). Blender sin interfaz.

Receta: research/knowledge/fur-pipeline.md sec. 3b. Una tira (quad = 2 tris) por arista de
la malla de juego, extruida por la normal suavizada del vertice hasta `fur_length` (maximo;
el shader escala con la altura V). Devuelve una malla APARTE.

Mascara de vertices (peso 0..1, se combinan multiplicando):
  group="nombre"                      grupo de vertices
  sphere=((x,y,z), radio, falloff)    1 dentro de radio*(1-falloff), 0 en radio (coord. objeto)
  zrange=(zmin, zmax)                 corte duro por altura
Una arista se genera si ambos vertices pesan >= min_weight. El largo de cada punta se
multiplica por su peso, asi la zona se desvanece sin corte seco.

Atributos de la malla de aletas (por vertice, dominio POINT):
  fin_normal  FLOAT_VECTOR  normal del plano de la aleta (cross(arista, normal suavizada))
  fin_len     FLOAT         largo de la tira en metros (raiz = 0 de extrusion, valor = alto en punta)
  fin_tangent FLOAT_VECTOR  tangente de la arista
  src_vert    INT           vertice de la malla de juego (raiz y punta comparten el de origen)
  fin_data    FLOAT_COLOR   RGB = n*0.5+0.5, A = fin_len/fur_length (0..1). Es COLOR_0 en glb

CONVENCION DE EJES (T-064c, decidida: exportar YA convertida): el exportador glTF NO convierte
los colores de vertice, asi que fin_data.rgb lleva la normal ya en ejes Godot/glTF Y-arriba:
n_godot = (x, z, -y) de Blender. En el shader: fin_normal_zup = false. El atributo `fin_normal`
(y fin_tangent) sigue en ejes de Blender; solo fin_data esta convertido.

Pesos de hueso (T-064c): build_fins(..., armature=obj_armature) copia a cada vertice de aleta los
pesos del vertice `src_vert` de la malla base (solo los grupos con nombre de hueso; sin armature,
todos salvo el grupo mascara), anade un modificador Armature y export_fins_glb(..., armature=)
exporta la malla skineada con el mismo esqueleto (JOINTS_0/WEIGHTS_0). TANGENT se exporta siempre.

Grupo `head`: make_head_group(obj, center, radius, falloff, name="head") escribe la esfera como
grupo de vertices (peso suave); luego group="head" la usa de mascara. CLI: --head-group head
(crea el grupo con --sphere y lo usa como mascara; el centro se escribe una vez, no en cada uso).
UV: UVMap = UV de la raiz en la malla base (leer fur_density/flow/tip igual que la capa);
    UV_FIN = (u a lo largo de la arista en tiras, v 0 raiz .. 1 punta) -> TEXCOORD_1 en glb.
Custom normals = normal suavizada de superficie -> NORMAL en glb.

Uso:
  blender.exe -b x.blend --python tools/lib/blender/fur_fins.py -- --obj Tento_game \
     --sphere 0,-0.55,1.1,0.42,0.25 --fur-length 0.03 --glb out.glb [--preview-dir dir]
o: exec(open(...).read()); build_fins(obj, ...); export_fins_glb(fins, glb); preview_wire(...)
"""
import bpy
import numpy as np
import sys


def _vertex_weights(obj, me, group=None, sphere=None, zrange=None, bones=None):
    n = len(me.vertices)
    w = np.ones(n, dtype=np.float64)
    co = np.empty(n * 3, dtype=np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    if group:
        vg = obj.vertex_groups.get(group)
        if vg is None:
            raise ValueError("grupo no existe: " + group)
        wg = np.zeros(n)
        for v in me.vertices:
            for g in v.groups:
                if g.group == vg.index:
                    wg[v.index] = g.weight
        w *= wg
    if bones:  # T-064e: solo vertices cuyo peso de hueso esta en `bones` (suma 0..1)
        wb = np.zeros(n)
        for v in me.vertices:
            for g in v.groups:
                if obj.vertex_groups[g.group].name in bones:
                    wb[v.index] += g.weight
        w *= np.clip(wb, 0, 1)
    if sphere:
        c, r, fo = np.array(sphere[0], dtype=np.float64), float(sphere[1]), float(sphere[2])
        d = np.linalg.norm(co - c, axis=1)
        inner = r * (1.0 - fo)
        s = np.clip((r - d) / max(r - inner, 1e-9), 0, 1)
        w *= s * s * (3 - 2 * s)
    if zrange:
        w *= ((co[:, 2] >= zrange[0]) & (co[:, 2] <= zrange[1]))
    return w, co


def make_head_group(obj, center, radius, falloff=0.25, name="head"):
    """Crea/reescribe el grupo de vertices `name` en obj con la esfera (coord. objeto, peso suave)."""
    me = obj.data
    w, _ = _vertex_weights(obj, me, sphere=(center, radius, falloff))
    vg = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
    vg.remove(list(range(len(me.vertices))))
    for i in np.nonzero(w > 1e-4)[0]:
        vg.add([int(i)], float(w[i]), "REPLACE")
    return vg


def _copy_skin_weights(base, fins, src, armature=None, skip_group=None, max_influences=4):
    """Copia pesos de `base` a `fins` via src. T-064e: se queda con las `max_influences` mayores
    por vertice y renormaliza a 1 (glTF solo guarda 4; asi Blender y el glb coinciden)."""
    me = base.data
    bones = {b.name for b in armature.data.bones} if armature else None
    names = {vg.index: vg.name for vg in base.vertex_groups}
    use = {i: n for i, n in names.items() if (n in bones if bones is not None else n != skip_group)}
    top = {}  # vert base -> [(grupo, peso)] top-N normalizado
    for v in me.vertices:
        ws = sorted(((g.group, g.weight) for g in v.groups if g.group in use and g.weight > 1e-6),
                    key=lambda t: -t[1])[:max_influences]
        tot = sum(w for _, w in ws)
        if tot > 0:
            top[v.index] = [(gi, w / tot) for gi, w in ws]
    vgs = {gi: fins.vertex_groups.new(name=use[gi]) for gi in use}
    for fi, sv in enumerate(src):
        for gi, w in top.get(int(sv), ()):
            vgs[gi].add([fi], w, "REPLACE")
    if armature:
        md = fins.modifiers.new("Armature", "ARMATURE")
        md.object = armature
    return len(use)


def build_fins(obj, fur_length=0.03, group=None, sphere=None, zrange=None, min_weight=0.05,
               min_dihedral_deg=0.0, strands_per_m=60.0, name=None, seed=7, uv_name=None,
               armature=None, copy_weights=True, mask_bones=None):
    """Crea y devuelve el objeto de aletas (ya enlazado a la coleccion de escena) + stats."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    mw = np.array(obj.matrix_world)
    w, co = _vertex_weights(obj, me, group, sphere, zrange, mask_bones)  # mascara en coord. objeto
    co_w = co @ mw[:3, :3].T + mw[:3, 3]
    nv = len(me.vertices)
    vn = np.empty(nv * 3)
    me.vertex_normals.foreach_get("vector", vn)
    vn = vn.reshape(-1, 3) @ np.linalg.inv(mw[:3, :3]).T
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)

    nl = len(me.loops)
    l_edge = np.empty(nl, dtype=np.int32); me.loops.foreach_get("edge_index", l_edge)
    l_vert = np.empty(nl, dtype=np.int32); me.loops.foreach_get("vertex_index", l_vert)
    uvl = me.uv_layers.get(uv_name) if uv_name else me.uv_layers.active
    if uvl is None:
        raise ValueError("la malla necesita UV")
    luv = np.empty(nl * 2); uvl.uv.foreach_get("vector", luv); luv = luv.reshape(-1, 2)
    npoly = len(me.polygons)
    p_start = np.empty(npoly, dtype=np.int32); me.polygons.foreach_get("loop_start", p_start)
    p_tot = np.empty(npoly, dtype=np.int32); me.polygons.foreach_get("loop_total", p_tot)
    pn = np.empty(npoly * 3); me.polygons.foreach_get("normal", pn); pn = pn.reshape(-1, 3)
    l_poly = np.repeat(np.arange(npoly), p_tot)
    l_next = np.arange(nl) + 1
    last = p_start + p_tot - 1
    l_next[last] = p_start

    ne = len(me.edges)
    # primer loop por arista y recuento
    order = np.argsort(l_edge, kind="stable")
    cnt = np.bincount(l_edge, minlength=ne)
    first = np.full(ne, -1, dtype=np.int64)
    starts = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    has = cnt > 0
    first[has] = order[starts[has]]
    sel = has.copy()
    # filtro diedro (solo aristas con 2 caras)
    if min_dihedral_deg > 0:
        two = np.where(cnt == 2)[0]
        l1 = order[starts[two]]; l2 = order[starts[two] + 1]
        cosang = np.einsum("ij,ij->i", pn[l_poly[l1]], pn[l_poly[l2]])
        ang = np.degrees(np.arccos(np.clip(cosang, -1, 1)))
        sel[two[ang < min_dihedral_deg]] = False
    fl = np.where(sel, first, 0)
    va = l_vert[fl]; vb = l_vert[l_next[fl]]
    sel &= (w[va] >= min_weight) & (w[vb] >= min_weight)
    idx = np.where(sel)[0]
    k = len(idx)
    if k == 0:
        ev.to_mesh_clear()
        raise RuntimeError("mascara vacia: 0 aletas")
    fl = fl[idx]; va = va[idx]; vb = vb[idx]
    uva = luv[fl]; uvb = luv[l_next[fl]]

    pa, pb = co_w[va], co_w[vb]
    na, nb = vn[va], vn[vb]
    t = pb - pa
    elen = np.linalg.norm(t, axis=1)
    tn = t / np.maximum(elen[:, None], 1e-9)
    navg = na + nb
    navg /= np.maximum(np.linalg.norm(navg, axis=1, keepdims=True), 1e-9)
    fnrm = np.cross(tn, navg)
    fnrm /= np.maximum(np.linalg.norm(fnrm, axis=1, keepdims=True), 1e-9)
    la = fur_length * w[va]; lb = fur_length * w[vb]

    P = np.empty((k, 4, 3))
    P[:, 0] = pa; P[:, 1] = pb
    P[:, 2] = pb + nb * lb[:, None]; P[:, 3] = pa + na * la[:, None]
    N = np.empty((k, 4, 3)); N[:, 0] = na; N[:, 1] = nb; N[:, 2] = nb; N[:, 3] = na
    FL = np.empty((k, 4)); FL[:, 0] = 0; FL[:, 1] = 0; FL[:, 2] = lb; FL[:, 3] = la
    UV0 = np.empty((k, 4, 2)); UV0[:, 0] = uva; UV0[:, 1] = uvb; UV0[:, 2] = uvb; UV0[:, 3] = uva
    rng = np.random.default_rng(seed)
    uoff = rng.random(k) * 64.0
    uw = np.maximum(elen * strands_per_m, 0.25)
    UV1 = np.empty((k, 4, 2))
    UV1[:, 0] = np.stack([uoff, np.zeros(k)], 1); UV1[:, 1] = np.stack([uoff + uw, np.zeros(k)], 1)
    UV1[:, 2] = np.stack([uoff + uw, np.ones(k)], 1); UV1[:, 3] = np.stack([uoff, np.ones(k)], 1)
    SRC = np.stack([va, vb, vb, va], 1)

    nvert = k * 4
    tris = np.empty((k, 2, 3), dtype=np.int32)
    base = (np.arange(k) * 4)[:, None]
    tris[:, 0] = base + np.array([0, 1, 2]); tris[:, 1] = base + np.array([0, 2, 3])
    tris = tris.reshape(-1, 3)

    out_name = name or (obj.name + "_fins")
    fm = bpy.data.meshes.new(out_name)
    fm.vertices.add(nvert)
    fm.vertices.foreach_set("co", P.reshape(-1).astype(np.float32))
    fm.loops.add(len(tris) * 3)
    fm.polygons.add(len(tris))
    fm.loops.foreach_set("vertex_index", tris.reshape(-1))
    fm.polygons.foreach_set("loop_start", np.arange(len(tris), dtype=np.int32) * 3)
    fm.polygons.foreach_set("loop_total", np.full(len(tris), 3, dtype=np.int32))
    fm.update(calc_edges=True)
    flat = tris.reshape(-1)  # vertice por loop

    uv0 = fm.uv_layers.new(name="UVMap")
    uv0.uv.foreach_set("vector", UV0.reshape(-1, 2)[flat].reshape(-1).astype(np.float32))
    uv1 = fm.uv_layers.new(name="UV_FIN")
    uv1.uv.foreach_set("vector", UV1.reshape(-1, 2)[flat].reshape(-1).astype(np.float32))

    FN = np.repeat(fnrm, 4, axis=0); TG = np.repeat(tn, 4, axis=0)
    A = fm.attributes
    a = A.new("fin_normal", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", FN.reshape(-1).astype(np.float32))
    a = A.new("fin_tangent", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", TG.reshape(-1).astype(np.float32))
    a = A.new("fin_len", "FLOAT", "POINT"); a.data.foreach_set("value", FL.reshape(-1).astype(np.float32))
    a = A.new("src_vert", "INT", "POINT"); a.data.foreach_set("value", SRC.reshape(-1).astype(np.int32))
    col = np.empty((nvert, 4), dtype=np.float32)
    FNg = np.stack([FN[:, 0], FN[:, 2], -FN[:, 1]], 1)  # Blender -> Godot (x, z, -y): glTF no convierte colores
    col[:, :3] = FNg * 0.5 + 0.5
    col[:, 3] = np.clip(FL.reshape(-1) / fur_length, 0, 1)
    a = A.new("fin_data", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", col.reshape(-1))
    fm.color_attributes.active_color = fm.color_attributes["fin_data"]
    fm.color_attributes.render_color_index = fm.color_attributes.active_color_index
    fm.normals_split_custom_set_from_vertices(N.reshape(-1, 3).tolist())

    fo = bpy.data.objects.new(out_name, fm)
    fo.matrix_world = obj.matrix_world.copy()
    fo.matrix_world = fo.matrix_world.__class__.Identity(4)
    bpy.context.scene.collection.objects.link(fo)
    nskin = 0
    if copy_weights and len(obj.vertex_groups):
        nskin = _copy_skin_weights(obj, fo, SRC.reshape(-1), armature, skip_group=group)
    ev.to_mesh_clear()
    stats = {"skin_groups": nskin, "fins": int(k), "tris": int(len(tris)), "verts": int(nvert),
             "base_tris": int(sum(max(t - 2, 0) for t in p_tot)), "fur_length": fur_length,
             "mean_edge_len_m": float(elen.mean())}
    return fo, stats


def export_fins_glb(fins, glb, armature=None):
    """Exporta la malla de aletas: NORMAL=superficie, TANGENT, COLOR_0=fin_data (normal ya en ejes
    glTF), TEXCOORD_0/1. Con armature: malla skineada (JOINTS/WEIGHTS) + el esqueleto, sin animaciones."""
    for o in bpy.context.scene.objects:
        o.select_set(False)
    fins.select_set(True)
    if armature:
        armature.select_set(True)
    bpy.context.view_layer.objects.active = fins
    kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_yup=True,
              export_apply=False, export_cameras=False, export_lights=False,
              export_animations=False, export_normals=True, export_texcoords=True,
              export_tangents=True, export_skins=bool(armature),
              export_attributes=True, export_materials="NONE")
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **kw)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    return glb


def preview_wire(base, fins, out_png, mask_center, mask_radius, views=("front", "side"),
                 res=(1400, 1000), ortho_scale=0.9):
    """Wireframe Workbench: malla base recortada a la zona (gris) + aletas (naranja)."""
    import bmesh
    # copia de la base recortada a la esfera
    bm = bmesh.new()
    bm.from_mesh(base.data)
    c = np.array(mask_center)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if np.linalg.norm(np.array(v.co) - c) > mask_radius * 1.05], context="VERTS")
    pm = bpy.data.meshes.new("prev_base"); bm.to_mesh(pm); bm.free()
    po = bpy.data.objects.new("prev_base", pm); bpy.context.scene.collection.objects.link(po)
    # Workbench no dibuja display_type WIRE en render: modificador Wireframe sobre copias
    pf = bpy.data.objects.new("prev_fins", fins.data.copy()); bpy.context.scene.collection.objects.link(pf)
    for o in bpy.context.scene.objects:  # ocultar todo lo demas
        if o not in (po, pf):
            o.hide_render = True
    for o, colr, th in ((po, (0.45, 0.7, 1.0, 1), 0.0012), (pf, (1.0, 0.45, 0.1, 1), 0.0008)):
        o.color = colr
        md = o.modifiers.new("wf", "WIREFRAME"); md.thickness = th; md.use_replace = True
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"; sc.display.shading.color_type = "OBJECT"
    sc.display.shading.show_object_outline = False
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.color = (0.02, 0.02, 0.025)
    cam_d = bpy.data.cameras.new("pc"); cam_d.type = "ORTHO"; cam_d.ortho_scale = ortho_scale
    cam = bpy.data.objects.new("pc", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    from mathutils import Vector
    ctr = Vector(mask_center)
    outs = []
    for v in views:
        if v == "front":  # miramos desde -Y (la cara apunta a -Y)
            cam.location = ctr + Vector((0, -2, 0)); cam.rotation_euler = (1.5708, 0, 0)
        elif v == "side":
            cam.location = ctr + Vector((2, 0, 0)); cam.rotation_euler = (1.5708, 0, 1.5708)
        else:  # top
            cam.location = ctr + Vector((0, 0, 2)); cam.rotation_euler = (0, 0, 0)
        p = out_png.replace(".png", "_" + v + ".png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        outs.append(p)
    return outs


def _parse(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--obj", required=True)
    ap.add_argument("--fur-length", type=float, default=0.03)
    ap.add_argument("--group", default=None)
    ap.add_argument("--sphere", default=None, help="cx,cy,cz,radio,falloff")
    ap.add_argument("--zrange", default=None, help="zmin,zmax")
    ap.add_argument("--min-weight", type=float, default=0.05)
    ap.add_argument("--min-dihedral", type=float, default=0.0)
    ap.add_argument("--strands-per-m", type=float, default=60.0)
    ap.add_argument("--head-group", default=None, help="crea este grupo con --sphere y lo usa de mascara")
    ap.add_argument("--armature", default=None, help="objeto armature para skinear las aletas")
    ap.add_argument("--mask-bones", default=None, help="huesos separados por coma: solo vertices skineados a ellos")
    ap.add_argument("--glb", default=None)
    ap.add_argument("--preview-dir", default=None)
    ap.add_argument("--save-blend", default=None)
    return ap.parse_args(argv)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = _parse(argv)
    obj = bpy.data.objects[a.obj]
    sph = None
    if a.sphere:
        f = [float(x) for x in a.sphere.split(",")]
        sph = ((f[0], f[1], f[2]), f[3], f[4])
    zr = tuple(float(x) for x in a.zrange.split(",")) if a.zrange else None
    arm = bpy.data.objects[a.armature] if a.armature else None
    grp = a.group
    if a.head_group:
        if not sph:
            raise ValueError("--head-group necesita --sphere")
        make_head_group(obj, sph[0], sph[1], sph[2], a.head_group)
        grp, sph_mask = a.head_group, None
    else:
        sph_mask = sph
    fins, st = build_fins(obj, a.fur_length, grp, sph_mask, zr, a.min_weight, a.min_dihedral,
                          a.strands_per_m, armature=arm,
                          mask_bones=a.mask_bones.split(",") if a.mask_bones else None)
    print("FINS_STATS", st)
    if a.glb:
        export_fins_glb(fins, a.glb, arm)
        print("FINS_GLB", a.glb)
    if a.preview_dir and sph:
        print("FINS_PREVIEW", preview_wire(obj, fins, a.preview_dir.rstrip("/\\") + "/fins_head.png", sph[0], sph[1]))
    if a.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=a.save_blend)


if __name__ == "__main__" or "--python" in sys.argv:
    if "--obj" in sys.argv:
        main()
