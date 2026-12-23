Tento v3.1d - piel y zonas de pelo (T-079a, Bruno). Misma UV 2048 que la malla de juego (Tento_game + Tento_toes). tento_v31.glb NO se ha tocado.
Script: art/source/3d/characters/_scripts/tento_v31d_skin.py  (blender -b tento_v31_game_rig_c.blend --python ...; no guarda el .blend)

QUE SUSTITUYE A QUE (para la exportacion conjunta)
  tento_v31d_albedo.png  (sRGB)            NUEVO. Hoy tento_skin del glb no lleva textura (solo factor): este es el albedo de la piel/pelo base.
  tento_v31d_orm.png     (lineal)          NUEVO. R = AO (tento_v31_ao_toefix), G = rugosidad, B = 0 (metal).
  tento_v31d_normal.png  (lineal, OpenGL)  sustituye a tento_v31_normal.png / tento_v31c_leg_normal.png. Base = normal_toefix + pliegues de la pierna mala (c_leg) + poros, arrugas de hocico, grietas y callos.
  tento_v31d_tip.png     (sRGB)            sustituye a tento_v31c_leg_tip.png (y a tento_v31_tip.png): color de punta del pelo con vientre/extremos mas claros y lomo mas oscuro.
Sin cambios (siguen valiendo): tento_v31c_leg_mask.png, tento_v31_mask2.png, tento_v31c_leg_density.png, tento_v31_flow.png, tento_v31_curv.png.
Orden de exportacion: _v31d_albedo + _v31d_orm + _v31d_normal en el StandardMaterial3D de la piel (albedo_texture, orm_texture con AO en R y rugosidad en G, normal_texture); _v31d_tip en el sampler tip_tex de dy_fur_shell (lookdev).

NUMEROS (sRGB medio / rugosidad)
  pelo lomo 0,076/0,078/0,088   flanco 0,115   vientre 0,203/0,194/0,185   rugosidad pelo 0,82
  piel pelada 0,355/0,284/0,276 (rosa grisaceo, sat. ~22 %)   hocico 0,332/0,25/0,25   palma 0,379/0,308/0,276   mano cuero 0,223/0,189/0,175
  rugosidad piel media 0,70 (rango 0,28-0,90); punta del hocico (30 mm) ~0,32-0,45 humeda; unas oscuras 0,55
