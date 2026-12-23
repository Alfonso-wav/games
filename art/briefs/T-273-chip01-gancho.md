# T-273 — Brief del primer chip de Orox y de su entrega (Johannes, director creativo)

**Modo:** desarrollo. El CEO lo revisa en el juego (T-195). No hay rondas internas.
**Identidad:** `studio/IDENTIDAD.md`. Lúgubre, hiperrealista, luz de cine, imperfección. La entrega es un préstamo de la casa de empeños, no un regalo. No es un premio de feria ni una caja de botín.
**Mandan, por este orden:**
1. `design/specs/minesweeper3d/T-003-core.md` Parte O (O.5, O-7 y O-9) y `design/data/minesweeper3d/orox.json` bloque `chip` (tiempos y frames, que este brief no cambia).
2. `art/briefs/orox/T-209-orox-v3.md` (Orox v3: ojos, materiales y presupuesto).
3. `art/briefs/minesweeper3d/T-157-modulos.md` (norma común de módulos: tamaño, montaje, «nada redondito», triángulos) y `art/briefs/minesweeper3d/T-153-sockets.md` (ejes).
4. `art/style-guide/minesweeper3d/style-guide.md` (paleta `dy_*` y `ms_*`, §A3.5 y §B11.1).

**Qué estilo aplica:** el de la guía y el de Orox v3. La personalidad del autor solo entra en lo que este brief deja abierto: el defecto propio de cada pieza y el gesto fino de los clips.

---

## 0. La escena en una frase

Orox gana su primera partida. Desde el techo del sótano baja un gancho oxidado con una lata de empeño atada. La etiqueta lleva su número de lote, «0417». Orox saca el chip, se lo clava en la cadera y el piloto se enciende con el mismo parpadeo que sus ojos. El gancho se va. Nadie dice nada.

El número 0417 es el mismo que muestra el CRT del libro de deudas (`crt_debt_lot`, «LOTE 0417»): la casa le presta a su propio lote. Ese es el chiste, y no se explica.

---

## 1. Decisiones de este brief (avisan al resto)

| # | Decisión | Por qué | A quién afecta |
|---|---|---|---|
| 1 | **`anchor_chip_01` = `socket_belt_L`** (cadera izquierda). Propuesta firme; el artista 3D la confirma con el modelo T-145.4 o v3 | Es un socket que ya existe (T-153, 7 sockets) y que ningún chip de T-145.8 usa: `palm`, `reticle`, `capacitor` y `claw` ocupan `forearm_R`, `temple_R`, `back` y `forearm_L` (`max_per_socket` = 1). Además, queda lo más lejos posible de los ojos (§3) y la mano derecha llega cruzando el cuerpo, un gesto que se lee | artista-3d (clip), gameplay-programmer (nombre del ancla en `orox.json`) |
| 2 | **La lata no baja al suelo ni se queda con Orox.** En la toma (f8) Orox saca **solo el chip** de la lata. La lata sigue colgada y sube con el gancho | No queda ningún objeto suelto en escena. Así se cumple O-7 (R reinicia sin restos) sin lógica extra | gameplay-programmer, artista-3d |
| 3 | El chip lleva su propio **conector macho**. El puerto de goma de `socket_belt_L` es la hembra. El montaje (f12) es enchufar, no atar | El «clic seco» del sonido tiene que verse. Atar con cincha no cabe en 6 frames | artista-3d, sound-designer |
| 4 | El piloto del chip **no pasa del umbral de glow** (energía pico 1,2 < 1,4) | Los ojos de Orox son lo único que brilla y hace halo. El chip se ve encendido, pero no compite (§3) | tech-artist, gameplay-programmer |

---

## 2. `chip_01` — el módulo

**Qué es:** un chip de segunda mano, de otro dueño. Una placa en carcasa de metal oscuro con un piloto azul pequeño. Es más pequeño y más pobre que los cuatro chips de T-145.8: es el primero y es prestado.

### 2.1 Medidas y forma
- **Caja:** 0,060 × 0,040 × 0,015 m (ancho × alto × salida). Es el `placeholder_size_m` de `orox.json`: el modelo lo sustituye sin tocar el código. Tolerancia ±3 mm por lado.
- **Cabe en la envolvente de cinturón** (0,12 × 0,10 × 0,07 m, §B11.1) con holgura. Lado mayor de 6 cm, dentro del rango de 3–8 cm de T-157.
- **Silueta:** prisma de aristas duras, con un **chaflán de 45° en una esquina superior** (la esquina rota, el defecto propio de este chip). Bisel ≤ 1,5 mm (§A3.5). **Ni cápsula ni esquinas redondeadas;** tampoco una caja lisa sin quiebro.
- **Cara frontal:** línea de panel de 0,5–1 mm que separa una tapa (2/3) de la ventana de la placa (1/3). Por la ventana se ven 3–4 pistas de cobre y un componente. Las pistas van en normal map; el componente es geometría.
- **Conector:** en la cara trasera (la de contacto) sale un macho de 0,018 × 0,008 × 0,010 m en `dy_copper_old`, con 6 patillas en normal map. Es lo único que entra en el puerto. El origen va en el centro de la cara de contacto, **sin contar** el conector (T-157 §4: plano Y = 0, crece hacia +Y).
- **Tornillos:** 2, de cabeza ≥ 3 mm. Uno es distinto: otro tono de `dy_iron` y la ranura girada (T-157 R3). **Ni 1 ni 3 o más.**
- **Reparado:** un trozo de cinta Kapton ámbar sucia de < 1 cm² sobre la esquina rota. No emite.
- **Sin** cincha, cable ni lazadas. Es la excepción a T-157 §4 (cincha y cable), por la decisión 3: el conector sustituye a las dos cosas. **Tampoco** lleva parche cosido nuevo: el puerto de goma del socket ya existe en el traje.

### 2.2 Materiales (2 slots como mucho: `ms_orox_module` y `ms_orox_module_accent`)
| Zona | Albedo (sRGB) | Roughness | Metallic | Nota |
|---|---|---|---|---|
| Carcasa | gris pavonado **#3A3D41** (rango 52–66 por canal) | 0,62–0,78 | 0,7–0,85 | ΔL\* ≥ 10 respecto al traje (sRGB 22–34) para que no se pierda en el negro. **No** usar el negro del traje; **tampoco** pasar de L\* 35 de albedo |
| Desgaste de aristas | `dy_iron` #8C8F93, solo en los filos (≤ 2 mm) | 0,45–0,6 | 0,9 | Atrapa la luz L1 (#FFB46B). Es el filo claro que da lectura a 3,2 m |
| Mugre | `dy_grime` #2A241D en recovecos y en la ranura de la tapa | 0,9 | 0 | En AO y máscara, no como capa plana |
| Placa (ventana) | verde-negro **#1F2A24** con pistas `dy_copper_old` #7A5B44 | 0,7 | 0 / 0,8 en pistas | Pistas con pátina #4F6B5E en 2 o 3 puntos |
| Conector | `dy_copper_old` #7A5B44, con pátina #4F6B5E en la base | 0,5–0,65 | 0,9 | |
| Cinta Kapton | ámbar sucio #8A5A1E | 0,8 | 0 | **No emite** |
| **Piloto** (slot `accent`) | iris #1A6EFF de fondo; emisión en el tono de los ojos, **rango #1A60FF–#2A78FF** | 0,3 | 0 | Ver §3. ΔE00 ≥ 10 respecto a los glifos 1 (#2FA8FF) y 4 (#6B2DFF), igual que el iris |

Ningún reflejo del chip pasa de **L\* 55** en la captura de juego con la luz de `dark_room` (O2 de T-145.1). `sheen` = 0 en Blender.

### 2.3 Triángulos y texturas
- **LOD0:** techo 2.000 del socket de cinturón (T-157 §5). **Objetivo 600–800.** Reparto orientativo: carcasa con chaflán y línea de panel 260, componente de la ventana 120, 2 tornillos 80, conector 120, lente del piloto 40, cinta 20.
- **LOD1 (≥ 6 m):** ≤ 300, conservando la silueta y el chaflán. Sin tornillos ni conector.
- **Texturas:** un atlas de **512²** (albedo, normal y ORM) para todo el chip. Texel de ≥ 512 px por cada 0,06 m del lado mayor; las pistas y las patillas tienen que leerse en el normal a 512.
- **Rutas:**
  - fuente `art/source/3d/characters/orox_modules/chip_01.blend`
  - juego `game/assets/models/characters/orox_modules/chip_01.glb`
  - un mesh por LOD y **sin corrección de ejes** (la hace `AttachModule.attach()`).

---

## 3. El chip contra los ojos (regla que no se negocia)

Los ojos de Orox (iris #1A6EFF a energía 3–4, núcleo #C8E4FF a 6–8, esfera de Ø 0,058 m) siguen siendo **lo más brillante y lo único que hace halo**. El chip es un eco de esa luz.

| Medida | Valor | Cómo se mide |
|---|---|---|
| Área del piloto | **lente cuadrada de 5 × 5 mm = 0,25 cm²** (≤ 6 cm² de módulo, §B11.1) | En Blender, área de la cara emisiva |
| Suma de acentos | El piloto suma < 1 % del área visible de los ojos; con los 4 chips de T-145.8 sigue ≤ 2 × ojos | Tabla de áreas del artista |
| Energía pico | **1,2** (< umbral de glow: 1,4 en `dark_room`, 1,5 en lighting) | Valor del material. Con el glow activo, el piloto **no** deja halo |
| Energía mínima del pulso | **0,48** (= 1,2 × `idle_pulse_min_ratio` 0,4) | |
| Pulso en reposo | periodo **2,5 s** (`idle_pulse_period_s`), seno suave | El ojo «respira» y el chip respira **más despacio y más bajo**. Los glifos del tablero nunca pulsan: este canal sigue reservado a Orox y lo suyo (L de T-244) |
| Luz que emite | **Ninguna.** Va en la capa «ojos» (capa 3) y no ilumina la sala ni a Orox (O-9) | Ninguna `OmniLight` hija del chip |
| Distancia a los ojos | ≥ 0,5 m en pose de reposo (cadera izquierda contra cabeza) | Con `socket_belt_L` se cumple de sobra |
| Lectura a 3,2 m | El piloto se ve como **un punto azul de 1–2 px**. **No** se pide leer la forma del chip a esa distancia; **tampoco** se acepta que desaparezca: carcasa y filos con ΔL\* ≥ 10 frente al traje | Captura a cámara de juego |

**Encendido (t = 3,5 s):** usa el parpadeo de los ojos de derrota, 0,45 s con ventanas apagadas en u ∈ [0,15, 0,30), [0,45, 0,55) y [0,70, 0,78). Los nombres y valores se copian **tal cual** de `orox.json` (`power_on_flicker_s`, `defeat_eyes.flicker_off_windows_u`). Después, el pulso. A la vez, los ojos hacen un solo destello de 0,1 s (`eyes_flash_s`): Orox «siente» el chip. Esto lo programa el gameplay-programmer; aquí solo se fija el aspecto.

---

## 4. El gancho, el cable y la lata

**Qué es:** el aparato con el que la casa de empeños baja cosas al sótano. Funciona de verdad y está viejo. **No** tiene aspecto de grúa de feria ni de garra de máquina de peluches; **tampoco** de gancho de carnicería limpio.

### 4.1 Piezas y medidas
| Pieza | Medidas | Forma | Material |
|---|---|---|---|
| **Cable** | Ø 6 mm. Tramo modelado de **1,0 m** con UV en repetición vertical; el programador lo escala en Y según la altura del techo | Acero trenzado (el trenzado va en normal map, con 8 lados de sección). Un punto con 3 o 4 hilos rotos que salen 5–10 mm | `dy_iron` #8C8F93 sucio con `dy_grime`; roughness 0,55–0,7; metallic 0,9 |
| **Grillete** que une cable y gancho | 0,05 × 0,04 m | En U con perno | `dy_rust` #6B3A1F con filos `dy_rust_light` #9A5A2E |
| **Gancho** | 0,14 m de alto, garganta de 0,045 m, sección de 0,012 m | Gancho de carga con **pestillo de seguridad roto** (doblado hacia fuera, el defecto propio) | Óxido `dy_rust` en 60–70 % de la superficie, hierro `dy_iron` en la cara interior por el roce; roughness 0,75–0,92; metallic 0,3 en el óxido y 0,85 en el hierro |
| **Lata de empeño** | 0,09 × 0,06 × 0,03 m | Caja de hojalata con tapa de bisagra **abierta 110°**, colgada del gancho por un **asa de alambre**. Por dentro, un lecho de cartón ondulado con la forma del chip. Una abolladura en una esquina | `ms_tin` #A3A29B **ensuciada**: albedo final sRGB 90–120 por canal con `dy_grime` en las juntas; roughness 0,55–0,7; metallic 0,85. Reflejo ≤ L\* 55 |
| **Etiqueta de empeño** | 0,040 × 0,022 m, con agujero reforzado y cordel de 0,06 m al asa | Cartón con una esquina doblada | `ms_tag` #A39274; tinta negra-azulada #1C1D21; **«0417»** a mano, con el 4 cerrado. Un sello de tinta roja desvaída al 30 % (#6B2A22, **no** `dy_led_red`) |

**Escala de conjunto:** del grillete al fondo de la lata hay ≈ 0,30 m. La lata queda a la altura de la mano de Orox (`hook_hand_height_m` = 0,6 m, provisional) y a 0,35 m delante de él (`hook_offset_m`). El **origen del conjunto** es el punto de enganche del cable (arriba del grillete), para que el programador mueva un solo nodo. Un hueso o un empty `hook_chip_slot` marca dónde va el chip dentro de la lata (orientado como en el lecho de cartón).

### 4.2 Triángulos, texturas y rutas
- **LOD0 del conjunto ≤ 1.400:** cable de 1 m 160, grillete 180, gancho con pestillo 520, lata con tapa y asa 400, etiqueta y cordel 100. No hay LOD1: solo está en pantalla 3,5 s y siempre cerca.
- **Atlas 512²** (albedo, normal y ORM) para todo el conjunto. La etiqueta ocupa ≥ 64 × 36 px del atlas.
- **«0417» a 3,2 m no se lee:** es una mancha clara con trazo oscuro, y se acepta. El número se lee en capturas cercanas y en el CRT. No se agranda la etiqueta para forzarlo.
- **Rutas:**
  - fuente `art/source/3d/props/pawn_hook.blend`
  - juego `game/assets/models/props/pawn_hook.glb`
- **Balanceo:** ±4° (`hook_sway_deg`), lo hace el código sobre el origen. El modelo no lleva animación propia; solo la tapa va en un hueso por si en el futuro hay que cerrarla.

### 4.3 Luz
El conjunto **no** lleva luz propia. Lo ilumina la bombilla L1 (#FFB46B). Al bajar, entra desde la oscuridad del techo hacia el cono de luz: el óxido se enciende en naranja y la lata da un solo brillo frío. Ese es el plano. Si el tech-artist necesita un rim, va en la capa de Orox, **no** en una luz nueva para el gancho.

---

## 5. Clips de Orox (artista 3D)

Ambos a **30 fps** (15 f = 0,5 s y 18 f = 0,6 s, como en `orox.json`). Rig v3 de 36 huesos. Los dos parten de y vuelven a la pose de `victory_loop`, con ±2° y ±1 cm por hueso en el primer y en el último frame, para que el fundido no salte (criterio de reentrada: el clip se puede reproducir dos veces seguidas sin estado roto).

### 5.1 `chip_take` — 15 f, toma en **f8**
| Frames | Qué pasa | Clave medible |
|---|---|---|
| f0 | Pose de `victory_loop` | Igual que su primer frame |
| f1–f3 | La cabeza sube 12–15° hacia la lata; el cuerpo se queda | Los ojos miran la lata antes que la mano: **anticipación de mirada** |
| f3–f6 | El brazo derecho sube y avanza; la mano se abre en pinza (pulgar e índice) | La muñeca llega a **≤ 0,03 m** del `hook_chip_slot` en f6 |
| f7 | Los dedos entran en la lata | Ninguna falange atraviesa la hojalata |
| **f8** | **Pinza cerrada sobre el chip.** El código pasa el chip a la mano derecha | Pulgar e índice a ≤ 0,005 m de las caras del chip |
| f9–f12 | La mano retrocede 0,15–0,20 m hacia el pecho; un pequeño tirón hacia abajo en f9 (el chip sale justo) | Overshoot de 1–2 cm en f11 |
| f13–f14 | La mano baja ante el vientre. La cabeza mira el chip (inclinada 8–10°) | En f14 el chip queda delante de la cadera izquierda, a ≤ 0,15 m de `socket_belt_L` |

Sin sacudidas, sin «¡bien!», sin manos al aire. Toma con desconfianza: la cabeza se echa 2–3 cm atrás mientras la mano avanza.

### 5.2 `chip_mount` — 18 f, montaje en **f12**
| Frames | Qué pasa | Clave medible |
|---|---|---|
| f0 | Viene de f14 de `chip_take` | Continuidad de ±1 cm en la mano |
| f1–f5 | La mano derecha cruza hacia la cadera izquierda; el torso gira 10–15° a la izquierda; la cabeza sigue la mano | El conector apunta a la normal del socket (±5°) desde f5 |
| f6–f10 | Aproximación lenta; en f9–f10 el conector entra en el puerto | Más lento que la aproximación: **ease-in** de 6 frames |
| f11 | Presión: la mano empuja 4–6 mm, el hombro baja 1 cm | |
| **f12** | **Encaje.** El código pasa el chip a `anchor_chip_01` (= `socket_belt_L`) | La cara de contacto del chip queda a **≤ 0,003 m** del puerto (como el socket respecto a la tela) |
| f13 | Microrebote de la mano (2–3 mm atrás): es el «clic» | Un solo frame |
| f14–f17 | La mano se aparta; el pulgar da **un golpecito** sobre la tapa en f15 (el gesto propio); vuelta a `victory_loop` | En f17, pose de `victory_loop` con ±2° y ±1 cm |

**Cuidado con los ojos:** en ningún frame de los dos clips la mano ni el chip tapan los ojos desde la cámara de juego. En f1–f5 de `chip_mount` la cabeza baja, pero la rendija sigue a la vista.

**Rutas:** acciones en el `.blend` de Orox v3 y exportadas en su glb, con los nombres exactos **`chip_take`** y **`chip_mount`** (los copia el código).

---

## 6. Sonidos (sound-designer): 4 piezas

Todo seco, cercano y de sótano. Nada musical: **ni** jingle de logro **ni** «power-up» de arcade, **tampoco** ruido de taller de ciencia ficción limpio. Rutas: `audio/source/sfx/<nombre>.wav` y `game/assets/audio/sfx/<nombre>.ogg`.

| # | Nombre | Cuándo (t desde WON) | Duración | Carácter |
|---|---|---|---|---|
| S1 | `sfx_hook_descend` | t = 1,2 s, dura todo el descenso | **1,4 s** + 0,3 s de cola | Polea de hierro sin engrasar arriba (fuera de cuadro, algo de reverb de sótano) y cable que roza; un tintineo de la lata contra el gancho al frenar (t ≈ 2,5 s). Para la subida se reutiliza el mismo sonido recortado a 1,0 s y sin el tintineo final: **no** hace falta un quinto sonido |
| S2 | `sfx_chip_take` | f8 de `chip_take` (t ≈ 2,87 s) | 0,4–0,6 s | Roce de la pinza en el cartón de la lata y un golpe metálico sordo de la hojalata al quedar libre (tin thud). Muy cerca y seco |
| S3 | `sfx_chip_seat` | f12 de `chip_mount` (t = 3,5 s) | 0,15–0,3 s | **Clic seco de conector**: plástico duro y metal, un solo transitorio y una cola corta de goma. Debe ser lo más nítido de la secuencia |
| S4 | `sfx_chip_power_on` | t = 3,5 s, encima del parpadeo | **0,45 s** | Chisporroteo eléctrico **con la misma voz** que el de los ojos de derrota: si ya existe ese sonido, se deriva de él (mismo timbre, más bajo y más corto). Los cortes de silencio siguen las ventanas de parpadeo de §3. Termina en un zumbido de 50 Hz de −30 dB que se apaga en 0,2 s |

Mezcla: S3 es el pico (−6 dBFS), S1 −14, S2 −12, S4 −10. Bus de SFX existente.

---

## 7. Texto: `chip_received_01`

**Dónde sale:** donde el game-designer decida (CRT del libro de deudas o rótulo de victoria). Se lee en < 3 s.

**Propuesta (recomendada):**
```json
"chip_received_01": {
  "es": "PRÉSTAMO: UN CHIP. INTERESES APARTE.",
  "en": "LOAN: ONE CHIP. INTEREST NOT INCLUDED.",
  "max_chars": 40,
  "context": "NUEVA (T-273). Primera victoria, al encajar chip_01 (t ≈ 3,5 s). La casa de empeños no regala: presta a su propio lote (0417). Tono seco, de recibo. Sin exclamaciones."
}
```

**Alternativas** (si el sitio pide menos caracteres):
- B. `"es": "LOTE 0417: UN CHIP. SE COBRA."` / `"en": "LOT 0417: ONE CHIP. IT'S BILLED."` (32)
- C. `"es": "LA CASA PRESTA."` / `"en": "THE HOUSE LENDS."` (16; para el CRT, al lado de `crt_debt`)

La recomiendo porque encaja con `crt_debt` («DEBE {n}», que nunca baja): el primer chip ya es deuda. Es humor de Tarantino, el de un recibo que dice más de lo que dice. **No** usar «¡Nuevo chip!», «Desbloqueado» ni nada que suene a logro.

La clave la lleva a `design/narrative/minesweeper3d/ui_text.json` el game-designer o el gameplay-programmer, junto con `new_keys`.

---

## 8. Criterios de aceptación (medibles)

| # | Criterio | Cómo se comprueba |
|---|---|---|
| A1 | `chip_01` mide 0,060 × 0,040 × 0,015 m (±3 mm), tiene el chaflán de 45°, 2 tornillos y el conector | Medida en Blender |
| A2 | LOD0 de `chip_01` ≤ 800 (techo 2.000); LOD1 ≤ 300; conjunto del gancho ≤ 1.400. Orox con todos los módulos ≤ 40.000 | Estadísticas con modificadores aplicados |
| A3 | Atlas de 512² para el chip y 512² para el gancho; 2 slots de material como mucho en el chip | Inspector del glb |
| A4 | Piloto: 0,25 cm², energía pico 1,2 y mínima 0,48, sin halo con el glow de `dark_room` activo; ninguna luz hija | Captura con y sin glow |
| A5 | Los ojos siguen siendo lo más brillante del cuadro; la luminancia del piloto es ≤ 60 % de la del iris | Medida en la captura de juego |
| A6 | Carcasa con ΔL\* ≥ 10 respecto al traje; ningún reflejo del chip, del gancho o de la lata pasa de L\* 55 | Medida en la captura de juego |
| A7 | `chip_take` y `chip_mount` duran 15 y 18 f a 30 fps; los frames de toma y de montaje caen en f8 y f12 con las tolerancias de §5; primer y último frame a ±2° y ±1 cm de `victory_loop` | Reproducción en Godot y en Blender, frame a frame |
| A8 | Ninguna mano ni el chip tapan los ojos en ningún frame, desde la cámara de juego | Hoja de contacto de f0, f6, f8, f12 y f17 |
| A9 | Chip montado a t ≤ 4,0 s (`mounted_deadline_s`); R reinicia sin gancho, cable, lata ni chip suelto (O-7) | Prueba en el juego |
| A10 | Los 4 sonidos tienen las duraciones de §6, están en sus rutas y S3 cae en f12 con un error ≤ 1 frame | Escucha en el juego |

**Capturas (modo desarrollo, D-021):** una hoja de contacto con el gancho a media bajada, la toma (f8), el encaje (f12) y Orox con el piloto encendido a cámara de juego.

---

## 9. Desglose propuesto (para el backlog)

| Sub | Quién | Qué | Depende de |
|---|---|---|---|
| T-273.1 | artista-3d (Paco) | `chip_01` (§2) y `pawn_hook` (§4): modelos, atlas y glb | — |
| T-273.2 | artista-3d (Paco) | Clips `chip_take` y `chip_mount` (§5) en el rig v3. Confirma `socket_belt_L` como ancla | T-273.1 (necesita el chip para medir la pinza) |
| T-273.3 | sound-designer | S1–S4 (§6) | — (en paralelo) |
| T-273.4 | gameplay-programmer (Sonnet, cableado) | Pone `anchor` = `socket_belt_L` en `orox.json`, carga los glb y los clips, añade `chip_received_01` a `ui_text.json` y aplica el piloto de §3 | T-273.1, T-273.2 y T-273.3 |
| T-273.5 | tech-artist (Sonnet, retoque) | Comprueba A4–A6 con la luz de `dark_room` (piloto sin halo, ningún reflejo > L\* 55) | T-273.4 |

Después: revisión in-game del CEO. Las notas van directas al autor de cada pieza.
