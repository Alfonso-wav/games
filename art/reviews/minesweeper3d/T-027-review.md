# T-027 — Revisión de la iluminación v2 «foto de maqueta» (fase 3)

Revisa: Carla Banks, directora de arte · Montaje: Miriam (tech-artist), `game/plans/T-027-luz.md`
Capturas revisadas: `game/tests/captures/T-027/before_*.png`, `after_*.png`, `gain/gain_grid.png`.
Guía: v1.6 §6.3 → se actualiza a **v1.7** con las decisiones de esta revisión.

## Veredicto: **Aprobado con cambios** (no se cierra T-027 hasta la segunda vuelta)

El montaje técnico es bueno y está bien documentado: el bug del `Sky_table` duplicado, el
`ambient_light_energy` que no hace nada con Sky en 4.8, el `gi_mode` correcto, +1,5 ms de GPU.
`04b_tento_front` es lo que pedimos: sala desenfocada, sombra blanda, Tento con cara. Eso se queda.

Pero la vista que el jugador mira el 95 % del tiempo es `02` (y `01`/`05`), y ahí la imagen está
**peor que antes**: losas pálidas, tablero de pastel lavado, sombras flojas, el césped amarillento y
el halo de los números se funde con la losa abierta. No parece una foto: parece un render con flash
de cámara. El CEO pidió «mucho más realista» y en la vista principal no se nota. **A16 falla en `02`.**

### Diagnóstico: por qué `02` sale lavada

No es sobre todo el tonemap. Son tres cosas que suman:

1. **El relleno y la contra iluminan el tablero entero.** Son direccionales sin sombra. En una cara
   horizontal, el relleno a 8° aporta 1,1 × sin 8° ≈ 0,15 y la contra a 22° aporta 0,7 × sin 22° ≈
   0,26. La clave aporta 1,9 × sin 40° ≈ 1,22. Las dos luces de fotógrafo suman **un tercio de la
   clave en todas las losas, también dentro de las sombras**. Eso es un flash frontal: aplana el
   tablero y sube la sombra al 49 %. Un reflector de fotógrafo ilumina al modelo, no el suelo entero.
2. **Brillo especular en las losas tapadas.** Con roughness 0,50 y specular 0,5, la losa satinada
   refleja la ventana del HDRI y el especular de la contra (0,6), que llega de cara a la cámara. Se ve
   en `after_01`: manchas claras en el teal. Eso sube la losa tapada +11,7 L\* y hunde A12 a 1,76:1.
3. **La mesa** (roughness 0,40) refleja la ventana a ras de cámara: +18 L\*.

El tonemap Filmic comprime algo, pero quitando 1–3 la jerarquía de valor vuelve. Si no vuelve,
hay un plan B de tonemap (cambio 9).

## 1. A14–A16 y A3 / A4 / A8

| # | Juicio | Notas |
|---|---|---|
| A14 Fondo de maqueta | **Pasa** | `04b`: sala y dado desenfocados, tablero nítido, el 1 más lejano se lee. En `01`/`02` casi no hay fondo en cuadro (solo el diorama, que debe estar nítido) y el prop de la esquina de `02` sale blando. Correcto |
| A15 Rendimiento | **Pasa** | +1,5 ms GPU medidos (presupuesto +5 ms). Hay margen de sobra para el cambio 1 |
| A16 Juicio de foto | **Falla en `01`, `02` y `05`. Pasa en `04b`; `03` justo** | Ver diagnóstico. Los modelos no cambian de estilo (bien). Se repite tras los cambios, con `02` como captura principal |
| A2 Rasgos de la cara | **Pasa (aceptado)** | El ojo se lee por el brillo (6,0:1) y el hocico (4,4:1). La pupila sola es oscura sobre pelaje oscuro: es diseño, no luz. El criterio se mide con el brillo del ojo (se aclara en la guía). Condición: el brillo tiene que seguir visible en `03` y `04b` tras el cambio 1 |
| A3 Volumen en Tento | **No se puede juzgar** | `03` enseña a Tento de espaldas. Falta la captura **`07_tento_34`** (cambio 11) |
| A4 Contraluz | **No se puede juzgar según el criterio** | En `03` y `04b` Tento está sobre losas abiertas, no contra losas tapadas. En `04b` se ve filo en el casco, no claro en los hombros. Se juzga en `07_tento_34`, que pone losas tapadas detrás |
| A8 Penumbra PCSS | **No se puede juzgar** | La sombra de la vara en `03` mide pocos píxeles. Falta la captura **`08_stick_shadow`** (cambio 11) |

## 2. A11 / A12: decisión

- **No se bajan los HEX.** La paleta es diseño (§4, §2.1) y la regla de §6.3.5 sigue: no se toca el
  HEX para compensar la luz.
- **No se relaja A12 a 1,7:1.** La jerarquía abierta/tapada es la legibilidad del juego. Se relaja
  un poco, a lo que el tonemap puede dar: **≥ 2,2:1 al sol y ≥ 2,0:1 en sombra** (antes 2,4 y 2,2).
  1,76 es justo el «lavado» del que se queja el CEO.
- Se arregla la causa: relleno y contra solo sobre los personajes (cambio 1), menos especular en la
  losa tapada (cambio 4), mesa más mate (cambio 5) y ambiente recalibrado (cambio 3).
- Tolerancias de A11 v1.7 (solo se abren donde hay motivo físico):
  - L\*: −8 / +5 en general; **losa tapada −8 / +8** (satinado); **mesa −8 / +10** (barniz con reflejo).
  - Tono: ±8° en general; **losa tapada ±15°** (la clave cálida empuja el teal; aceptado).
  - Croma: **≥ 70 %** (antes 75 %; la losa abierta medía 73 %).

## 3. AgX frente a Filmic

**Filmic.** Pasa a ser el tonemap oficial (plan A) en la v1.7. Miriam ha medido que AgX levanta la
losa tapada a L\* 63–70 y deja la losa abierta con croma 8–13 (40–60 % del HEX): mata la paleta, que
es la identidad del juego. `tonemap_agx_contrast`/`white` se quedan fijados para poder volver con un
cambio, pero no se vuelve en esta tarea. Si con los cambios 1–8 A12 sigue por debajo de 2,2:1, se
prueba **ACES** (cambio 9) antes que AgX: tiene más contraste en medios y no levanta las sombras.

## 4. Acné en el césped (`diorama_top`)

Anillos concéntricos alrededor de la cámara (`after_03`, arriba a la derecha). Los anillos centrados
en la cámara apuntan a un artefacto de espacio de pantalla (sombras de contacto) o de profundidad del
mapa de sombras en una superficie enorme y plana, no a bias de PSSM normal. Orden de arreglo
(cambio 7):

1. `diorama_top` con `cast_shadow = Off`. Es el suelo: no tiene que proyectar sombra sobre sí mismo y
   sigue recibiendo sombras. Si el mesh incluye relieve que debe proyectar (toperas, bordes), separar
   solo la parte plana o aplicarlo igual si el relieve son mallas aparte.
2. Si los anillos siguen: sombras de contacto de la `KeyLight` a 0 y comprobar. Si era eso, dejar el
   contacto apagado en la luz y comprobar A7 solo con SSAO + PCSS (A7 pasaba con margen: 0,49 ≤ 0,60).
3. Si siguen: `shadow_normal_bias` 2,0 → 3,0 y comprobar que no aparece hueco bajo el pie de Tento.

Pasa si en `03`, `02` y `01` no hay ningún patrón de anillos ni bandas en el césped a 100 % de zoom.

## 5. Cambios para Miriam (segunda vuelta)

Orden de aplicación: 1 → 6 en bloque, capturar, medir; 7–8; 9 solo si hace falta; 10–11 capturas.

1. **Relleno y contra solo sobre los personajes.** Capa de render 2 = «hero» (nombre en
   `project.godot`: `layer_names/3d_render/layer_2 = "hero"`). Tento (todas sus mallas, también la
   vara), banderas y minas con `layers = 3` (capas 1 + 2). `FillLight.light_cull_mask = 2` y
   `RimLight.light_cull_mask = 2`. Energías y ángulos de las dos luces **sin cambios** (relleno 1,1 a
   8°, contra 0,7 a 22°): ya pasan A1 y A2. La clave y el cielo siguen en todas las capas.
2. `RimLight.light_specular` 0,6 → **0,3** (con el cull ya no toca las losas; esto evita que el casco
   queme en contraluz).
3. **Ambiente:** recalibrar `background_energy_multiplier` (punto de partida **0,14**) hasta que la
   sombra de la clave sobre una losa abierta (sombra de Tento o del bordillo en `02`/`03`) quede al
   **38–45 %** de la losa abierta iluminada. Sin el relleno, 0,09 dejará la sombra demasiado oscura.
4. **Losa tapada** (`pal_tile_lid`, `pal_tile_lid_side`): roughness 0,50 → **0,60**, specular 0,5 →
   **0,35**. El filo del bisel debe seguir cogiendo luz de la clave en `03` (juicio visual).
5. **Mesa** (`pal_table`): roughness 0,40 → **0,55**, specular 0,5 → **0,4**. El bordillo
   (`pal_curb`, `pal_curb_cap`) y la base de bandera se quedan en 0,40.
6. **Clave:** color `#FFEFD9` aprobado (sustituye a `#FFE6C7`). Energía: recalibrar con la regla de
   §6.3.5 para que la losa abierta al sol en `02` quede en **L\* 84–88**. Exposición 1,0 y
   `tonemap_white` 6,0 sin cambios.
7. **Acné de `diorama_top`:** pasos 1–3 de la sección 4, en ese orden; anotar cuál lo resolvió.
8. **Bandera en `02`:** en `after_02` la tela de la bandera casi no se ve desde la cámara cenital
   (antes era un triángulo oscuro claro). Es un marcador de juego: comprobar a 100 % que la tela de
   `pal_flag_cloth` está y se lee contra la losa tapada. Si es un problema de material o de culling,
   arreglarlo; si es solo el ángulo, anotarlo y lo veo en la segunda vuelta.
9. **Solo si tras 1–8 A12 < 2,2:1:** probar `tonemap_mode` = ACES (mismo `tonemap_white` 6,0, misma
   exposición, recalibrar la clave con el paso 6). Se queda ACES si pasa A9, A11 y A12 y Filmic no.
   Recalibrar entonces `display_gain` de glifos (A5) y el marco (A13).
10. Repetir las capturas `01`–`06` (semilla 11, 1280×720) en `game/tests/captures/T-027/v2/` y la
    tabla A1–A13 con `measure_lighting.py`. Además, en `02`: **ΔL\* entre losa abierta y tapada ≥ 30**
    y la sombra de Tento sobre losa abierta visible a simple vista (criterio nuevo A17).
11. Capturas nuevas para cerrar A3, A4 y A8, en el script de escenario
    (`tools/lib/pipeline/shots/t023_minesweeper3d.gd` o uno nuevo `t027_extra.gd`):
    - **`07_tento_34`**: Tento girado 45° hacia la cámara, con la clave entrando por el lado izquierdo
      de la imagen; cámara a 4 m, pitch 20°, con al menos dos filas de losas tapadas detrás de su
      silueta. Mide A3 (pelaje del cuerpo, lado clave frente a lado relleno) y A4 (filo en hombros y
      casco contra el teal).
    - **`08_stick_shadow`**: primer plano cenital (pitch ≥ 70°, 2,5 m) de la sombra de la vara sobre
      losa abierta. Mide A8: ancho de penumbra en la punta lejana frente al arranque (≥ 2×).

**Qué no cambia:** HDRI, VoxelGI, SSIL, SSAO, DOF, MSAA, glow, `display_gain` 1,0 / `halo_gain` 1,5
(salvo con el cambio 9), sombras de contacto (salvo el paso 2 del acné).

## Fuera de T-027 (para el Productor)

- **A6 daltonismo** (deuteranopía 1–6 ΔE 9,4; protanopía 4–6 ΔE 6,4) viene de la paleta de números de
  §4.2, no de la luz. Lo saco de los criterios bloqueantes de T-027 y abro tarea de arte aparte para
  revisar el color del 6 (y la forma, si hace falta). Propuesta: T-nueva → director-arte.
- `pal_cream_gloss` (separar ojos de garras y franja de bandera): Blender, Yumiko. No bloquea.
- DOF ligado al zoom (`distance_m + 14`): Ingeniería. No bloquea.

— Carla Banks, directora de arte

---

# v3: revisión de la luz «foto de maqueta» (fase 7)

Revisa: Carla Banks · Capturas: `game/tests/captures/T-027/v3/` · Guía v1.8 §6.3 · Brief `art/briefs/T-027-luz-v3.md`

## Veredicto: **Rechazado por J**. La base técnica se queda y hace falta una cuarta vuelta corta.

Todo lo que bloquea pasa y el trabajo de Miriam está muy bien medido: Filmic, clave 1,9, la mesa
corregida a `#C49A6C`, el marco recalibrado y +0,12 ms de GPU. Pero en la lámina `compare_02`, **la
v3 es casi igual que la v1**. Tiene clave alta y pálida, la losa abierta a L\* 85 (papel), el césped
lima (C\* 53) y sombras cortas. Las losas tapadas no proyectan nada sobre las abiertas, así que el
tablero se lee como una lámina plana con relieve dibujado. No parece una foto de una maqueta, sino
un render limpio. El Productor tiene razón: esto no demuestra al CEO el «mucho más realista» de
D-001. El brief lo dejaba claro: si los primeros planos son bonitos (`04b` y `07` lo son) y `02` sale
plana, se rechaza.

## Criterios que me tocaban

| # | Juicio | Resultado |
|---|---|---|
| F1e | En `02` el 1 más lejano (arriba a la derecha) se ve nítido, sin glow ni brillo encima | **Pasa** |
| F1f | Mirando `02` al 100 % durante 2 s, leo todos los números sin dudar | **Pasa** |
| F2c | En `02_mini_320` marco la zona tapada entera, con los dos huecos del centro, sin errores | **Pasa** |
| R4 | No hay filo de barniz en el bordillo ni en el bisel en `02` ni en `02b`, y no cambia de sitio. Las tapadas se ven uniformes de cerca a lejos | **Falla** |
| R6 | En `08` la penumbra crece con la distancia (las banderitas, borrosas en la punta), pero la vara no sale entera en el encuadre | Pasa a ojo; **repetir `08` con la vara entera** |
| R8 | Hay fondo desenfocado en `04b` y `07`, y en `02` las esquinas de la mesa se ven suaves con el tablero nítido | **Pasa** (es leve en `02`) |
| R9 | Pelaje a L\* 25,9, ojo y hocico legibles en `07` y volumen correcto. El contraluz en los hombros y el casco apenas se ve en `07` | **Pasa con reparo** |
| J | `02` v3 se ve igual de foto que la v1, no más | **Falla** |

## Desviación del ambiente `#CFE0F7`: **aceptada**

Es el color de una luz, no un HEX de paleta. Además es físicamente correcto: el cielo frío rellena la
sombra y sostiene R5 (6,9). Paso la guía a **v1.9** en §6.3.3.

## Cuarta vuelta (corta, solo en `lighting.tscn` y `camera_rig.tscn`; ningún HEX)

Hay que hacer el orden 1 a 3 primero. Esos tres pasos dan la profundidad; el resto es acabado.

1. **Sol más bajo.** Elevación de 40° a **28°**, con el mismo rumbo de 240°. Para compensar la
   irradiancia, `light_energy` sube de 1,9 a **2,2**. Medida: en `02`, cada tapada que linda con una
   abierta por el lado contrario al sol le proyecta una franja de sombra de **≥ 12 % del ancho de
   la losa**. La sombra de Tento mide **≥ 1 losa** de largo.
2. **Bajar la clave alta.** Exposición de 1,05 a **0,90–0,95** y contraste de 1,08 a **1,12**.
   Objetivos en `02`: abierta al sol con **L\* 77–81** (ahora 84,9), p98 **≥ 85**, p2 **≤ 22**.
   F2a sigue bloqueando: si baja de 25, se sube el contraste hasta 1,15 y no se toca la exposición.
3. **Contacto y oclusión.** Ajusta el `ssao_radius` a la altura de la losa tapada y sube
   `ssao_intensity` hasta que la franja de 2–4 px al pie de cada tapada y del bordillo quede
   **≥ 8 L\* más oscura** que el centro de la abierta vecina. `ssao_light_affect` se queda en 0,30.
4. **Césped menos lima.** `adjustment_saturation` a **0,92–0,95**. Objetivo: césped con **C\* ≤ 42**
   y L\* ≤ 70 (ahora 52,7 y 76,4). F1b tiene que seguir pasando (C\* ≥ 50 % en todos los números).
5. **Caída de luz.** Una viñeta suave en pantalla, por debajo del HUD (Ingeniería, `CanvasLayer`
   bajo `hud`). Objetivo: la misma losa abierta, en la esquina inferior izquierda frente al centro,
   **ΔL\* 5–8**. F1 y F2a se miden también en la peor esquina.
6. **R4, el barniz.** Solo en el material del bordillo de nogal: roughness **0,30**. Objetivo: un filo
   especular en el canto superior **≥ +12 L\*** sobre el resto del bordillo, que cambie de tramo
   entre `02` y `02b`. Las losas abiertas siguen mates.
7. **R9, la contra.** Sube `RimLight` hasta que el filo en el casco y los hombros de `07` dé
   **ΔL\* ≥ 8** frente al pelaje de al lado. Es capa hero y no toca el tablero.
8. Repite `08` con la vara entera y mide R6, la relación de penumbras en la punta frente al arranque.

Para entregar: la lámina `v4/compare_02.png` con **v1 / v3 / v4** y la tabla de medidas anterior.
Apruebo si en `02` se ven sombras que dan volumen a las losas y la mesa y el césped dejan de parecer
de papel, y F1 y F2 siguen pasando.

— Carla Banks, directora de arte

---

# v4: revisión de la cuarta vuelta (fase 9)

Revisa: Carla Banks · Capturas: `game/tests/captures/T-027/v4/` (`compare_02`, `02`, `02b`, `08`, `medidas_v4.txt`) · Guía **v1.10**

## Veredicto: **Aprobado con cambios**. Pasa J y **se le puede enseñar ya al CEO**.

En `compare_02`, la v4 ya no es la v1. Las tapadas tienen fibra de pintura y peso, la sombra de
Tento cae larga y en diagonal, hay oclusión al pie de cada tapada y la viñeta cierra el plano.
Se lee como una maqueta fotografiada y no como una lámina. F1 y F2 pasan. Los cambios pendientes
no bloquean la demo y van en paralelo.

## Los 8 cambios

| # | Resultado | Juicio |
|---|---|---|
| 1 Sol / franja | Tento 1,30 losas sí · franja 4,6 % | **Acepto el 4,6 %**. El error es mío: puse el 12 % sin sacarlo de la geometría (5 cm / tan 28° = 9,4 cm de 2 m de losa = 4,7 %). El volumen ya lo dan la oclusión y el bisel |
| 2 Clave | Abierta L\* 77,2 · p2 11,4 · p98 87,4 · F2a 28,2 | **Pasa**. No se baja más: F2a solo tiene 3,2 de margen y el crema es el fondo de los números |
| 3 Oclusión | 7,9 / 8 en tapada · 8,9 en bordillo | **Pasa** (0,1 L\* es ruido de medida) |
| 4 Césped | C\* 51,3 · L\* 71,3 | **Falla por el HEX, no por la luz**. Cambio el HEX en la paleta (ver abajo) |
| 5 Viñeta | ΔL\* 6,8 (3,6–8,0) | **Pasa** |
| 6 Barniz (R4) | +10,4 / +9,5 | **Pasa con tolerancia**. En `02b` el canto del bordillo se lee como nogal barnizado y no como plástico. La roughness se queda en 0,30 y no se sigue apurando |
| 7 Contra (R9) | +10,2 | **Pasa** |
| 8 `08` (R6) | Vara entera, la penumbra se abre hacia la punta | **Pasa** |

## Nuevo, y Miriam no lo señala: **R7 falla en los primeros planos**

Hay negro aplastado (≤ 0x08) en `03` (1,15 %), `04b` (0,91 %), `05` (0,46 %), `07` (0,83 %) y
`08` (2,97 %). En `08` se ve el origen: las **juntas** se van a L\* 5, que es negro de CG, cuando
`pal_board_joint` (`#3B2C24`) tiene que leerse como madera oscura en la sombra. Es la suma de
la oclusión de la vuelta 3 y el ambiente. **Arreglo:** que el fondo de la junta quede en L\* ≥ 10
en `08` y R7 ≤ 0,2 % en todos los planos, sin que el cambio 3 baje de 8. Miriam elige el medio
(por ejemplo, limitar la oclusión en las juntas). No bloquea la demo.

## Pendientes

1. **Escalón: se acepta el 4,6 %. No hace falta decisión del CEO.**
   - Subir el escalón a unos 12 cm choca con la spec de Kenji, hace flotar los pies de Tento y
     convierte la losa en un bloque. No.
   - Bajar el sol a unos 12° daría una luz de atardecer, una sombra de Tento de más de 3 losas
     tapando números (riesgo para F1) y dejaría de ser luz de estudio de maqueta. No.
   - **Aviso para el Productor:** `lid_drop_m` = 0,05 ya **incumple la spec (≤ 0,03)**. Eso no
     es de arte: que Kenji lo concilie (o sube la spec a 0,05 o se vuelve a 0,03). A mí me valen
     los 5 cm. Con 3 cm la franja bajaría al 2,8 % y la oclusión tendría que hacer todo el trabajo.
2. **Césped: cambio el albedo. Es decisión de arte y no cambia el juego.**
   `pal_grass` `#8DB255` → **`#8AA761`** y `pal_grass_dark` `#6E9440` → **`#738C4F`** (guía v1.10
   §3.1). El renderizado reproduce el albedo casi al 100 % (C\* 51,3 frente a 51,3), así que el
   problema era el HEX: lima de juguete y no flocado de maqueta. **Objetivo en `02`:** C\* ≤ 42,
   L\* ≤ 70, h 115–128, y los montículos `pal_soil` se siguen separando bien. Solo cambian
   `game/assets/materials/pbr/pal_grass*.tres`, `tools/lib/pipeline/pbr_table.json` y la referencia
   Lab de `measure_lighting.py` (tech-artist). No hay que reexportar el GLB, salvo que el material
   venga incrustado en él.
   Esto no es compensar la luz (§6.3.5 lo prohíbe): es corregir un color que estaba mal elegido.
3. **Ambiente `#A8C5F4` con energía 0,5: aceptado.** Es color de luz, R5 pasa (5,7) y el teal y los
   números no se ensucian. Queda en la guía v1.10 §6.3.3.
4. **Las abiertas «algo claras» (opinión del Productor):** no las toco. L\* 77,2 es el suelo del
   rango que pedí, y bajar más se come F2a y el fondo de los números. La sensación de claridad baja
   sola cuando el césped deje de ser lima, porque ahora es lo que compite con ellas.

## Quinta vuelta (mini, Miriam, en paralelo con la demo)

- Césped a `#8AA761` / `#738C4F` y medir el objetivo del punto 2.
- R7 en primeros planos (juntas con L\* ≥ 10).
- Volver a sacar `compare_02` (v1 / v4 / v5) y `08`. Si cumple, lo cierro sin otra revisión
  completa: me basta la tabla y la lámina.

— Carla Banks, directora de arte
