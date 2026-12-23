"""Exporta un personaje riggeado (armature + mallas hijas) a glb con acciones elegidas (T-021.E14).
No guarda el .blend: edita en memoria (rangos, borrado de acciones sobrantes). Abrir el .blend va en llamada aparte (L-021).
Blender 5.x: acciones por capas/slots; el rango se fija con action.use_frame_range + frame_start/end.
Uso: exec(open(...).read()); print(export_rig(glb, {'walk': ('walk', 0, 17), 'run': ('run', 0, 9), 'idle_grip': ('pose_idle_grip', 0, 0)}))
"""
import os

import bpy


def export_rig(glb_path, clips, exclude_types=("CAMERA", "LIGHT"), exclude_names=("A3ground",), exclude_name_parts=(), only_types=None):
    """clips: {nombre_en_glb: (accion_en_blend, frame_ini, frame_fin_inclusive)}. Devuelve resumen.
    exclude_name_parts: subcadenas (minusculas) que excluyen un objeto; only_types: si se da, solo esos tipos (T-037.A10p)."""
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    keep = {}
    for new, (src, f0, f1) in clips.items():
        a = bpy.data.actions[src]
        a.name = new
        a.use_frame_range = True
        a.frame_start, a.frame_end = f0, f1
        keep[new] = a
    for a in list(bpy.data.actions):
        if a not in keep.values():
            bpy.data.actions.remove(a)
    arm.animation_data_create()
    arm.animation_data.action = keep[next(iter(clips))]
    for o in bpy.context.scene.objects:
        ok = o.type not in exclude_types and o.name not in exclude_names and (o is arm or o.parent is arm)
        ok = ok and (only_types is None or o.type in only_types) and not any(p in o.name.lower() for p in exclude_name_parts)
        o.select_set(ok)
    props = dict(
        filepath=glb_path, export_format="GLB", export_yup=True, export_apply=False, use_selection=True,
        export_skins=True, export_animations=True, export_animation_mode="ACTIONS",
        export_cameras=False, export_lights=False, export_materials="EXPORT",
        export_force_sampling=True, export_optimize_animation_size=False,
    )
    valid = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in props.items() if k in valid})
    return {"glb": glb_path, "bytes": os.path.getsize(glb_path), "bones": len(arm.data.bones),
            "actions": sorted(a.name for a in bpy.data.actions),
            "selected": [o.name for o in bpy.context.scene.objects if o.select_get()]}
