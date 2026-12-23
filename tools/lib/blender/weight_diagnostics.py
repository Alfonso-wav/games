# Diagnostico de pesos (solo lectura). Autor: investigador, T-118. NO PROBADO en local: probar primero en copia.
# Uso: blender.exe -b archivo.blend --python weight_diagnostics.py -- NombreMalla NombreArmature
# Cuenta vertices sin peso, suma != 1, mas de 4 influencias, grupos sin hueso y huesos que no se mueven.
import sys
import bpy

mesh_name, arm_name = sys.argv[sys.argv.index("--") + 1:][:2]
ob = bpy.data.objects[mesh_name]
arm = bpy.data.objects[arm_name]
bones = {b.name for b in arm.data.bones if b.use_deform}
gname = {g.index: g.name for g in ob.vertex_groups}

sin_peso, no_norm, mas4, grupo_sin_hueso = [], [], [], {}
for v in ob.data.vertices:
    gs = [(gname[g.group], g.weight) for g in v.groups if g.weight > 1e-4]
    if not gs:
        sin_peso.append(v.index)
        continue
    if abs(sum(w for _, w in gs) - 1.0) > 0.01:
        no_norm.append(v.index)
    if len(gs) > 4:
        mas4.append(v.index)
    for n, _ in gs:
        if n not in bones:
            grupo_sin_hueso[n] = grupo_sin_hueso.get(n, 0) + 1

print("Vertices:", len(ob.data.vertices))
print("Sin peso:", len(sin_peso), sin_peso[:20])
print("Suma != 1:", len(no_norm), no_norm[:20])
print("Mas de 4 influencias:", len(mas4), mas4[:20])
print("Grupos que no son hueso deform:", grupo_sin_hueso)

# Huesos que no se mueven en la accion activa (rotacion de pose en cada frame).
act = arm.animation_data.action if arm.animation_data else None
if act:
    sc = bpy.context.scene
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    rango = {pb.name: [None, None] for pb in arm.pose.bones}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for pb in arm.pose.bones:
            q = tuple(round(x, 4) for x in pb.matrix_basis.to_quaternion())
            r = rango[pb.name]
            r[0] = q if r[0] is None else r[0]
            if q != r[0]:
                r[1] = True
    quietos = [n for n, r in rango.items() if not r[1]]
    usados = {n for v in ob.data.vertices for g in v.groups
              if g.weight > 1e-4 for n in [gname[g.group]]}
    print("Huesos con peso que NO rotan en la accion:", sorted(set(quietos) & usados))
