# T-125 — Revisión de estilo: explosión de mina (T-115)

Revisa: Carla Banks, directora de arte. Una ronda, modo desarrollo. Fecha: 2026-12-15.
Entradas: `studio/IDENTIDAD.md`, capturas `production/capturas/t115/t115_01..03`, `game/scripts/vfx/explosion_pof.gd`,
`game/shaders/fx/dy_smoke_billboard.gdshader`, `game/shaders/fx/dy_spark_streak.gdshader`, `board.json` (vfx, camera, defeat). L-176.

## Veredicto: AJUSTAR

Lo infantil ha muerto: ya no hay pastel, ni bola de color, ni estrella de chispas. Los materiales van bien
(hollín, terrones, metralla verde muerta, chispas de cuerpo negro). Lo que falla ahora es **la lectura**, no el estilo:

1. **El momento fuerte cae dentro del negro.** `defeat` hace fogonazo 0–0,1 s y corte a negro 0,1–0,5 s.
   La captura de 0,35 s enseña algo que el jugador **no ve nunca**. Lo que ve el jugador son 6 fotogramas
   de fogonazo y, a partir de 0,5 s, lo que queda. A 0,5 s ya casi no hay chispas (vida 0,35–1,0 s), el corazón
   caliente se ha enfriado (`cool_s` 0,1–0,18) y el humo está abierto y bajo. Hay que diseñar para 0–0,1 s y 0,5–3,8 s.
2. **El topo tapa la explosión.** Cámara al hombro a 3,2 m: la cabeza ocupa el centro y la silueta negra dentada
   de la derecha se come un tercio del encuadre. La explosión queda en una esquina, pequeña.
3. **El humo es neblina, no columna.** Sale ancho (`out` 0,6–2,0 m) y bajo (techo ≈ 2,2 m), se funde con la niebla
   cálida de la sala y no tiene volumen: sin cara iluminada ni panza en sombra. A 2,0 s es un velo marrón plano.

## Ajustes (máximo 5)

| # | Ajuste | Valores | Quién / modelo |
|---|---|---|---|
| 1 | **Cámara: plano nuevo tras el negro.** El corte a negro es un corte de montaje gratis: aprovecharlo. Al volver la imagen (0,5 s), cambiar de plano en seco, sin interpolar: pivote en el centro de la losa detonada (no en el topo), distancia 5,0 m, pitch 38°, yaw actual ±25° hacia el lado donde el topo **no** tape la losa (el topo queda en primer tercio, de espaldas, a contraluz). Sin interpolación al reiniciar con R. Sí, conviene alejar: 3,2 → 5,0 m. | `defeat_cam_distance_m: 5.0`, `defeat_cam_pitch_deg: 38`, `defeat_cam_yaw_offset_deg: 25`, `defeat_cam_pivot: "blast"` (claves nuevas en `camera`) | gameplay-programmer. **Código pequeño** (CameraRig), no es solo parámetro. Sonnet vale si el rig ya escucha la señal de derrota; si no, Opus |
| 2 | **Que el estallido dure hasta después del negro.** Retrasar el enfriamiento para que a 0,5 s aún haya brasa y chispas. | Chispas `life` 0,35–1,0 → **0,7–1,6 s**; humo corazón `cool_s` 0,1–0,18 → **0,35–0,5 s**; `hot_energy` 1,6 → **2,2**; corazón `heat` se queda en 1,0 | lookdev-artist, **Sonnet** (constantes del `.gd` y uniform) |
| 3 | **Humo en columna, por encima del topo.** Más vertical, más alto, más tiempo. | Humo no-corazón `out` 0,6–2,0 → **0,3–1,0**; `up` 2,0–5,5 → **4,0–7,5** (corazón 3,5–6,0 → **5,0–8,0**); `rise` 0,08–0,2 → **0,18–0,3**; `fade_from` 1,4–2,2 → **2,4–3,2**; `SMOKE_PUFFS` 12 → **16** (`CORE_PUFFS` 4 → 5). Objetivo: techo de la columna a 2,8–3,2 m a 1,5 s, visible por encima de la cabeza del topo | lookdev-artist, **Sonnet** |
| 4 | **Volumen del humo sin oscurecer el albedo (L-176).** El contraste lo da la luz, no el color: cara de arriba iluminada, panza en sombra, borde más definido. Albedo se queda como está (#857C72 y familia). | `top_bias` 0,9 → **1,4**; `self_shadow` 0,35 → **0,6**; `density` 1,7 → **2,3**; `erosion` 0,62 → **0,5**; `soft_distance` se queda en **0,2** (tope de L-176); `SOOT_TONE` #4A453F → **#3A3632** (solo el corazón). Polvo: `DUST_PUFFS` 9 → **7** y `opacity` 0,6–0,8 → **0,45–0,6**, para que no vele media pantalla a 2 s | lookdev-artist, **Sonnet** |
| 5 | **Fogonazo que se lea en 6 fotogramas.** Es lo único que el jugador ve antes del negro: tiene que pegar y bañar la sala, no ser un punto en la esquina. Sigue sin bola de color: luz, no sprite. | `FLASH_ENERGY` 16 → **30**; `FLASH_RANGE_M` 8 → **12**; `FLASH_TINT` igual (~3000 K); corazón `s0` 0,35–0,55 → **0,7–0,95 m**; chispas `width_m` 0,012 → **0,018**, `energy` 1,6 → **2,2**. Tope: el fogonazo no puede quemar a blanco más del 15 % del encuadre | lookdev-artist, **Sonnet** |

## Notas

- Limpieza aparte (no cuenta como ajuste): `board.json → vfx.explosion_smoke_colors` y `explosion_residue_colors` siguen en pastel (#F49AC1, #8FD9B6…). No se usan, pero contradicen la identidad: borrarlos o pasarlos a grises. Ingeniería, Sonnet.
- **Capturas de verificación** (máx. 3, a cámara de juego, con el corte a negro activo): **0,05 s** (fogonazo), **0,6 s** (primer fotograma tras el negro, plano nuevo) y **1,8 s** (columna arriba). La de 0,35 s no sirve: es negro en juego.
- La silueta dentada negra de la derecha (primer plano) no la reviso aquí; con el plano nuevo del ajuste 1 debe quedar fuera. Si sigue dentro, es problema de encuadre, no del VFX.
- No vuelve a revisión de estilo salvo que el resultado cambie de dirección: el lookdev decide los retoques finos dentro de estos rangos.
