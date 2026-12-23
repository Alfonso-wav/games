# Brief de animación — Tento, el topo (minesweeper3d, MVP)

> **T-573: derrota alineada a spec T.4.1 v2.13** (30 fps: `defeat` f0–f14, `defeat_loop` f0–f59; contacto del pecho con el suelo en f10, *squash* en f11; banderitas salen del carcaj en f2–f9, mínimo aceptado: se quedan en el carcaj).
>
> **T-565: tiempos de derrota = spec T.4** (`defeat` 15 f / 0,5 s; ~~impacto f10–f11~~ contacto f10, *squash* f11 (T-573), con el fogonazo en t=0,35 s; corte a negro en t=0,45 s; `defeat_loop` 60 f entra dentro del negro).
>
> **T-564: derrota alineada a spec T.4 v2.12** (tumbado boca abajo, vara floja, arnés torcido sobre la espalda, bigotes caídos).
>
> **T-562: alineado a GDD v4 §4.2** (sin casco, chaleco, gafas ni linterna; arnés torcido, bigotes caídos, vara floja en la derrota).

> **OBSOLETO PARA TENTO (T-021.A0, 13-12-2026).** No usar: clips, tiempos y gestos de este brief
> (v1) están descartados (L-004, L-005). Para animar a Tento v2 mandan
> `art/briefs/minesweeper3d/brief_tento_v2.md` §4 y la spec `design/specs/minesweeper3d/T-003-core.md` §14.

Versión 1.1 · T-005b · Director de arte → **animador**
Cambios en la v1.1: agarre de la vara (guía §7.6), medición de anchura en `idle` (guía §7.2), bigotes
y hocico rosa, y ningún gesto de bastón.
Lee antes: `art/style-guide/minesweeper3d/style-guide.md` (§7, el personaje) y
`art/briefs/minesweeper3d/brief_3d.md` (§G, la malla). Datos de tiempo en
`design/data/minesweeper3d/board.json` (bloque `character`).

**Dependencia:** necesitas la malla aprobada de `art/source/3d/characters/mole.blend` (la entrega el
artista-3d). Mientras tanto puedes preparar el rig sobre un maniquí con las proporciones de la guía.

## 1. Rig

- **Fichero:** el mismo `art/source/3d/characters/mole.blend` (añades el armature y las acciones).
- **Exportado:** `game/assets/models/characters/mole.glb`, con malla, skin, vara y todas las animaciones
  como acciones separadas. +Y arriba, sin cámaras ni luces.
- **Huesos** (nombres exactos, con sufijo `.L` / `.R`): `root` (en el suelo, sin animar en las
  animaciones en el sitio), `hips`, `spine`, `chest`, `neck`, `head`, `snout` (para olisquear),
  `shoulder.L/R`, `upper_arm.L/R`, `forearm.L/R`, `hand.L/R`, un hueso por garra opcional (o uno,
  `fingers.L/R`), `thigh.L/R`, `shin.L/R`, `foot.L/R`, `toe.L/R` y `stick` (hijo de `hand.R`, mueve la
  vara).
- El arnés de cuero se pesa a `spine` y `chest`; la vara, rígida a `stick`. Sin casco en `head`.
- **Presupuesto:** ≤ 30 huesos que deforman. Como mucho 4 influencias por vértice.
- **Controles:** IK en piernas y brazos dentro de Blender si te ayuda, pero lo exportado es FK
  horneado (solo los huesos de deformación + `root` + `stick`).
- **Frente:** el personaje mira a −Y en Blender (+Z en Godot).

## 2. Reglas comunes de las animaciones

- **30 fps.** Las duraciones indicadas son objetivos: ±2 frames.
- **En el sitio:** sin desplazamiento de raíz. El código mueve y gira al personaje.
- **Estilo:** juguete de cuerda con peso. Poses claras y legibles a 10 m, anticipación corta y
  remate con un pequeño rebote. Exageración de dibujo animado sin perder el aire profesional y
  concentrado del personaje. La nariz y el morro expresan: olfatea al concentrarse y se arruga al
  asustarse.
- **Silueta:** cada pose clave debe leerse en negro desde la cámara de juego (45°, 10 m).
- **Bucles:** sin salto entre el primer y el último frame.
- **Marcadores:** pon marcadores de línea de tiempo con estos nombres exactos en los frames indicados
  (el programador los usa o los copia a la spec): `impact`, `plant`, `step_l`, `step_r`.

**Referencias de tono (no de copia):** juguetes de cuerda, animación clásica de stop-motion con
muñecos de madera, la calma de un artificiero de película en pleno trabajo.

## 3. Lista de animaciones

| Acción (nombre exacto) | Duración | Bucle | Descripción y marcadores |
|---|---|---|---|
| `idle` | 2,0 s (60 f) | Sí | Respira con la barriga. La vara está de pie a su derecha, con la punta en el suelo, sujeta con la mano derecha por la **madera** a la altura del pecho (en esta pose la empuñadura queda por encima de la mano, y es correcto). Hacia la mitad, un **olfateo** corto: acerca el hocico a la vara y lo mueve 2–3 veces, con un temblor de bigotes. El peso pasa poco a poco de un pie a otro. **Aquí se mide la anchura** (guía §7.2): cuerpo con brazos ≤ 0,80 m, y todo, vara incluida, dentro de un círculo de radio 0,55 m visto desde arriba. |
| `walk` | 0,4 s (12 f) | Sí | Paso de juguete apresurado y algo bamboleante, pensado para **4 m/s**: dos pasos por ciclo de 0,8 m cada uno. Pies cortos y rápidos, torso que se balancea en Z, la vara oscila con el brazo derecho apuntando hacia delante y abajo **sin tocar el suelo**. **Nunca** barre el suelo de lado a lado por delante (sería el gesto de un bastón, prohibido por el GDD). Mismo círculo de radio 0,55 m que en `idle`. Marcadores `step_l` y `step_r` en el contacto de cada pie (para los sonidos de pasos). El código escala la velocidad de reproducción con la velocidad real. |
| `probe` | 0,30 s (9 f) | No | Sondeo **a dos manos**: la derecha en la empuñadura y la izquierda sobre la madera, unos 0,45 m más adelante. Anticipación breve (la vara se recoge, f0–f2), **golpe al frente** con la punta dentro de la losa objetivo (entre 1,1 y 1,6 m delante del origen; la vara se inclina y el cuerpo acompaña sin dar un paso) y recuperación a la pose de `idle`. **`impact` en el f3 (0,10 s)**, que coincide con `probe_impact_delay_s`. El personaje no se mueve durante 0,15 s (`probe_move_lock_s`): no pongas pasos. |
| `flag` | 0,40 s (12 f) | No | Plantar o quitar bandera (la misma animación sirve para las dos cosas). Se agacha un poco y da un **golpe seco con la mano izquierda** hacia la losa del frente, como clavando algo. No sujeta ninguna bandera: la bandera aparece o desaparece con un «pop» procedural en el marcador. **`plant` en el f6 (0,20 s)**, que coincide con `flag_move_lock_s`. |
| `victory` | 1,2 s (36 f) | No | Celebración corta: levanta la vara con los dos brazos, salta poco (unos 0,25 m) y aterriza con un giro de nariz orgulloso. Termina en una pose estable que enlaza con `victory_loop`. |
| `victory_loop` | 1,0 s (30 f) | Sí | Pose de orgullo sostenida con un pequeño rebote, la vara en alto o al hombro. |
| `defeat` | 0,5 s (15 f, f0–f14, a 30 fps) (T-573, spec T.4.1 v2.13) | No | Se derrumba desde f0 (sin sobresalto previo). Caída en f2–f9: la vara se suelta de la mano y las banderitas `flag_1..3` salen del carcaj (ver abajo). **Impacto = contacto del pecho con el suelo en f10** (tolerancia f9–f11); **squash máximo del torso en f11**; el fogonazo (t=0,35 s) cae entre f10 y f11 y pilla el golpe, no la caída. Rebote corto en f12–f13 (cadera sube ≤ 3 cm), corte a negro en t=0,45 s (f13,5); asentado en f14, pose idéntica a f0 de `defeat_loop`. Acaba tumbado boca abajo, tiznado e inmóvil, con el arnés torcido sobre la espalda y los bigotes caídos (T-562, T-564; sin casco ni gafas). La vara queda floja en el suelo a un palmo (0,15–0,25 m) de la mano (el hueso `stick` la deja en el suelo). **Banderitas (spec T.4.1 punto b, obligatorio):** salen del carcaj en f2–f9 en tres arcos distintos, tocan el suelo antes de f13 y en f14 están quietas a 0,2–0,6 m del cuerpo, separadas ≥ 0,15 m, sin tapar cabeza ni hocico. **Mínimo aceptado:** las tres se quedan en el carcaj en los dos clips; nunca un estado intermedio. `flag_4` oculta. Sin daño visible. |
| `defeat_loop` | 2,0 s (60 f, f0–f59, a 30 fps) | Sí | Tumbado boca abajo e inmóvil (spec T.4.1 v2.13; sustituye al «sentado y aturdido» v1): sin gesto ni tos; como mucho respiración del torso ≤ 5 mm. Banderitas y vara en la misma posición que en f14 de `defeat` durante los 60 f (tolerancia 5 mm, 1°). Entra dentro del negro (`defeat` termina en t=0,5 s) y se ve al volver la imagen (t=0,85 s). Se mantiene hasta que el jugador reinicia (R). |

**Girar en el sitio:** no necesita animación propia. El personaje gira a 1080°/s (`visual_turn_speed_dps`),
así que el código lo hace casi instantáneo. Si en las pruebas queda rígido, se pedirá un `turn` aparte.

## 4. Transiciones (para que el programador las monte)

- `idle` ↔ `walk`: mezcla de 0,1 s.
- `probe` y `flag` se lanzan desde `idle` o `walk` (mezcla de 0,05 s) y vuelven a `idle`.
- `defeat` → `defeat_loop` y `victory` → `victory_loop`: sin mezcla (el último frame de la primera
  coincide con el primero de la segunda).

## 5. Entrega y revisión

- `.blend` con el rig y las acciones, y `mole.glb` exportado. En tu informe, la lista de acciones con
  su número de frames y de marcadores.
- Para la revisión: tira de frames (`look`, modo frames) de cada animación desde la cámara de juego
  y otra de perfil.

## 6. Criterios de aprobación

- Las 8 acciones existen con estos nombres exactos y duraciones dentro de ±2 frames.
- Los marcadores `impact` (probe f3), `plant` (flag f6), `step_l` y `step_r` están en su sitio.
- Sin deslizamiento de pies en `idle`; en `walk` los pies no patinan a 4 m/s.
- La vara nunca atraviesa el cuerpo ni la cabeza; en `probe` la punta llega delante, hacia la losa
  objetivo.
- Las poses clave se leen en silueta a 10 m.
- Tono cómico y blanco en `defeat`: ni daño, ni violencia, ni gesto de dolor exagerado.
- El `.glb` se importa en Godot sin errores de skin y con las 8 animaciones listadas.
