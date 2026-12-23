# Brief — Tento v2, dirección A «Capataz» (T-021)

> **T-573: derrota alineada a spec T.4.1 v2.13** (30 fps: `defeat` f0–f14, `defeat_loop` f0–f59; contacto del pecho con el suelo en f10, *squash* en f11; banderitas salen del carcaj en f2–f9, obligatorio; mínimo aceptado: se quedan en el carcaj).
>
> **T-565: tiempos de derrota = spec T.4** (`defeat` 15 f / 0,5 s; ~~impacto f10–f11~~ contacto f10, *squash* f11 (T-573), con el fogonazo en t=0,35 s; corte a negro en t=0,45 s; `defeat_loop` 60 f entra dentro del negro).
>
> **T-564: derrota alineada a spec T.4 v2.12** (tumbado boca abajo, vara floja a un palmo de la mano, arnés torcido sobre la espalda, bigotes caídos).
>
> **T-562: alineado a GDD v4 §4.2.** Tento va sin casco, chaleco, gafas ni linterna; lleva arnés de cuero, tubo de lata y etiqueta. Contraluz ámbar D1; el cian solo es derrame del gobo. Derrota: arnés torcido sobre la espalda, bigotes caídos, vara floja.

Director de arte · 13-12-2026 · **v2.1** (T-021.A0: §4 alineado con spec v1.3 §14 y GDD v1.3 §10).
Sustituye al brief G de `brief_3d.md` y a la parte de Tento de `brief_animation.md` (v1, descartados:
L-001, L-005). Desglose de tareas: `art/plans/T-021-desglose.md` (IDs `T-021.A*`).

**Qué manda:** en tiempos y marcas de animación manda la spec `design/specs/minesweeper3d/T-003-core.md`
§14; en nombres de clip, el pipeline T-019 §3 (L-006). Si este brief y la spec no coinciden, gana la spec
y se avisa al director de arte.

## 0. Leer antes de empezar (obligatorio)

1. **Imagen objetivo (R1):** columna A de `art/concepts/tento_v2/lineup.png` y
   `art/concepts/tento_v2/lineup_gamecam.png`. Propuesta: `art/concepts/tento_v2/propuesta.md` §A.
2. Guía de estilo `art/style-guide/minesweeper3d/style-guide.md` **§7 v2** (medidas, paleta,
   contraste, locomoción), §7.6 (vara) y §7.7 (originalidad).
3. `production/lecciones.md`: L-001 a L-009 (para animación, sobre todo L-004, L-006, L-007 y L-009).
4. Pipeline de animación: `production/reports/T-019-pipeline-animacion.md` §2–§4.
5. **Animador:** spec `design/specs/minesweeper3d/T-003-core.md` §14 (tabla de clips, «Gestos de A» y
   transiciones) y GDD `design/gdd/minesweeper3d/gdd.md` §10 (animaciones).

Las medidas son **tolerancias alrededor de la imagen**. Si algo sale bien en números y mal a la
vista, está mal.

## 1. Qué es y para qué sirve

Tento es el protagonista y lo único que se mueve en el tablero. Se ve casi siempre **desde la cámara
de juego (45°, 10 m), de espaldas o en 3/4 trasero**, sobre losas de 1,9 m. Tiene que decir de un
vistazo: dónde está (arnés de cuero y contraluz ámbar), hacia dónde mira (hocico con punta rosa), que es quien pone las
banderas (carcaj con tres banderitas, que **no se vacía**: GDD §4) y cómo se siente (cuerpo y ojos).

## 2. Construcción (R5: prohibido unir primitivas)

- Malla del cuerpo **única** (cabeza, hocico, torso, brazos, palas y piernas), construida con
  **Skin modifier o subdivisión** a partir de un esqueleto de formas, aplicada y con
  **retopología** limpia. Simetría en X.
- **0 n-gons**, polos solo donde no deforman (nunca en hombro, codo, cadera ni rodilla).
- Sombreado comprobado en **matcap** en cada entrega: sin manchas, pellizcos ni facetas raras.
  Normales suaves; «Smooth by Angle» solo en piezas rígidas.
- Loops de deformación (ya en la malla en bloque, porque la prueba de andar los pone a prueba):
  - 3 en hombros (más uno diagonal en el deltoides), codos (cuña interior), caderas (pliegue bajo el
    glúteo) y rodillas.
  - 2 en muñecas, tobillos y cuello; 3 a lo largo del hocico y un anillo en la base de la nariz.
- Ojos: mallas aparte en una cuenca, con párpado de pelaje que cierra al rotar `lid.L/R`.
- Arnés de cuero (con tubo de lata y etiqueta), carcaj, banderitas y vara: piezas rígidas, cada una al 100 % a su hueso.
- Escala real (1,40 m), T-pose, mirando a −Y, origen entre los pies, transformaciones aplicadas.
- Materiales con el nombre exacto del token (§7.3 de la guía); colores planos, `Roughness` 0,75.

## 3. Rig (lo hace el artista-3d, por script)

Esqueleto humanoide simple, compatible con `SkeletonProfileHumanoid` de Godot (T-019, paso 2):

`root, hips, spine, chest, neck, head, snout, lid.L/R, shoulder/upper_arm/forearm/hand .L/.R,
thigh/shin/foot/toe .L/.R` (deforman, ≤ 30) + `stick` (hijo de `hand.R`), `quiver`, `flag_1..3`
(rígidos, no deforman).

- Roll coherente (+Y del padre al hijo). Como mucho 4 influencias por vértice, normalizadas.
- Controles IK solo en Blender; se exporta FK horneado.
- **Validación con 6 poses extremas** a cámara de juego y de cerca: brazo arriba, brazo adelante,
  balanceo de `run` (±40°), flexión profunda de rodillas (muslo 60°; cubre el derrumbe de `defeat`), zancada máxima
  de `run` y giro de torso ±25°.

## 4. Animaciones

Todo a **30 fps**. Una marca de juego cae en el frame `round(segundos × 30)` y la animación coincide con
el valor de `board.json` con **±1 frame**. El juego no espera a la animación: dispara con `board.json`.
Las marcas (`footstep`, `impact`, `plant`) las pone ingeniería en Godot (script de post-importación);
el artista-3d las anota en la tira de frames y, si quiere, como marcadores de Blender, pero no cuenta
con que lleguen por glTF. `impact` y `plant` son solo referencia para el artista-3d y QA.

| Clip | Origen | Duración | Bucle | Marcas (frame) | Contenido |
|---|---|---|---|---|---|
| `idle` | UAL idle + capa de estilo (o propio) | 90 f (3,0 s) | Sí | — | Vara de pie en la mano derecha, peso en una pierna, respiración en la barriga. El **olfateo** (hocico arriba, dos sacudidas, bigotes) es un aditivo aparte que lanza el juego cada 4–8 s solo en `idle`: si se hace en Blender, acción `idle_sniff_add` |
| `walk` | Propio pose a pose (prueba de andar); UAL + capa solo si sale mejor | 20 f (0,667 s) | Sí | `footstep` f0 y f10 | 1,2 m/s, paso 0,40 m, 3 pasos/s. contact f0, down f2–3, passing f5, up f7–8, contact f10. La vara al hombro o colgando a un lado: **no barre el suelo** (guía §7.6) |
| `run` | Igual que `walk` | 10 f (0,333 s) | Sí | `footstep` f0 y f5 | 3,0 m/s, paso 0,50 m, 6 pasos/s. contact f0, down f1, passing f2, vuelo f3–4, contact f5. Rebote de cadera 0,03–0,05 m, hombros a la contra 8–12°, carcaj y banderitas con 2–3 f de retraso |
| `probe` | Propio pose a pose | **12 f (0,40 s)** | No | `impact` **f3** (0,10 s = `probe_impact_delay_s`) | Ver «Gestos». Interrumpible desde 0,15 s (f4–5): la escucha tiene que poder cortarse sin pose rota |
| `flag` | Propio pose a pose | 12 f (0,40 s) | No | `plant` **f4** (0,133 s ≈ 0,12 s = `flag_impact_delay_s`, dentro de ±1 f) | Ver «Gestos». Interrumpible desde 0,20 s (f6). Mismo clip para poner y quitar |
| `victory` | UAL cheer + capa (o propio) | 36 f (1,2 s) | No → `victory_loop` | — | Ver «Gestos». Último frame = primero de `victory_loop` |
| `victory_loop` | Propio o UAL + capa | 60 f (2,0 s) | Sí | — | Pecho fuera, vara de pie, meneo de hocico suave, balanceo de satisfecho |
| `defeat` | UAL caída + capa | 15 f, f0–f14 (0,5 s) (T-573, spec T.4.1 v2.13) | No → `defeat_loop` | — | Ver «Gestos». Contacto pecho-suelo f10, *squash* f11; fogonazo en t=0,35 s (entre f10 y f11), corte a negro en t=0,45 s (f13,5). Último frame (f14) = f0 de `defeat_loop` (±1°, ±5 mm por hueso); `defeat` termina dentro del negro (t=0,5 s) y entra `defeat_loop` sin mezcla |
| `defeat_loop` | Propio | 60 f, f0–f59 (2,0 s) | Sí | — | Tumbado boca abajo, tiznado e inmóvil (spec T.4.1 v2.13): arnés torcido sobre la espalda, bigotes caídos, como mucho respiración del torso ≤ 5 mm (sin gesto, sin tos); banderitas quietas donde cayeron (o en el carcaj, mínimo aceptado de T.4.1 b), sin moverse en los 60 f; vara floja en el suelo a un palmo de la mano (enmienda A13r3: no sale volando ni desaparece, por el reinicio instantáneo con R) |
| `blink` | Propio | 5 f (0,167 s) | No (aditivo) | — | `lid.L/R` cierra en 2 f y abre en 3 f. Nunca durante `probe` (la escucha va con ojos abiertos) |

**No hay `turn_in_place`** (ni `victory_cheer` ni `defeat_fall`: nombres de la 1.2 eliminados). El cuerpo
gira por código y la cabeza adelanta el giro con look-at. No se anima ningún giro en el sitio.

**Gestos de la dirección A** (spec §14, detalle vinculante):

- **`probe`: toc y después «escucha».** f0–2: anticipación mínima (pies ya plantados, el cuerpo baja
  2–3 cm, la vara sube un poco con la derecha en la empuñadura; la pala izquierda se abre adelantada
  como contrapeso, ≥ 0,30 m por delante del hombro y con la palma hacia la vara, sin agarrarla).
  *Enmienda A11r: la versión anterior pedía «a dos manos, pala izquierda 0,45 m más adelante», que es
  imposible con hombros a ±0,255 m y brazos de ~0,26–0,30 m. Spec §14 ya alineada (C5).* **f3: toc seco** al frente y abajo, remate `BACK`, punta a ~1,4 m del centro del topo.
  **f4–9: escucha:** cabeza y `snout` 15–20° hacia la vara, bigotes que vibran. f9–12: vuelta a la pose
  de locomoción. **Nada antes del toc**: ni olfateo ni pausa (GDD §10, pilares 2 y 4; L-009).
- **`flag`: clavar o arrancar con la vara.** La losa está a 1–4 m, fuera del alcance de la mano: la
  bandera **no se saca del carcaj**, se clava con la vara. f0–3: giro corto de muñecas, la vara gira y
  baja de punta. **f4: `plant`**, golpe vertical corto, más bajo y más rápido que el de `probe` y con
  otra silueta: vara empinada, **40–50° de la vertical y ≥ 15° más que en `probe`**, con la mano derecha
  por encima del hombro y golpe de arriba abajo. La punta cae dentro de la losa de delante. *Enmienda
  A11r: «casi vertical» es incompatible con clavar en una losa a ≥ 1 m con estos brazos. Spec §14 ya
  alineada (C5).* f5–12: la pala izquierda da una **palmadita
  al carcaj** y vuelve. El carcaj no se vacía: `flag_1..3` no se mueven de él en este clip.
- **`victory`: dos golpes de vara.** f0–6 sube la vara; golpes al suelo en **f9 y f18** (el segundo más
  fuerte, con rebote de cuerpo); f18–30 saca pecho; f24–36 meneo de hocico.
- **`defeat`: se derrumba hacia delante y queda tumbado boca abajo.** 15 f, f0–f14 a 30 fps (T-573, spec
  T.4.1 v2.13). f0 el cuerpo se desploma hacia delante, sin sobresalto previo; f2–f9 caída. **f10: el
  pecho toca el suelo** (el impacto es ese contacto; tolerancia f9–f11). **f11: *squash* máximo del
  torso.** El fogonazo (t=0,35 s) cae entre f10 y f11 y pilla el golpe. f12–f13 rebote corto (cadera
  ≤ 3 cm); corte a negro en t=0,45 s (f13,5); f14 asentado, pose idéntica a f0 de `defeat_loop`.
  La vara se suelta en f2–f9 y queda floja en el suelo a 0,15–0,25 m de la mano, sin salir volando
  (enmienda A13r3: no desaparece, por el reinicio instantáneo con R); el arnés se tuerce sobre la
  espalda en f2–f10 y los bigotes caen en f10–f14 (T-562). Sin daño visible.
  **Banderitas (spec T.4.1 punto b, obligatorio, no deseable):** `flag_1..3` salen del carcaj en f2–f9
  en tres arcos distintos, tocan el suelo antes de f13 y en f14 quedan quietas a 0,2–0,6 m del cuerpo,
  separadas ≥ 0,15 m, sin tapar cabeza ni hocico desde la cámara de derrota. **Mínimo aceptado:** las
  tres se quedan en el carcaj en `defeat` y `defeat_loop`. Nunca un estado intermedio (unas fuera y
  otras flotando). `flag_4` oculta en los dos clips.
  **Mínimo obligatorio del cuerpo:** cae hacia delante y se queda tumbado boca abajo, arnés torcido,
  bigotes caídos, vara floja. Nada de esto puede retrasar el reinicio con R.

**Transiciones** (las hace ingeniería; el artista-3d deja las poses de entrada y salida limpias): dentro
de la locomoción por mezcla de velocidad (≤ 0,15 s); a `probe`/`flag` entra en 0,05 s y sale en 0,10 s;
a `victory`/`defeat` 0,15 s; reinicio a `idle` **instantáneo**, con banderitas de vuelta al carcaj y vara
en la mano en el mismo frame (por eso `flag_1..3` y `stick` deben tener en `idle` su pose de reposo
exacta).

Reglas de animación: Bezier con easing (nunca `LINEAR` en el cuerpo), `BACK` en impactos, overlap de
1–2 frames en cabeza, hocico, brazo libre y carcaj. Se trabaja sobre datos de pose y se revisa con
tira de frames desde la cámara de juego y de perfil, **con el número de frame en cada viñeta y las
marcas señaladas**. La regla de anchura de la guía §7.2 se cumple en `idle`, `walk`, `run` y `blink`;
quedan exentos `probe`, `flag`, `victory`, `victory_loop`, `defeat` y `defeat_loop`.

## 5. Exportación y rutas

| Qué | Ruta |
|---|---|
| Malla en bloque + rig + andar de prueba | `art/source/3d/characters/mole_v2_block.blend` → `game/assets/models/characters/mole_v2_block.glb` |
| Modelo de detalle | `art/source/3d/characters/mole_v2.blend` |
| Animación final | `art/source/3d/characters/mole_v2_anim.blend` → `game/assets/models/characters/mole_v2.glb` |
| Capturas de revisión | `art/source/3d/_previews/tento_v2/` (`<subtarea>_<vista>.png`) |

glTF: +Y arriba, solo huesos de deformación y rígidos, acciones separadas con el nombre del clip,
sin root motion (se anima en el sitio). `mole.glb` v1 no se toca hasta que ingeniería cambie la
referencia. **Pendiente de cerrar con diseño/ingeniería:** la spec §14 nombra el modelo final
`mole.glb` / `mole.blend`; arte mantiene `mole_v2*` mientras conviven v1 y v2, y el renombrado final lo
decide ingeniería al retirar v1.

**Capturas que acompañan cada entrega de modelado:** turnaround en color (frente, perfil, espalda,
3/4), lo mismo en matcap, y dos capturas en color **a cámara de juego** (45°, 10 m) sobre losas
tapada y destapada, de espaldas y en 3/4.

## 6. Criterios de aceptación (revisión en dos partes, R4)

**Parte 1 — Atractivo (si falla, se rechaza sin medir).** Se contesta con capturas:
1. ¿Se le ve la cara (ojos y hocico) desde la cámara de juego?
2. ¿Se sabe hacia dónde mira?
3. ¿Se mueve con peso? (solo cuando ya hay animación)
4. ¿Apetece jugar con él? ¿Parece del mismo diorama que el tablero?

Si falla la silueta o la lectura de rasgos, **se vuelve a concepto; no se parchea la malla** (L-001).

**Parte 2 — Números.**
- Contraste medido con cuentagotas en la captura de Godot: ojos y punta del hocico ≥ 3:1 contra sus
  vecinos (guía §7.4).
- Medidas de §7.2 dentro de ±5 %; banderitas ≥ 0,15 m sobre el hombro; ojos y hocico despejados (sin casco ni gafas).
- ≤ 4.500 triángulos, ≤ 10 materiales por objeto, 0 n-gons, matcap limpio, UVs sin solapes.
- Deformación (prueba de andar y poses extremas): sin brazo ni palas atravesando torso o arnés en
  `idle`, `walk` o `run`; deltoides y cadera sin colapsar (sección ≥ 70 % de la de reposo); sin
  efecto «envoltorio de caramelo» en el giro de torso.
- Locomoción: el pie de apoyo desliza ≤ 0,03 m por paso a la velocidad de autor (lo mide ingeniería
  con script); pasos/s ≤ 6.
- Tiempos (spec §14): duración de cada clip exacta en frames; `impact` de `probe` en f3, `plant` de
  `flag` en f4 y golpes de `victory` en f9 y f18, con ±1 f como máximo; `victory`/`defeat` empalman sin
  salto con su bucle (último frame = primero del bucle).

**Hito obligatorio (L-002, R6):** nadie modela el detalle hasta que la **malla en bloque anda en
Godot** y el director de arte, y después el CEO, lo aprueban con una secuencia de capturas a cámara de
juego. **Si en esa prueba los hombros o la cadera no deforman bien, se pasa a la dirección C «De
cuerda» (piezas rígidas) sin discutirlo.**
