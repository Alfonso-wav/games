# Orox — ficha de personaje

T-145.3 y T-145.5 · Narrativa (Julia Jiménez) · 2026-12-15 · Modo desarrollo
Orden del CEO (2026-12-15): Orox es el nuevo protagonista. Tento, el topo, queda reservado para más adelante.
**Estado: premisa cerrada (D-016, A. El lote).** Orox está empeñado en *Empeños El Regreso* como el lote 0417 y paga la deuda resolviendo puzzles. La sala, las pantallas y la deuda se reaprovechan tal cual. Lo que sigue marcado **[PROPUESTA]** (módulos, rastros, brief) no es canon hasta que lo decida el CEO; la premisa sí lo es.
Manda `studio/IDENTIDAD.md`: lúgubre, hiperrealista, luz de cine, imperfecto, Tarantino en el montaje, cyberpunk en la tecnología.

## 1. Lo que es seguro (orden del CEO)
- **Pequeñajo, proporciones chibi:** cabeza grande, cuerpo corto.
- **Todo de negro.** La cabeza va cubierta, como un ninja. **Solo se ven los ojos.**
- **Ojos azules, enteros y brillantes, sin blanco.** No hay pupila ni esclerótica: dos óvalos de luz.
- **Se «chipea»:** gana módulos al superar puzzles y se los instala. El buscaminas actual es uno de esos módulos.

## 2. El gancho: ternura contra amenaza
Orox es lo más tierno de la pantalla y, a la vez, lo único que no sabemos qué es. Un niño disfrazado, un muñeco o un arma: el jugador no lo sabe, y el juego no se lo dice pronto.
- **La ternura** sale del tamaño, de la cabeza grande y de los gestos torpes, como inclinar la cabeza o tropezar con su propia tela.
- **La amenaza** sale de los ojos: no tienen blanco, no parpadean como los nuestros y brillan en la oscuridad. Además, cada módulo que se instala le vuelve un poco menos torpe y un poco menos suyo.
- **Regla de tono:** nunca se ríe de él la cámara y nunca hace monerías para el jugador. Es pequeño, no es una mascota. Que no se vea su cara es lo que da miedo.

## 3. Quién parece ser (sin cerrar)
- **Lo que se ve:** alguien diminuto, vestido como para no ser visto, en sitios donde no debería estar nadie de su tamaño.
- **Lo que se sospecha:** la tela tapa algo. Puede ser un niño, una máquina o nada (ver hipótesis §7). **Nadie le ha visto la cara, ni siquiera el jugador.** No lo enseñamos nunca, salvo que el CEO lo pida como clímax.
- **Qué quiere (a nivel de jugador):** completarse. Cada módulo le acerca a algo, y en los primeros capítulos no sabemos a qué.
- **Qué quiere (debajo):** salir por la compuerta, que se abre y se cierra. Y, sin decirlo, saber qué es. Nadie vino a por él y la deuda no baja, pero cada módulo le acerca a algo que la casa no ha previsto.
- **No habla.** Igual que Tento, su voz es lo que hace: el clic de un módulo al encajar, el roce de la tela y un zumbido muy bajo cuando se concentra. Sin palabras.

## 4. Cómo se expresa sin cara
Tiene tres canales: **parpadeo, intensidad del brillo e inclinación de cabeza.** El cuerpo lo apoya. Todo debe leerse a cámara de juego (IDENTIDAD regla 5).

| Estado | Ojos | Cabeza y cuerpo |
|---|---|---|
| Reposo | Brillo medio, estable. Parpadeo lento cada 4–7 s, de abajo arriba (al revés que nosotros: aquí empieza lo raro) | Respira con los hombros. La tela se mueve un poco |
| Curiosidad | El brillo sube un punto | Inclina la cabeza 15–20° y se queda quieto un instante de más |
| Concentración (sondeo, puzzle) | El brillo se estrecha: la tela de la capucha baja y tapa la mitad superior de los ojos (los ojos no cambian de forma, los tapa la tela) | Cabeza baja, hombros cerrados, quieto |
| Miedo o peligro cerca | El brillo baja casi a cero y parpadea deprisa, dos o tres veces | Se encoge. Retrocede un paso corto |
| Duda | Un ojo parpadea y el otro no (desincronizados) | Mira a un lado y vuelve |
| Alivio (victoria) | Los dos ojos se apagan un segundo y vuelven con brillo pleno | Se sienta en el suelo de golpe, como un niño cansado |
| Derrota [T-278] | Crepitan tres veces en 0,35 s y queman de más; con el fogonazo se apagan y, al volver la imagen, siguen apagados ([historial] ~~fogonazo, negro y, al volver la imagen, ojos que se encienden con un chisporroteo, como un tubo de neón viejo~~) | De pie, congelado en la pose `impact` del sondeo, con la palma en la losa; tras el negro sigue de pie, inmóvil, sin respirar, hasta R ([historial] ~~En el suelo, inmóvil hasta que se encienden los ojos~~) |
| Módulo nuevo | Durante un instante, los ojos cambian a otro patrón (barrido, retícula, parpadeo raro) y vuelven al azul | Rígido, cabeza un poco ladeada, como quien recibe una descarga |

- **Contraste con animación y juego (L-009, T-145.5):** a 2026-12-15 no hay modelo ni clips de Orox (T-145.4). El brief T-145.1 prevé `idle`, `walk`, `probe` y `flag`; `victory` y `defeat` los decide Yumiko. Reglas para cualquier clip: (1) **sondeo (D-018): se agacha y apoya la palma; el contacto es el instante del sondeo y la respuesta del juego es inmediata**. Curiosidad, concentración (tela que baja sobre los ojos) o inclinar la cabeza van durante el agacharse o después del contacto, nunca antes. (2) El foley de T-148 solo tiene pasos, roce de tela, parpadeo con chisporroteo y encaje de módulo: **no hay correr** («solo andar sigiloso») **ni respiración, tos ni jadeo**. Por eso «cuando corre» más abajo es solo una intención visual para Yumiko, no un clip. (3) [T-278] La derrota no usa clip propio: es el frame `impact` de `probe` congelado, de pie (spec O.4). [historial] ~~Mientras no existan, el cine usa el respaldo `cine_lying` → `defeat_loop` → `idle` (cine_director.gd), que es de Tento.~~
- **Imperfección obligatoria (IDENTIDAD):** el ojo izquierdo va con un pequeño retraso en cada parpadeo (≈ 2 fotogramas) y tiene un punto que brilla menos, como un píxel quemado. Es el defecto físico propio de Orox, igual que la cojera de Tento. Aquí empieza a sospecharse que no es del todo orgánico.
- **Cómo se mueve:** con pasos cortos y rápidos, y con frenadas en seco. Se pega a las paredes. Cuando corre, la tela le va detrás, demasiado larga para él, como si fuera ropa heredada. Se agacha en vez de esconderse: es tan pequeño que le basta.
- **Para look-dev:** los ojos son la regla D1 del GDD («luz de ojos», capa *eyes*). Emiten, **pero no iluminan la sala**. En la oscuridad total, Orox se queda en dos puntos azules: ese plano tiene que existir.

## 5. Brief visual (resumen para arte; manda la directora de arte)
- **Silueta, por orden de lectura:** dos ojos azules, la cabeza grande envuelta en tela y el cuerpo pequeño con la tela sobrante colgando.
- **Tela:** negra, pero no limpia (IDENTIDAD). Varias capas de vendas o trapo mate, cosidas a mano y descoloridas en los bordes, con quemaduras pequeñas, un remiendo de otro negro y polvo en los pliegues. Nada de traje de ninja de disfraz ni de armadura brillante.
- **Ojos:** azul frío y eléctrico, en óvalos enteros, sin pupila ni blanco. Llevan el píxel quemado del ojo izquierdo.
- **Dónde van los módulos:** **[PROPUESTA]** una ranura en la nuca bajo la tela, con un parche cosido con hilo de cobre. Cada módulo instalado deja una costura nueva o un cable que asoma: la tela cuenta cuántos lleva.
- **Prohibido:** máscara de ninja reconocible de cualquier obra, bandana con símbolo, katana o estrellas, capucha amarilla, chubasquero o sombrero (nada de Little Nightmares), y cara visible.

## 6. Qué significa «chiparse»
- **En el juego:** cada puzzle superado da un módulo. El módulo le da una capacidad. El buscaminas es el primero: el **módulo de sondeo**, que le deja sentir cuántas cargas hay alrededor de una losa, pero no dónde.
- **En la historia (el núcleo lúgubre):** cada módulo le da algo y le quita algo. Orox gana capacidades y pierde torpeza, y la torpeza era lo que le hacía tierno. Al final de la partida Orox es más eficaz y más inquietante. El jugador debería dudar si quiere el siguiente módulo.
- **Cyberpunk de segunda mano:** los módulos no son nuevos, ya han sido de otro. Llevan arañazos, etiquetas de inventario, cinta aislante y restos de otro dueño. **[PROPUESTA]** Cada módulo trae un rastro, como una inicial grabada, un número de lote o una mancha. Así se cuenta la historia sin texto.
- **Montaje Tarantino:** cada módulo es un **capítulo**. Tarjeta blanca sobre negro, `CAPÍTULO 1: EL SONDEO`, y un subtítulo corto de greguería. El orden puede ser no lineal: el juego puede empezar con Orox ya lleno de módulos, en el último capítulo, y rebobinar (`TRES MÓDULOS ANTES`). Instalar un módulo es un corte seco: un plano detalle de la ranura, el clic y negro.

## 7. Premisa: A. El lote (CANON, D-016, CEO 2026-12-15)

**Orox es una cosa empeñada.** Nadie recuerda quién lo dejó en el mostrador de *Empeños El Regreso*. La casa lo apuntó como el lote 0417, le puso una deuda de 3.112 fichas, lo baja al Cuarto de Abajo y lo usa de sondeador. Cada puzzle que resuelve paga un poco y le monta un módulo de segunda mano, una pieza de otro cliente que no volvió a por ella. Arriba siguen apostando: «¿SALE?». La sala, las pantallas CRT, la deuda y el Contable siguen igual.
- *Ternura y amenaza:* un niño olvidado en una casa de empeños… o un aparato que la casa va mejorando. La casa no lo sabe y no pregunta: para ella es un artículo usado.
- **Lo que la premisa cierra:** por qué está en el sótano (deuda), quién lo vigila (la casa y el Contable) y por qué es pequeño (cabe entre las losas y su paso no basta para disparar una carga, GDD v3 §6).
- **Lo que deja abierto:** qué es Orox, quién lo empeñó y qué hay bajo la tela. No se explica nunca en el prototipo.
- **Sondeo (D-018):** palma plana sobre la losa, sin vara.

**Descartadas por el CEO (D-016):** B. *La pieza que falta* (clínica de implantes, sala de pruebas) y C. *El ladrón pequeño* (cámaras acorazadas). Se conservan solo en el historial de la decisión (`production/decisiones.json`). B puede volver más adelante como giro de la historia («la casa lo compró en una clínica»), pero no es canon ni se escribe nada que dependa de ella.

**Tento** queda reservado: su ficha vive en `design/narrative/minesweeper3d/narrative.md` §3b. No sale en ningún texto del prototipo.

## 8. Textos que nombraban a Tento: HECHO en T-145.5 (premisa A, D-016)
Aplicado el 2026-12-15. `game/data/minesweeper3d/ui_text.json` es copia de `design/narrative/minesweeper3d/ui_text.json` (L-011): ingeniería comprueba que están sincronizados y pasa los tests.

**Texto que ve el jugador**
| Fichero | Clave o línea | Texto | Resultado |
|---|---|---|---|
| `ui_text.json` (+ copia en `game/data/…`) | `character_name` | «Orox» | Ya estaba (T-150). Solo cambia el `context` (canon D-016) |
| ídem | `crt_hesitate` | «EL BICHO DUDA» | **Sin cambio.** Ya no decía topo (T-150) y vale con A: la sala no le da nombre. Descartada «EL LOTE DUDA» para no tocar lo que ya integró ingeniería |
| ídem | `crt_ticker_11` | «EL BICHO NO ES SOCIO» | **Sin cambio**, mismo motivo |
| ídem | `round_title_sub_first`, `crt_debt_lot`, `crt_ticker_06`, `crt_ticker_14`, `crt_cam_shot7_sub` | «LOTE 0417» y variantes | **Se quedan tal cual**: con A el lote 0417 es Orox. Solo cambia el `context` de `round_title_sub_first` |
| ídem | `crt_ticker_17` | «CUOTAS SUJETAS A TOS» → **«CUOTAS SUJETAS A CHISPAS»** / «ODDS SUBJECT TO SPARKS» (ES 24, EN 22) | **Cambiado.** Orox no tose; el guiño pasa al chisporroteo de sus ojos tras la derrota |
| `game/scripts/vfx/crt_screens.gd` | líneas 214, 328 y 499 | respaldos en código | A 2026-12-15 ya no hay «TOPO» en ningún `.gd`, `.tscn` ni `.json` de `game/`. Los «LOTE 0417» de respaldo (328, 499) valen con A. Nada que hacer |
| Textura del cartel CUOTAS (`poster_odds_board`) | — | «CASA DEL SOTANO – LOTE 0417» | **Se queda** con A. El retoque del punto 9 de `T-051r-carteles.md` (separar 20 px) sigue siendo de arte y no depende de la premisa |
| Etiqueta del cuello (`tento_tag_label.png`) | — | `LOTE 0417 / 12.03.19 / DEBE 3 112 / sello CASA EMPEÑO` | **La textura ya vale**: nunca llevó «TOPO · SONDEADOR» (esa línea solo estaba en `narrative.md` §4.1). Ver §4.1 |

**Textos horneados en texturas para el artista-2d (Miri): ninguno obligatorio.** He revisado `poster_odds_board`, `poster_house_rules`, `tento_tag_label` y las etiquetas del decorado: ninguno nombra a Tento ni al topo. Solo anoto, sin tocar, tres cosas opcionales: (1) el fichero se llama `tento_tag_label` y quizá convenga renombrarlo a `lot_tag_label`; no lo hago yo, y cambia rutas de material; (2) el reverso de la etiqueta (`debe 3.112 — no fiar`, letra del Contable) no está pintado; (3) CUOTAS usa «MINA» y «BANDERA SOBRE MINA», fuera del vocabulario fijo (spec V.1). Nada de esto lo pide la premisa.

**Contextos y documentos (el jugador no los ve), cambiados**
- `ui_text.json`: los `context` de `character_name`, `round_title_sub_first`, `defeat_03`, `crt_odds_out`, `crt_hesitate`, `crt_odds_drop`, `crt_ticker_17`, `crt_ticker_01` y `cine_signature`.
- `design/narrative/minesweeper3d/narrative.md` v2.1: premisa §2, ficha de Orox §3, la de Tento movida a §3b como reservada, §4.1, §4.3, §4.4 y §6.
- `design/narrative/minesweeper3d/T-049-cine.md`: apertura, derrota y victoria reescritas para Orox (sin hocico, cojera, vara ni tos).

**Pendientes de otros puestos (no son de narrativa)**
- `design/gdd/minesweeper3d/gdd.md`: §2 (premisa), §3.4, §4.2 y las menciones en §6–§10 y D1–D2. Es de Johannes. Lleva todavía «Tento tosiendo», «tos» en §6.4 y la premisa «por decidir»: hay que cerrarlas con D-016.
- `design/gdd/orox/gdd.md` §9: la pregunta 5 («Quién es Orox») queda respondida por D-016 y la 6 por D-018. Es de Johannes.
- `design/level/minesweeper3d/plano-sala.md` y marcadores `End_*_Tento`, `Shot08_Tag` («etiqueta del cuello de Tento»): son nombres técnicos del nivel; no se renombran por narrativa.
- `game/scripts/autoload/audio.gd` (`TentoCough`, `TentoPant`): ingeniería y sonido deciden qué hacer con la tos y el jadeo, porque Orox no tose ni jadea (foley T-148).
- `design/data/minesweeper3d/cine_shots.json` y `board.json` (+ copias en `game/data/`): notas y nombres de sonidos (`tento_cough_*`, `tento_breath_*`) y claves `tento_fade_*`. Son nombres técnicos: si Orox no tose ni jadea, lo deciden sonido e ingeniería, no se renombran por narrativa.

## 9. Referencias (inspiración, nunca copia)
- [Glowing Eyes, Giant Bomb](https://giantbomb.com/wiki/Concepts/Glowing_Eyes): los ojos brillantes son un tópico de robot o de poseído. Por eso Orox lleva el píxel quemado y el parpadeo al revés: el tópico, roto con un defecto.
- [Art of silence in game design, Wayline](https://www.wayline.io/blog/art-of-silence-game-design): sin diálogo, la animación y el entorno cargan la historia. De ahí la tabla de §4 y el rastro de otro dueño en cada módulo.
- [Creating realistic emotions without visual realism, CMU ETC](https://www.etc.cmu.edu/projects/presence/index.php/lessons-learned-takeaways/creating-realistic-emotions-without-visual-realism): la emoción se lee con pocos canales si están bien medidos. Así se justifica limitar a Orox a ojos, cabeza y cuerpo.
- de la Serna (greguerías) para las tarjetas de capítulo de cada módulo, como ya hicimos en `round_title_sub_*`.
