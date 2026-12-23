# Tento v2 - T-021.A1d - N1 (mejilla en arco) y N2 (pupilas a media altura del blanco).
# Sin cambio de topologia (4.418 tris, mismos vertices). Se aplico asi sobre el .blend de A1c:
#  N1: se deshizo numericamente la joroba de A1c (inversa de A1c_01 con height 0.022 y luego 0.005;
#      punto fijo, error < 1 mm) y se aplico otra mas estrecha, con la misma formula de add_cheeks:
CHEEK_A1D = dict(drop=0.030, height=0.022, rad_u=0.034, rad_v=0.050)   # A1c: 0.042 / 0.027 / 0.072 / 0.056
#  Cobertura medida (render ortografico a lo largo de la normal del ojo): centro 16 %, u=+-0.026 m 6-8 %.
#  N2: cada ojo (malla `tento_eye.L/R`, incluido el brillo) gira alrededor de su centro (EYE_FRAMES) de
#      elevacion de mirada 5 grados a 8,5 grados con el mismo giro hacia el hocico (12 grados):
#      rotation_difference(gaze(5), gaze(8.5)) con gaze = (-s*sin12, -cos12, tan(elev)).normalized()
#  Pupila / blanco visible en FC frontal ortografico: 0,496 (antes 0,534 con la mejilla nueva).
