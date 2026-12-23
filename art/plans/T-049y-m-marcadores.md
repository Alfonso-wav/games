# T-049y-m — Marcadores de los finales (Ximena, look-dev) — para Fernando

Ya existen en `game/scenes/cine/cine_stage.tscn` (hijos directos de la raíz, que se instancia como `Shots`).
Coordenadas de mundo; Marker3D mira por -Z. Base por filas en el texto (L-096).

| Marcador | FOV | Posición | Nota |
|---|---|---|---|
| End_D1_Room | 38 | (17,5; 5,0; -0,3) | General desde la esquina SE, alto. Tablero, L1 y CRT al fondo |
| End_D3_TileTrunk | 67 | (10,05; 0,16; -4,7) | RESPALDO de la idea A: no hay losa levantada en escena. A ras de losa, mira al hocico, L1 en cuadro detrás |
| End_D4_Crt | 27 | (9,35; 1,35; -14,9) | Frontal a M1 (Crt1) con M3 (Crt0) a la izquierda, algo contrapicado |
| End_V1_Gutter_A / _B | 38 | (15,6; 0,75; -11,55) → (…; -12,45) | Dolly de 0,9 m en -Z, misma orientación, mirando +X a la canaleta este |
| End_V2_Door | 53 | (9,7; 0,4; -9,6) | Baja. Al fondo la COMPUERTA SUR: la pared norte no tiene puerta (aviso a Julia) |
| End_V3_Crt | 27 | (8,7; 1,75; -15,3) | Frontal a M1 y M3, a la altura de las pantallas |
| T5_TopDown | 38 | (10; 15,4; -10) | Cenital bajo el techo, norte arriba |

Tento (opcionales, `<marcador>_Tento`): End_D3_TileTrunk_Tento (10; 0,05; -6,2) mirando a cámara;
End_V1_Gutter_A_Tento (19,2; 0,05; -12) mirando a cámara; End_V2_Door_Tento (9,3; 0,05; -4,8) de espaldas.

Capturas a su FOV: `game/tests/captures/T-049y/`. Shot02_Can ya lleva `can_peach_syrup.glb` (T-070).
Aviso: en el log del editor, `cine_end_block.gd:91` da «Trying to assign an array of type "Array" to a variable of type "Array[String]"» en test_jl_schedule.
