# T-049 — Paquete de cine · El Cuarto de Abajo

Narrativa (Julia Jiménez) · modo desarrollo · Lo aprueba Johannes.
Fuentes: `studio/IDENTIDAD.md`, `narrative.md` v2 (§2, §4, §5), `ui_text.json` v2.0, GDD (casa de apuestas, deuda 3.112, pago 40, intereses 52, reposición 60).
**[T-145.5, D-016 A. El lote]** Este paquete se ha reescrito para **Orox** (lote 0417). Tento queda reservado y ya no sale en ningún plano. Los gestos de Orox son propuestas: su modelo y sus clips aún no existen (T-145.4), así que cada plano dice qué clip se usa mientras tanto (L-009). Orox **no tose, no jadea y no habla** (foley T-148).
Alcance: solo propuestas. No toca `ui_text.json`, ni `board.json`, ni pide personajes ni props nuevos. Todo se monta con la sala actual y Orox.

## 0. Reglas del paquete

- **Corte seco.** Sin fundidos entre planos, salvo el fundido a negro de la derrota (GDD §6.4). Música y ambiente cortan con la imagen.
- **Blanco roto sobre negro o sobre la CRT.** Sin colores de juguete. Sin exclamaciones.
- **Voz de la casa, nunca de Orox.** Orox no habla: roce de tela, zumbido bajo, clic de módulo y el contacto de la palma con la losa (el «toc» de la casa). Los textos son del Contable o de las CRT.
- **Humor negro sin gore ni muerte** (+12, regla «un sondeador muerto no paga»). Nadie se ríe de Orox ni de su ojo.
- **Vocabulario fijo:** baliza, carga, canaleta, compuerta. Nunca bandera, mina ni «has muerto».
- **Orden no lineal** (lo que pide la identidad). Dos herramientas, ambas baratas:
  1. La apertura **empieza por el final** [T-278]: enseña a Orox **de pie** en mitad de la sala, tiznado, con los ojos apagados, después de la derrota. Es la misma imagen con la que vuelve la derrota (spec O.4). Luego rebobina con una tarjeta («UNA HORA ANTES»). Lo que se ve es el aparato que se quedó sin corriente, no un cuerpo en el suelo, y el jugador pasa el resto del nivel sabiendo cómo acaba. ([historial] ~~enseña a Orox tumbado y los ojos encendiéndose tras la derrota, y luego rebobina con una tarjeta («UNA HORA ANTES»).~~)
  2. **La numeración empieza en 3.** La primera ronda es «CAPÍTULO 3: EL LOTE 0417». Los capítulos 1 y 2 «ya pasaron» (la deuda es de 3.112: lleva muchas noches). No se explica nunca. Es una decisión de `{n}` con desplazamiento +2; el game-designer o Fernando la fijan. Si Johannes prefiere empezar en 1, el resto del paquete no cambia.

### Tipografía de títulos (para Carla)
- **Título de capítulo:** estarcido de plancha de almacén, fuente sans condensada y pesada, **mayúsculas con interletraje muy abierto**, blanco roto (hueso, no blanco puro) con grano de tinta y borde comido por la humedad. Línea 1 pequeña (`CAPÍTULO 3`), línea 2 grande (el subtítulo).
- **Tarjeta de la casa** (derrota/victoria): sello de tampón rojo óxido, ligeramente girado 1–2°, sobre negro.
- **Voz del Contable:** a mano, minúsculas, en lápiz; solo en el reverso de la etiqueta y en la última línea de cada tarjeta final.
- **Sobre CRT:** mismo estarcido en fósforo verde-azul con barrido y aberración. Misma tarjeta, dos soportes.
- Tamaño de lectura: 1,2 s, no bloquea nada (§5 de la narrativa). Mínimo de 3 s para las tarjetas a pantalla negra de la apertura.

## 1. Tarjetas de capítulo (5 activas, 2 aparcadas)

Soporte: **N** = pantalla negra a pantalla completa. **C** = en el CRT M1 o M5 y, si se quiere, también overlay. Límites: subtítulo ≤ 22 caracteres. `{n}` = número de capítulo (con el +2 si se acepta).

| # | Título | Subtítulo | Cuándo aparece | Soporte | Duración |
|---|---|---|---|---|---|
| T1 | `EL CUARTO DE ABAJO` | *The Downstairs Room* (solo en EN, en una línea) | Fin de la apertura en frío, antes de la primera ronda. Una vez por sesión | N | 2,5 s |
| T2 | `UNA HORA ANTES` | `LA CASA ABRE A LAS OCHO` | Dentro de la apertura: el rebobinado tras la escena del chisporroteo | N | 2,5 s |
| T3 | `CAPÍTULO {n}` | `EL LOTE 0417` | Inicio de la primera ronda de la sesión (ya existe: `round_title_sub_first`) | N o C | 1,2 s |
| T4 | `CAPÍTULO {n}` | uno de `round_title_sub_01–12` (ya existen) | Inicio de cada ronda siguiente | C (M1) | 1,2 s |
| T5 | `CAPÍTULO {n}` | `LA PRIMERA BALIZA` | Primera baliza puesta en la sesión. Solo una vez por sesión | C (M5) | 1,2 s |
| T5 [T-049w] | *(texto igual)* | *(igual)* | **Idea B, cenital, solo como inserto en la CRT M5**, nunca como cambio de cámara de juego: durante esos 1,2 s M5 muestra un plano cenital fijo de la cuadrícula (38° de FOV vertical, unos 35 mm; marcador T5_TopDown, norte arriba, L1 en cuadro), Orox pequeño, la baliza recién puesta y el estarcido encima. Solo se mueve la sombra de la bombilla. Sin sonido nuevo: `chapter_cut_01.ogg` / `_02.ogg` alternados (valen para T3–T5). **Solo si la CRT M5 es dinámica**; si es textura fija, T5 se queda como está. No bloquea el input | C (M5) | 1,2 s |
**Tarjetas aparcadas (T-049a, Johannes): T6 `LA CASA SUDA` (racha de 2 victorias) y T7 `LA DEUDA TIENE HIJOS` (3 derrotas seguidas).** Fuera de la vertical slice: un contador de rachas no compensa. Se retoman después de la slice. Textos ES/EN archivados en la nota de §5.

Notas:
- T5 es una tarjeta de **evento** (greguería de bolsillo, formato de §5). Cuenta el estado de la partida sin explicarlo.
- Opcional, sin coste: en victoria y derrota, el mensaje de la casa (`victory_*` / `defeat_*`) puede ir bajo un rótulo `FIN DEL CAPÍTULO {n}` en tampón. Así cada ronda queda cerrada como un capítulo.
- Textos EN en §4.

## 2. Apertura en frío — «Lo que cobra la casa» (≈ 39 s)

Concepto: **empieza por el final.** El primer plano es el negro y el chisporroteo de los ojos de Orox tras la derrota; luego, tarjeta, y vemos cómo se llegó ahí. La escena termina en el primer «toc» (la palma sobre la losa) y corta a seco al título. Sin personajes nuevos: Orox, la sala, los CRT y el público de arriba (solo se oye).

Toda la imagen usa la sala actual (`design/level/minesweeper3d/plano-sala.md`, T-049ab): bombilla desnuda (L1), losa, compuerta sur (única salida), CRT del muro norte, cámara CAM 2 de la esquina, respiradero con neón rosa (muro este). CRT con numeración real: M1 cuotas, M2 vigilancia, M3 libro, M4 nieve, M5 avisos.

| Plano | T | Qué se ve | Qué se oye | Duración | Corte |
|---|---|---|---|---|---|
| 1 | 0:00 | Negro. Pasa la derrota entera, pero solo de oído [T-278] | Crepitar eléctrico seco, tres cortes en un tercio de segundo, muy cerca. Golpe sordo. Pitido de oído que se apaga despacio. Arriba, un murmullo contenido | 4 s | A secas |
| [historial] ~~1~~ | ~~0:00~~ | ~~Negro. Un pitido agudo de oído tocado, que se apaga~~ | ~~Pitido de oído, apagándose. Un chisporroteo seco y bajo, como un tubo que no arranca. Arriba, un murmullo contenido~~ | ~~4 s~~ | ~~A secas~~ |
| 2 | 0:04 | [T-278] Plano bajo, a ras de losa, aguantado: Orox **de pie** junto a la compuerta sur (marcador Shot02_Floor), congelado en la pose `impact` del sondeo, con la palma todavía cerca de la losa, la tela tiznada y el humo subiendo alrededor. Los dos óvalos azules están **apagados**: dos cuencas de cristal muerto. No se mueve nada salvo el humo y la bombilla, que se balancea. Clip: frame `impact` de `probe` congelado (spec O.4), sin respiración. A su izquierda, una lata abierta humea; se lee la etiqueta desteñida `MELOCOTÓN EN ALMÍBAR · 1 KG` | Polvo cayendo del techo. Aplausos lejanos de arriba. Sin chisporroteo de ojos (están apagados) y sin respiración | 5 s | A seca |
| [historial] ~~2~~ | ~~0:04~~ | ~~Plano bajo, a ras de losa: Orox tumbado boca abajo junto a la compuerta sur (marcador Shot02_Floor), inmóvil, la tela tiznada; en la oscuridad se **encienden dos óvalos azules**, el izquierdo un fotograma tarde y con un punto apagado. Clip: `cine_lying` (respaldo de Tento, ver nota de abajo). A su izquierda, una lata abierta humea; se lee la etiqueta desteñida `MELOCOTÓN EN ALMÍBAR · 1 KG`. La bombilla se balancea~~ | ~~Chisporroteo de ojos (`orox_eye_blink_01` y su cola; lo integra Alfonso). Polvo cayendo del techo. Aplausos lejanos de arriba. Sin respiración~~ | ~~5 s~~ | ~~A secas~~ |
| 3 | 0:09 | CRT M3: `REPOSICIÓN DE CARGA +60`, `DEBE 3.172` | Una moneda cae en algún sitio. Silencio de golpe | 3 s | A negro de golpe |
| 4 | 0:12 | **Tarjeta T2** `UNA HORA ANTES` / `LA CASA ABRE A LAS OCHO`. Estarcido hueso sobre negro | Silencio. El zumbido sube un tono | 3 s | A secas |
| 5 | 0:15 | Compuerta sur desde abajo, a ras de losa, en contraluz (Shot05_Hatch; el neón rosa L4 está en el muro este y no llega aquí). La trampilla se abre: cae polvo, asoma primero un pie pequeño envuelto en trapo y, detrás, **dos puntos azules** en la oscuridad | Bisagra, polvo, murmullo de arriba que crece | 4 s | A secas |
| 6 | 0:19 | CAM 2 · REC en CRT M2: picado de la esquina. Orox baja con pasos cortos y rápidos, pegado a la pared, la tela larga detrás. Clip `walk`. Código de tiempo `20:00:03` | Pasos pequeños (`orox_step_wet_01`), roce de tela. Pitido de cámara cada segundo | 4 s | A secas |
| 7 | 0:23 | Cartel NORMAS del muro sur, junto a la compuerta (Shot07_Sign, a 3,3 m, FOV 40). En cuadro se lee «NORMAS DEL SÓTANO … 5. LA DEUDA NO CADUCA. TÚ, SÍ.»; el 5 va en rojo. A esa distancia solo se leen el título y el 5. Orox pasa por delante sin pararse. *Opcional, solo si Yumiko hace el clip de curiosidad:* ladea la cabeza 15–20° un instante. Si no, solo camina (`walk`) | Roce de tela. Una risa arriba, aislada | 3 s | A secas |
| 8 | 0:26 | Primer plano de la etiqueta al cuello: `LOTE 0417` (textura ya pintada). Una mano de tela la gira y se ve el reverso: `debe 3.112 — no fiar` (el reverso no está pintado: propuesta para arte, ver narrative.md §4.1). Si no se pinta, el plano acaba en el anverso | Cordel, cartón, precinto de plomo | 4 s | A secas |
| 9 | 0:30 | Orox frente a la losa. Se agacha y apoya la **palma plana** sobre ella (D-018). Arriba se hace silencio total. La bombilla quieta. Clip `probe`; la cabeza no se mueve antes del contacto | Silencio absoluto un segundo | 3 s | A secas |
| 10 | 0:33 | Plano de la palma sobre la losa. **Toc** (el contacto). Los ojos, un parpadeo corto | Un solo «toc», seco y grave | 1 s | A negro |
| 11 | 0:34 | Negro. Texto en la CRT M5, sola en la oscuridad: `APUESTAS ABIERTAS` | Zumbido. Una moneda | 2 s | A secas |
| 12 | 0:36 | **Tarjeta T1** `EL CUARTO DE ABAJO` en estarcido hueso, con el rótulo EN debajo en una línea | Golpe grave de percusión (el de las cargas, sin explosión) | 3 s | A negro / entra la primera ronda |

Total: ≈ 39 s (T-049a: plano 3 original, CRT M1 repetido, retirado; tiempos renumerados).

Notas de montaje:
- **Sin música hasta el plano 12.** Solo ambiente. La música (si Hiroshi quiere) entra en el plano 4, un bajo de una nota en loop, cortado en el 10.
- **El plano 11 es el chiste:** después del toc, lo único que se ve es la apuesta abierta. La casa siempre abre otra.
- El número de la deuda del plano 3 (`3.172`) sale de 3.112 + 60, ya previsto en la narrativa v2 (derrota +60). El plano 8 cuenta la deuda de antes: nada contradice, es el flashback.
- Idea para otro soporte (sin acotar): el chiste «ESTE CUARTO LLEVA [ 0 ] DÍAS SIN INCIDENTES» no tiene cartel en la sala; podría ir en una CRT o en un texto de UI.
- [T-278] La derrota y la apertura ya no usan `cine_lying`: Orox no cae. El plano 2 de la apertura y el plano 3 de la derrota usan la misma postura, el frame `impact` de `probe` congelado de pie (spec O.4). Así ya no hace falta ningún clip de Tento ni rodar de lejos.
- [historial] ~~Si Fernando no puede hacer «tumbado» (derrota), usar el clip de derrota ya existente (`cine_lying`, boca abajo), que es exactamente eso. Misma postura en el plano 2 de la apertura y en el plano 3 de la derrota (T-049u). **[T-145.5]** `cine_lying` es hoy el clip del rig de Tento: hasta que Yumiko entregue el de Orox (T-145.4), la postura sirve, pero la cojera y la vara no deben verse. Si se ven, el plano se rueda de lejos o se retrasa.~~
- **[T-145.5] Sonido:** el foley de Orox (T-148) no tiene tos, jadeo ni respiración, y tampoco sonidos propios de derrota o victoria. Donde antes había tos o respiración, entra el chisporroteo de ojos (`orox_eye_blink_01`) y silencio; lo monta Alfonso al integrar. El «toc» de la palma sobre la losa reutiliza el de sondeo existente; si suena a vara, se pide uno nuevo.

## 3. Guion de derrota (≈ 12 s) — «No sale»

> **[T-137b, D-014]** En juego, antes de este guion hay **1,5 s** (`defeat_lead_in_s`, 1,5–1,8 s) del plano de la losa de T-132 (cámara de juego, ver spec T-003 §V.5.1). La D1 de abajo no cambia; la derrota completa dura **13,5 s** y R la aborta en el acto.

Se monta sobre el crepitar de ojos, el fogonazo y el negro (spec O.4; GDD §6.4 v3.3, T-278). Reutiliza `defeat_*`, `crt_loss_big`, `crt_new_odds`, `crt_debt_charge`, `crt_loss_ticker`. ([historial] ~~Se monta sobre el fogonazo, el negro y el chisporroteo de ojos (en el GDD §6.4 aún dice «tos», que era de Tento; es de Johannes).~~)

| Plano | T | Imagen | Sonido / texto | Duración | Corte |
|---|---|---|---|---|---|
| 1 | 0:00 | [T-278] Orox de pie, con la palma en la losa, clavado. Los ojos fallan tres veces y queman de más (0,35 s). Fogonazo blanco de la carga, 2 frames: los ojos se apagan en ese frame. Corte a negro | Crepitar eléctrico seco. Golpe sordo. Pitido de oído | 1,5 s | A negro |
| [historial] ~~1~~ | ~~0:00~~ | ~~Fogonazo blanco de la carga, 2 frames. Corte a negro~~ | ~~Golpe seco. Pitido de oído~~ | ~~1,5 s~~ | ~~A negro~~ |
| 2 | 0:01,5 | Negro. Arriba, aplausos contenidos [T-278] | Pitido de oído que se apaga. Aplauso breve, de cuatro manos. Sin chisporroteo: los ojos ya están apagados | 2,5 s | A secas |
| [historial] ~~2~~ | ~~0:01,5~~ | ~~Negro. Un chisporroteo bajo, y arriba, aplausos contenidos~~ | ~~Chisporroteo (`orox_eye_blink_01`, cola). Aplauso breve, de cuatro manos~~ | ~~2,5 s~~ | ~~A secas~~ |
| 3 | 0:04 | [T-278] Vuelve la imagen: humo y polvo. Orox sigue **de pie** sobre la losa del tablero, a media sala (marcador End_D3_TileTrunk, Orox en 10, 0.05, -6.2; frame `impact` de `probe` congelado, misma postura que el plano 2 de la apertura), tiznado, con los ojos **apagados**. No respira ni se mueve. La bombilla se balancea y su luz le pasa por encima como si fuera un mueble. La lata no sale: queda junto a la compuerta, fuera de cuadro | Polvo. Silencio de la sala. Sin respiración | 3 s | A secas |
| [historial] ~~3~~ | ~~0:04~~ | ~~Vuelve la imagen: Orox tumbado boca abajo sobre la losa del tablero, a media sala (marcador End_D3_TileTrunk, Orox en 10, 0.05, -6.2; clip `cine_lying`, misma postura que el plano 2 de la apertura), inmóvil, tiznado; los ojos se encienden con un chisporroteo, como un tubo de neón viejo, el izquierdo un fotograma tarde. La lata no sale: queda junto a la compuerta, fuera de cuadro (la etiqueta `MELOCOTÓN EN ALMÍBAR · 1 KG` se lee en el plano 2 de la apertura)~~ | ~~Polvo. Los ojos chisporrotean. Sin respiración~~ | ~~3 s~~ | ~~A secas~~ |
| 4 | 0:07 | CRT M1: `NO SALE` grande y `CUOTAS NUEVAS`. M3 al lado: `REPOSICIÓN DE CARGA +60` | Zumbido, moneda | 2,5 s | A secas |
| 5 | 0:09,5 | Negro. Tampón rojo girado: una de `defeat_01–03` («Esa lata sí estaba.»). Debajo a lápiz: `— el Contable` | Sello de tampón. Silencio | 2,5 s | A negro |

Voz de la casa (opción de remate, `defeat_final`): *«La casa cobra. Vuelve cuando quieras.»* — en lápiz. Cabe en un segundo plano de 25 caracteres si se parte en dos líneas.

## 4. Guion de victoria (≈ 12 s) — «Sale»

Sin saltos ni bailes: alivio, no alegría (narrative.md §3.3). Reutiliza `victory_*`, `crt_win_big`, `crt_pay`, `crt_debt_interest`, `crt_win_ticker`.

| Plano | T | Imagen | Sonido / texto | Duración | Corte |
|---|---|---|---|---|---|
| 1 | 0:00 | Última losa abierta. Orox, de pie al borde de la canaleta, **se sienta en el suelo de golpe**, como un niño cansado (los dos ojos se apagan un segundo y vuelven a brillo pleno). **[Propuesta sin clip propio]**: hasta que Yumiko lo haga, se usa el `victory` existente o `idle`, sin vara. Luz de la bombilla quieta | Roce de tela. El murmullo de arriba se apaga. Sin respiración ni jadeo | 3 s | A secas |
| 2 | 0:03 | La compuerta sur se entreabre y deja una franja de luz fría. Orox, de espaldas, la mira sin moverse | Un chirrido de bisagra de metal, corto | 2,5 s | A secas |
| 3 | 0:05,5 | CRT M1: `SALE` grande y `PAGA 40 FICHAS`. M3 en dos golpes (T-384): `PAGA +40` / `DEBE 3.072`; a 1,4 s, corte seco: `INTERESES +52` / `DEBE 3.124` | Moneda con el pago. Arriba, un «oh» de decepción | 3 s | A secas |
| 4 | 0:08,5 | La franja de luz de la compuerta se cierra de golpe. Orox no se ha movido (en el suelo, o de pie si no hay clip de sentarse) | Golpe seco de compuerta. Silencio | 1,5 s | A negro |
| 5 | 0:10 | Negro. Tampón: una de `victory_01–03` («La casa paga. Poco.»). A lápiz: `— el Contable` | Sello de tampón | 2 s | A negro |

El chiste: gana, la compuerta se entreabre y se cierra; la deuda baja a 3.072 un segundo y medio y los intereses la dejan en 3.124 (+12 neto). Regla única: `board.json` › `house._debt_rule` (T-384).

## 4b. [T-049w] Cámara y sonido J/L de derrota y victoria

Propuesta de Julia para que Johannes la apruebe en una ronda. Aplica las ideas A, C y D de `research/knowledge/narrativa.md` (T-068, Carlos). No cambia duraciones, textos, claves ni props: **derrota 12 s, victoria 12 s**. Sigue valiendo todo §0 (corte seco, sin fundidos salvo el negro de la derrota, Orox no habla, el Contable solo en voz o en CRT).

**Nota honesta:** la sección T-068 trae las ideas A–D pero **no trae tabla de FOV** (comprobado, no está en el fichero). La tabla de abajo es mía. Se calcula como FOV **vertical** de Godot con sensor 36×24 mm (`fov = 2·atan(12/f)`). Fernando la ajusta de ojo en pruebas.

| Lente | FOV vertical | Uso aquí |
|---|---|---|
| 18 mm | 67° | A ras de losa: derrota plano 3 |
| 24 mm | 53° | Compuerta sur, encuadre fijo, Orox de espaldas (victoria 2 y 4) |
| 35 mm | 38° | Plano general de sala (derrota 1, victoria 1) |
| 50 mm | 27° | CRT de frente (derrota 4, victoria 3) |

Reglas de cámara (Los odiosos ocho, ASC): **solo cámara fija o dolly lento. Sin zoom, sin mano, sin snap zoom.** Aguantar el plano es el recurso, no el corte.

**J** = el sonido del plano siguiente entra antes de la imagen. **L** = el sonido del plano que sale sigue sobre el nuevo. Todos los ficheros son de `audio/briefs/T-045-audio.md` (§Cine); el T de abajo es el de las tablas §3 y §4.

### Derrota (12 s) [T-049w]

| Plano | Cámara [T-049w] | Sonido J/L [T-049w] | Corte |
|---|---|---|---|
| 1 · 0:00 | 35 mm (38°), fija, general de la sala. [T-278] Primero 0,35 s de crepitar de ojos con Orox de pie; después, el fogonazo ocupa 2 frames | [T-278] `orox_eye_blink_01` recortado en tres cortes secos bajo el crepitar. `defeat_drain.ogg` arranca bajo el fogonazo; el chasquido de relé cae justo en el negro. `tinnitus_loss.ogg` entra en el negro | A negro, seco |
| [historial] ~~1 · 0:00~~ | ~~35 mm (38°), fija, general de la sala. El fogonazo ocupa 2 frames~~ | ~~`defeat_drain.ogg` arranca bajo el fogonazo; el chasquido de relé cae justo en el negro. `tinnitus_loss.ogg` entra en el negro~~ | ~~A negro, seco~~ |
| 2 · 0:01,5 | Negro | **J:** `crowd_murmur_loop.ogg` sube en el negro (el aplauso contenido de arriba). [T-278] No entra chisporroteo antes de la imagen: los ojos vuelven apagados (no hay respiración) | A secas |
| [historial] ~~2 · 0:01,5~~ | ~~Negro~~ | ~~**J:** `crowd_murmur_loop.ogg` sube en el negro (el aplauso contenido de arriba). 0,5 s antes de la imagen (en 0:03,5) entra el chisporroteo de los ojos de Orox (no hay respiración)~~ | ~~A secas~~ |
| 3 · 0:04 | **Idea A, versión a ras de losa** [T-278]. 18 mm (67°), cámara pegada al suelo, mirando hacia arriba a Orox **de pie**, contrapicado. Los dos ojos azules están **apagados**, recortados contra la bombilla L1, que se balancea detrás. Fija, 3 s, sin movimiento de cámara | Murmullo de arriba a mitad de nivel. Sin chisporroteo y sin música | A secas |
| [historial] ~~3 · 0:04~~ | ~~**Idea A, versión a ras de losa** (no hay losa levantada). 18 mm (67°), cámara pegada al suelo, a ras de losa, mirando a Orox. Orox (`cine_lying`, boca abajo) está inmóvil con la cabeza girada hacia nosotros; **los dos ojos azules se encienden en la oscuridad con un chisporroteo**; la bombilla L1 detrás, balanceándose. Fija, 3 s, sin movimiento de cámara~~ | ~~Murmullo de arriba a mitad de nivel, bajo el chisporroteo. Sin música~~ | ~~A secas~~ |
| 4 · 0:07 | 50 mm (27°), fija, de frente a M1 con M3 al lado. Sin dolly | **L corto:** el murmullo de arriba se corta en el corte a este plano (silencio de la casa). Suena solo `crt_hum_loop.ogg` y la moneda | A secas |
| 5 · 0:09,5 | Negro, tampón. Es gráfico, sin cámara | **L:** el zumbido de la CRT sigue 0,5 s sobre el negro. Después `stamp_house_01.ogg` / `_02.ogg` en el fotograma de aparición, y `pencil_sign.ogg` con la firma | A negro |

### Victoria (12 s) [T-049w]

| Plano | Cámara [T-049w] | Sonido J/L [T-049w] | Corte |
|---|---|---|---|
| 1 · 0:00 | **Idea C, versión corta.** 35 mm (38°), **dolly lateral muy lento paralelo a la canaleta** (≈ 0,3 m/s, sin zoom). Orox se sienta en el suelo de golpe (alivio) | Roce de tela. `crowd_murmur_loop.ogg` baja hasta cero. **J:** `hinge_rust.ogg` entra 0,5 s antes del plano 2, sobre la cola del plano 1 | A secas |
| 2 · 0:03 | 24 mm (53°), **fija, baja**, Orox en primer término de espaldas y pequeño; al fondo, la compuerta sur y la franja de luz fría. Profundidad, no corte | El chirrido ya suena (J). Sin música | A secas |
| 3 · 0:05,5 | 50 mm (27°), fija, de frente a M1 y M3 | Moneda. Arriba, un solo «oh» de decepción | A secas |
| 4 · 0:08,5 | **Mismo encuadre fijo que el plano 2** (24 mm). La franja se cierra de golpe; Orox no se ha movido | Portazo seco con el golpe final de `hinge_rust.ogg` (no hay fichero de portazo). **L:** su cola sigue 0,4 s sobre el negro | A negro |
| 5 · 0:10 | Negro, tampón | `stamp_house_01.ogg` o `_02.ogg` y `pencil_sign.ogg` | A negro |

Sobre esta propuesta:
- **Idea A (derrota 3) [T-278]:** no hay losa levantada, así que la cámara va a ras de losa: 18 mm, contrapicado hacia los ojos apagados de Orox, que está de pie. El `clip` es el frame `impact` de `probe` congelado. ([historial] ~~**Idea A (derrota 3):** no hay losa levantada, así que la cámara va a ras de losa: 18 mm, mirando a los ojos de Orox desde el suelo. El `clip` es el mismo (`cine_lying`).~~)
- **El aplauso breve** de derrota 2 no tiene fichero propio. Se usa `crowd_murmur_loop.ogg` subido de nivel. Si Johannes quiere aplauso de verdad, hay que pedirlo a Hiroshi; **no existe**.
- **Portazo:** no hay fichero propio (ver victoria 4). Se corta la cola de `hinge_rust.ogg`, o se pide uno nuevo.
- Idea D (J/L con el público) queda repartida: J en derrota 2 y victoria 1→2; L en derrota 4→5 y victoria 4→5.
- Idea B (cenital) no entra en derrota ni victoria: ambas son planos de sala con Orox, y el cenital quita la cercanía. Ver nota en T5.
- Sin escucha del sonido. Los tiempos J/L (0,4–0,5 s) son de partida y se afinan de oído al integrar.

## 5. Claves nuevas propuestas para `ui_text.json`

**Estado (T-049d): las 7 claves aprobadas ya están en `ui_text.json` v2.1.** Descartadas: `round_title_sub_streak_win` (ES `LA CASA SUDA` / EN `THE HOUSE SWEATS`) y `round_title_sub_streak_loss` (ES `LA DEUDA TIENE HIJOS` / EN `DEBT HAS CHILDREN`), aparcadas con T6/T7; `victory_door`, `crt_odds_open` y `crt_debt_after_loss`, sustituidas por `crt_ticker_03` y `crt_debt`. La tabla de abajo es el archivo de la propuesta original.

Formato: clave · ES · EN · max_chars. Todas «NUEVA».

| Clave | ES | EN | Máx. |
|---|---|---|---|
| `cine_title_card` | EL CUARTO DE ABAJO | THE DOWNSTAIRS ROOM | 25 |
| `cine_before_title` | UNA HORA ANTES | ONE HOUR EARLIER | 22 |
| `cine_before_sub` | LA CASA ABRE A LAS OCHO | THE HOUSE OPENS AT EIGHT | 25 |
| `round_title_sub_flag` | LA PRIMERA BALIZA | THE FIRST BEACON | 22 |
| `round_title_sub_streak_win` | LA CASA SUDA | THE HOUSE SWEATS | 22 |
| `round_title_sub_streak_loss` | LA DEUDA TIENE HIJOS | DEBT HAS CHILDREN | 22 |
| `round_end_chapter` | FIN DEL CAPÍTULO {n} | END OF CHAPTER {n} | 25 |
| `cine_signature` | — el Contable | — the Accountant | 20 |
| `defeat_final` | La casa cobra. Vuelve cuando quieras. | The house collects. Come back anytime. | 40 |
| `victory_door` | La puerta se cierra. La deuda sube. | The door shuts. The debt rises. | 40 |
| `crt_odds_open` | APUESTAS ABIERTAS | BETS ARE OPEN | 18 |
| `crt_debt_after_loss` | DEBE {n} | OWES {n} | 14 |

Notas:
- `crt_odds_open` y `crt_debt_after_loss` duplican claves que ya existen (`crt_ticker_03`, `crt_debt`). Solo hace falta nombre nuevo si se quieren textos distintos; si no, se reutilizan.
- `victory_door` es opcional: solo si se quiere rotular la puerta. En el montaje base la puerta se ve y no se escribe.
- `round_title_sub_streak_*` ≤ 22: «LA DEUDA TIENE HIJOS» son 20, «LA CASA SUDA» son 12.
- Racha: la lógica de «2 victorias» / «3 derrotas» es decisión del game-designer. Narrativa solo fija el texto.

## 6. Referencias (inspiración, no copia)

- Cine de capítulos (tarjetas blancas sobre negro, estructura fuera de orden): Pulp Fiction, Reservoir Dogs, Se7en (días rotulados). Se toma solo el principio (tarjeta + corte seco + empezar por el final). Fuente: <https://tvtropes.org/pmwiki/pmwiki.php/Main/OnscreenChapterTitles>, <https://www.studiobinder.com/blog/what-is-a-non-linear-plot-definition/>.
- Greguerías de de la Serna para los subtítulos (ya en narrativa v2).
- Carteles de seguridad laboral (contador de días sin incidentes) y de veladas de boxeo, vueltos del revés.
- Nada de frases ni tipografías de ninguna película.

## 7. Riesgos y decisiones para Johannes

1. **Numeración desde 3**: gracioso, pero a un jugador nuevo le puede parecer error. Mitigación: la apertura enseña la tarjeta T2 y la deuda de 3.112; si molesta, empezamos en 1.
2. **Apertura de 39 s**: pasa de la regla «sin bloquear». Debe poder saltarse con cualquier tecla (la primera vez, no). Recomiendo: obligatoria solo en el primer arranque.
3. Los planos 6 (CAM 2) y 11 (CRT sola en negro) piden que las CRT sean dinámicas. Si son texturas fijas, el 6 se sustituye por un plano fijo del cuarto y el 11 se corta. (Numeración tras quitar el plano 3; el texto de «Aprobación T-049a» usa la numeración antigua.)
4. Los estados de racha (T6, T7) quedan aparcados: necesitan contador de rachas en lógica. Bastan T1–T5.

## Aprobación T-049a

Johannes (director creativo) · 2026-12-14 · Veredicto global: **Aprobado con cambios**.

1. **Numeración desde 3 — Aprobado.** Es orden no lineal barato y la apertura (T2 + deuda 3.112) ya lo justifica. Se mantiene el desplazamiento +2; que sea un dato, no código (ver claves para Kenji).
2. **Apertura en frío — Aprobado con cambios.**
   - Propuesta de Julia aceptada: obligatoria solo en el primer arranque, saltable desde el segundo. Empezar por la derrota es el pilar de montaje.
   - Cambio: **cortar el plano 3** (CRT M1 repetido, el plano 4 ya da la deuda). Apertura ≈ 39 s. El resto de planos queda igual.
   - T1 una vez por sesión. El indicador «ya vista» se guarda en la config de usuario, no en la partida (la casa sigue sin guardado de juego).
3. **Tarjetas de evento — Aprobado con cambios.** Quedan **T1–T5**. **T6 y T7 fuera** de la vertical slice: un contador de rachas no compensa y más vale pequeño y redondo. Quedan aparcadas para después de la slice.
4. **Cifras de deuda — Aprobado, sin cambios.** `house` de `board.json` ya cumple: `payout_win` 40 − `interest_win` 52 = deuda +12 neto (3.112 → 3.124); `reload_fee_loss` 60 = derrota +60 (3.112 → 3.172); `debt_never_decreases` true. Falta solo el desplazamiento de capítulo (ver Kenji).
5. **Claves de `ui_text.json` — Aprobado con cambios.** De 12 pasan a **7**:
   - **Entran:** `cine_title_card`, `cine_before_title`, `cine_before_sub`, `round_title_sub_flag`, `round_end_chapter`, `cine_signature`, `defeat_final`.
   - **Fuera:** `round_title_sub_streak_win` y `round_title_sub_streak_loss` (T6/T7 aparcadas); `victory_door` (la puerta se ve, no se escribe); `crt_odds_open` y `crt_debt_after_loss` (duplican `crt_ticker_03` y `crt_debt`: se reutilizan).
   - Límites OK: `cine_before_sub` ES 23 y EN 24 caracteres (máx. 25).

### Para Kenji (game-designer) y Julia
- Kenji, en `board.json` → `house`: añadir `chapter_number_offset: 2` (el `{n}` visible = ronda + 2).
- Kenji, nueva sección `cine` (solo datos): `opening_skippable_after_first_run: true`, `opening_total_s: 39`.
- Julia: pasar las 7 claves a `ui_text.json` (o entregárselas a Kenji), retirar T6/T7 y las 5 claves descartadas del paquete, y quitar el plano 3 del guion de la apertura renumerando los tiempos.

### Para Fernando (integración)
- Apertura de 39 s: obligatoria solo la primera vez, cualquier tecla la salta después. Flag `cine_seen` en config de usuario.
- Plano 7 (CAM 2) y plano 12 (CRT sola en negro) requieren CRT dinámicas; si son texturas fijas, aplicar el plan B de Julia (§7.3).
- Derrota y victoria se montan sobre los clips existentes; sin personajes ni props nuevos.

### Para Carla (tipografía, ya en marcha)
- Sin cambios: se aprueba el estarcido hueso sobre negro, tampón rojo óxido girado 1–2° y lápiz del Contable tal como están en §0. Solo se pide que el interletraje abierto no rompa el límite de 22 caracteres del subtítulo.

### T-049j — Tarjeta T3 tras la apertura (Johannes, 2026-12-14)
**Decisión: se mantiene por defecto (`bg: "black"`, `blocks_input: true`, 1,2 s). Sin cambios en `cine_shots.json`.**
Por qué: el negro con la tarjeta es el corte seco que cierra la apertura y abre la partida (montaje Tarantino), y 1,2 s es un coste mínimo; la fricción de quien repite ya la absorbe la apertura saltable desde el segundo arranque.
Reversible: si en pruebas la T3 estorba en rondas repetidas, pasar a `bg: "none"` y `blocks_input: false`. Apertura efectiva ≈ 40,2 s solo en el primer arranque.

### T-049x — Revisión de §4b [T-049w] (Johannes, 2026-12-15)

1. **§4b — Aprobado con cambios.** Por qué: cámara fija o dolly lento, aguantar el plano y J/L baratos son el montaje Tarantino que pide la identidad, y no tocan duraciones (12 s + 12 s), clips, textos ni props. Cambios: (a) la tabla de lentes es punto de partida, Fernando la ajusta de ojo; (b) los tiempos J/L (0,4–0,5 s) se afinan de oído al integrar; (c) derrota 3: si el hueco de la losa no se puede mostrar, vale el fallback de Julia (18 mm a ras de losa); ([historial] ~~el clip `cine_lying` no se cambia~~; T-278: frame `impact` de `probe` de pie); (d) sin zoom ni mano, regla fija.
2. **Cenital en T5 (CRT M5) — Aprobado, condicionado.** Por qué: como inserto de 1,2 s dentro de la CRT da el único plano «de dios» del juego sin romper la cámara de sala, y el cenital sirve para seguir la acción (baliza recién puesta). Condición de Julia mantenida: solo si la CRT M5 es dinámica; si es textura fija, T5 se queda como está. No bloquea input. Nunca en derrota ni victoria.
3. **Audios nuevos — No hacen falta.** Por qué: la vertical slice se resuelve con `crowd_murmur_loop.ogg` subido de nivel y la cola de `hinge_rust.ogg`; pedir aplauso y portazo a Hiroshi cuesta GPU y tiempo por un matiz que se oye una vez por partida. Reabrir en modo hito si, al escuchar la integración, el portazo suena a bisagra y no a golpe.
