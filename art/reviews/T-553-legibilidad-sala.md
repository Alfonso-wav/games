# T-553 — Legibilidad de la sala 3D a cámara de juego

Autora: Miriam (tech-artist). Fecha: 2026-12-18. Modo desarrollo, solo medición. No se ha tocado ninguna escena ni ajuste de luz.

## Método

Script reproducible: `tools/lib/pipeline/shots/t553_legibilidad.gd`. Cierra la intro (L-192), fija `debug_seed = 11`, llama a `new_round()`, espera 1,5 s y mide tres encuadres sobre la captura final ya postprocesada. L* es la luminosidad CIELAB del píxel sRGB (0 a 100).

Comando, desde la raíz del repo:

`T553_JSON=./game/tests/captures/T-553/metrics.json CONTACT_SHEET_IMPORT=1 python tools/lib/pipeline/contact_sheet.py game/tests/captures/T-553_contact "v=@tools/lib/pipeline/shots/t553_legibilidad.gd" --cols 3`

Muestreo: casillas cubiertas, rejilla 7x7 en el 70% central de la cara superior (y=0,05). Bordes: puntos de junta (97,5% del semitamaño) frente a puntos interiores (77,5%). Tento: rectángulo de pantalla de su AABB frente a un anillo del 35%. Lata 0417: rectángulo de su AABB frente a anillo, a 0,315 s y 0,46 s tras el cobro. Datos completos en `game/tests/captures/T-553/metrics.json`. Hoja de contacto: `game/tests/captures/T-553_contact.png`.

Encuadres:
- A_game: cámara real del rig (fov 50, pitch 25 grados, 3,89 m al topo).
- B_close: 6 m, 30 grados.
- C_far: 14 m, 70 grados.

Entorno medido: tonemap AgX, exposure 1,0, agx_contrast 1,45, ambient 0e1218 energía 0,10, niebla, glow y SSAO activos.

## Resultados (L*)

| Elemento | Encuadre | media | p50 | p95 | máx |
|---|---|---|---|---|---|
| Casillas jugables | A_game (n=672, 19 visibles) | 0,68 | 0,33 | 2,19 | 3,64 |
| Casillas jugables | B_close (n=3211, 71 visibles) | 2,28 | 0,82 | 11,27 | 49,93 |
| Casillas jugables | C_far (n=1332, 28 visibles) | 1,04 | 0,55 | 2,74 | 89,66 |
| Bordes, junta | A_game | 0,80 | 0,27 | 3,00 | 4,71 |
| Bordes, junta | B_close | 2,06 | 0,82 | 10,37 | 25,77 |
| Bordes, junta | C_far | 0,84 | 0,27 | 3,02 | 9,79 |
| Bordes, interior | A_game | 0,67 | 0,27 | 2,25 | 3,64 |
| Bordes, interior | B_close | 2,07 | 0,55 | 10,55 | 34,27 |
| Bordes, interior | C_far | 0,88 | 0,55 | 3,02 | 7,86 |
| Tento, silueta | B_close | 0,97 | 0,27 | 2,74 | 70,34 |
| Tento, silueta | C_far | 0,91 | 0,55 | 3,02 | 4,68 |
| Lata 0417 (0,315 s) | A_game | 0,90 | 0,55 | 3,09 | 4,74 |
| Lata 0417 (0,315 s) | B_close | 0,82 | 0,27 | 2,74 | 4,32 |
| Lata 0417 (0,46 s) | A_game | 0,91 | 0,55 | 3,09 | 4,68 |
| Imagen completa | A_game | 3,03 | 1,04 | 13,61 | 97,41 |
| Imagen completa | B_close | 1,36 | 0,27 | 3,32 | 90,37 |
| Imagen completa | C_far | 1,08 | 0,27 | 2,74 | 90,37 |

Contraste con el entorno (razón WCAG):

| Elemento | Encuadre | dL* medio | WCAG medio | WCAG p95 |
|---|---|---|---|---|
| Junta frente a interior | A_game | 0,13 | 1,0 | n/d |
| Junta frente a interior | B_close | -0,01 | 1,0 | n/d |
| Junta frente a interior | C_far | -0,04 | 1,0 | n/d |
| Tento frente a anillo | B_close | -0,12 | 1,00 | 1,04 |
| Tento frente a anillo | C_far | -0,18 | 1,00 | 1,04 |
| Lata frente a anillo (0,315 s) | A_game | -0,01 | 1,00 | 1,05 |
| Lata frente a anillo (0,315 s) | B_close | 0,01 | 1,00 | 1,04 |

Fracción de píxeles con L* < 12: casillas A 99,9%, C 99,6%; imagen A 93,9%, B 98,4%, C 99,6%.

## Comparación con la guía de estilo

Fuente: `art/style-guide/minesweeper3d/style-guide.md` y el pilar «Se lee en la oscuridad».

| Criterio de la guía | Medido | Estado |
|---|---|---|
| Negro: 25% de píxeles con L* < 12 | 94% a 99,6% | Excede por mucho: no es negro de cine, es negro total |
| p5 ≤ 6 | 0,0 | Cumple |
| p95 ≥ 70 | 13,6 (A), 3,3 (B), 2,7 (C) | No cumple |
| Contraste WCAG ≥ 4,5:1 en lo jugable | 1,0 a 1,05 | No cumple |

Conclusión: el riesgo M3 de T-546 se confirma con números. En juego, casillas, juntas, Tento y la lata están a L* ≈ 1 y se diferencian de su entorno en menos de 0,2 L*. Solo se leen los emisivos (tira cian de casilla, texto del HUD, calcomanías cálidas del suelo lejano, zona de la lámpara). Sin esas fuentes, la geometría jugable no se distingue.

## Propuesta de ajuste (NO aplicada)

Objetivo: conservar la oscuridad (fondo, esquinas y techo siguen en L* 0 a 6) y subir lo jugable a L* 12 a 25, con bordes y silueta con ΔL* ≥ 6 y WCAG ≥ 1,5 a 2:1 como mínimo práctico. La razón 4,5:1 se exige solo a texto y números (ya emisivos).

1. Exposición y curva (`dark_room.tscn`, Environment): `tonemap_exposure` 1,0 a 1,6; `agx_contrast` 1,45 a 1,2. Un contraste alto aplasta las bajas luces; bajarlo levanta las sombras sin tocar las altas.
2. Ambiente: `ambient_light_energy` 0,10 a 0,22, color sin cambio (azul frío 0e1218). Con la curva de AgX esto sube el suelo a L* 3 a 6.
3. Luz clave motivada sobre el tablero: subir la energía de la luz de la lámpara/bombilla actual (la que ya motiva la sala) un 60 a 100% y estrechar el cono para que caiga sobre las casillas jugables; viñeta natural fuera del círculo. Valor de partida: energía actual x 1,8. Re-medir tras cada paso.
4. Luz de contorno baja y cálida junto a Tento (OmniLight 3D, energía 0,6 a 1,0, rango 3 m, color cálido ~ffb070, sin sombras): da silueta al topo y a la lata. Máximo una luz nueva.
5. Juntas de casilla: subir un poco el brillo del borde con un material de junta con emisión muy baja (emission energy 0,05 a 0,1) o material más claro; objetivo ΔL* ≥ 6 con la casilla.
6. Postproceso: dejar glow y niebla como están; SSAO sin cambio (aporta contacto). Si la niebla sube el negro, bajar su densidad un 15% en vez de subir más la exposición.

Predicción (a verificar): casillas A_game p50 ≥ 12, p95 ≥ 25; imagen completa p95 ≥ 40; fracción L* < 12 de la imagen entre 45 y 60% (todavía oscura, pero con negros reales solo en esquinas); Tento y lata ΔL* ≥ 6 sobre su entorno. Si p95 de imagen no llega a 70, es aceptable mientras lo jugable cumpla: el 70 de la guía se cubre con emisivos (HUD, tira cian).

Orden de aplicación sugerido (un cambio por medición): 1+2, medir; 3, medir; 4 y 5 solo si Tento, lata o juntas siguen bajo ΔL* 6. Coste en fps: cero en 1, 2 y 5; una luz sin sombras en 4, despreciable.

## Cómo re-verificar

Repetir el comando de arriba tras cada cambio y comparar `metrics.json` (tablas anteriores). La medición es determinista salvo ruido de cuantización (paso de 8 bits ≈ 0,27 L* en el fondo).

## Salvedades

- A_game usa la cámara real del rig en ese instante: 3,89 m y pitch 25 grados, no los ~10 m y 45 grados de la guía. Por eso en A el rectángulo de Tento queda vacío (n=0; el topo está fuera de encuadre o tapado) y no hay casillas a menos de 6 m de Tento. La silueta de Tento se mide solo en B y C. Un A con 10 m y 45 grados queda como reencuadre posible en una tarea posterior.
- Solo se muestrean casillas cubiertas, con la intro cerrada y semilla 11. Casillas destapadas (con número) no se miden.
- La lata se mide solo en A y B, a 0,315 y 0,46 s del cobro; a 0,46 s en A el anillo incluye un destello emisivo (máx 61,97) que sube la media del anillo.
- Las casillas de B y C incluyen algunas con emisión cian o calcomanías (máx 49,9 y 89,7); las medias están algo infladas por ellas, y las medianas (0,3 a 0,8) son la cifra representativa.
- Oclusión entre casillas, tapas y Tento no se descuenta salvo por el muestreo.
