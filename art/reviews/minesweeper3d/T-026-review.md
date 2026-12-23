# T-026r — Revisión del agarre nuevo de Tento (mano derecha en puño)

**Revisora:** Carla Banks, directora de arte · 2026-12-14
**Material revisado:** `art/source/3d/_previews/tento_v2/T-026_{before,after}_{idle,walk,run}.png`
y `art/source/3d/characters/mole_v2_rig.blend`, abierto en Blender en modo solo lectura (no se ha
guardado nada). Medidas tomadas por script en los clips `idle_grip`, `walk` y `run`.

## Veredicto: **Aprobado con cambios**

El problema del CEO está resuelto. Antes, la vara atravesaba una pala plana y parecía pegada con
cola. Ahora los dedos la rodean y el pulgar cierra por arriba. Los dos cambios de abajo son pulido
sin triángulos nuevos y **no bloquean la exportación**: Miriam puede exportar ya, y se reexporta
cuando Yumiko los cierre.

## Datos medidos

| Dato | idle_grip | walk | run | Criterio |
|---|---|---|---|---|
| Punta de la vara al centro del puño | 0,565 m | 0,565 m | 0,565 m | 0,55 ± 0,02 (A3): **cumple** |
| Inclinación de la vara | 4,6° | 2,5–3,0° | 12,9–13,6° | vertical ±5° en idle: **cumple** |
| Vértices de dedos dentro de la madera (r 0,02) | 0 | 0 | 0 | solo se cruzan caras, en el lado tapado |
| Radio máximo desde `root`, sin banderitas | — | ≤ 0,525 m | 0,565–0,599 m (vara, tapón a 1,66–1,71 m) | 0,55 (+5 % = 0,58) |
| Triángulos | 4.490 en total (cuerpo 2.990, dedos 122) | | | ≤ 4.500: **cumple** |

## Respuestas

### 1. ¿El puño se lee como agarre natural en los 3 clips? **Sí.**
- En `idle`, de frente, de perfil y en 3/4, los cuatro dedos en C rodean la madera y el pulgar
  cierra por arriba. Es una mano que agarra, no una pala atravesada.
- En `walk` y `run` el puño acompaña a la vara en todos los frames, sin huecos ni deslizamientos,
  porque la distancia punta–puño es constante: 0,565 m.
- A cámara de juego (A3cam, de espaldas y desde arriba) se ve un nudo rosa cerrado sobre la vara,
  que es justo lo que tiene que verse a 10 m.
- Un defecto de pulido: de cerca, los cuatro dedos son iguales, están apilados y tienen el mismo
  pico en el nudillo. Se leen un poco como un acordeón y no como una mano (cambio C1).

### 2. Puño en la derecha y pala abierta en la izquierda: **me vale.**
- La guía pide palas enormes, rosas y giradas hacia fuera **en reposo**. La izquierda lo sigue
  haciendo, con sus garras crema, y a cámara de juego es la que asoma por la silueta (C3 de A4).
  El rasgo n.º 4 de §7.4 («palas rosas») sigue en pie.
- La derecha trabaja: una mano que sujeta una herramienta tiene que estar cerrada. La palma y el
  puño mantienen la masa rosa, así que no encoge.
- Esa asimetría cuenta al personaje: un capataz con la herramienta en una mano y la otra libre.
- Lo dejo escrito en la guía §7.2 (fila «Palas»). La pala derecha solo se abre en los clips
  donde suelta la vara, si llega a haber alguno.
- Las garras de la derecha salen por el lado de la palma, así que de frente no se ven. Lo acepto:
  es donde quedan las uñas en un puño de verdad, y la izquierda ya enseña las garras.

### 3. Radio de la vara en `run`, 0,565–0,599 m: **se acepta. No se corrige.**
- Quien se pasa es el **tapón de la vara**, a 1,66–1,71 m de altura, porque en el trote la vara va
  inclinada 13° hacia delante. El cuerpo, los brazos y las palas no se pasan.
- El círculo existe para que nada invada la losa vecina, cuyo borde está a 0,95 m del centro
  (T-007). Con 0,60 m quedan 0,35 m de margen, y además lo que sale está por encima de la cabeza,
  no a ras de suelo.
- Esta inclinación ya estaba antes de T-026 y es la que da sensación de trote. Enderezar la vara
  quitaría lectura para ganar 2 cm que no se ven.
- Lo apunto en la guía como excepción: **en `run`, la vara puede llegar a 0,60 m de radio**.
  `idle` y `walk` siguen con 0,55 m (+5 %).

### 4. Varilla gris junto a la mano izquierda en las previews de `run`: **no es un defecto.**
- Son los **bigotes** (`tento_whiskers`, `pal_mole_fur_light`, 2 por lado). La bola rosa que
  parece una mano es la **nariz**.
- La fila de abajo de las tiras de `walk` y `run` mira al puño desde delante y algo de lado, y el
  hocico queda justo detrás en profundidad. Comprobado en Blender: los bigotes están en
  y ≈ −0,43 m y z ≈ 0,95 m, en la punta del hocico, y la mano izquierda está en x ≈ +0,33 m. No se
  tocan.
- Se lee mal solo por el encuadre. Para las próximas previews, ver C3.

### 5. Intersección de unos 8 mm de los dedos en la madera, tapada: **aceptable.**
- Ningún vértice de los dedos queda dentro del cilindro de la madera (r 0,02 m). Solo se cruzan
  caras, y el cruce queda dentro del puño o tapado por el dedo en las tres vistas y a cámara de juego.
- Un agarre con presión debe hundirse un poco: un hueco de aire entre dedo y vara se lee peor que
  8 mm escondidos.
- El límite queda así: si en algún frame asoma madera **por encima** de un dedo, o un dedo
  **atraviesa** la vara y sale por el otro lado, se rechaza.

## Cambios (Yumiko, en `mole_v2_rig.blend`; ninguno añade triángulos)

1. **C1 · Romper el acordeón de los dedos.** Solo mover vértices:
   - Meñique: escala 0,85 y metido 0,008 m hacia la palma.
   - Anular: escala 0,93.
   - Índice: adelantado 0,005 m sobre la vara.
   - Gira cada dedo 3–5° respecto al de al lado, para que los picos de los nudillos no formen una
     columna recta.

   Criterio: de frente, los cuatro nudillos dibujan un arco y no una línea vertical, con el meñique
   más bajo y más pequeño. El recuento de triángulos sigue en 4.490. No hay vértices dentro de la
   madera ni dentro de `tento_claws.R`. Entrega `T-026_after2_idle.png` con la misma vista que
   `T-026_after_idle.png`.
2. **C2 · Sombreado igual en las dos garras.** `tento_claws.R` tiene las 16 caras planas y
   `tento_claws.L`, las 16 suavizadas. Pon `tento_claws.R` en suave para que coincida con la
   izquierda, que es la que ya estaba aprobada. Criterio: `use_smooth` igual en las 32 caras.
3. **C3 · Previews que se entiendan.** En las tiras de `walk` y `run`, la fila de abajo tiene que
   encuadrar el puño sin el hocico detrás: cámara desde fuera del cuerpo, por el lado derecho
   (−X), o el hocico fuera de cuadro. Así nadie vuelve a confundir la nariz con una mano. Hazlo
   la próxima vez que se generen previews; no hace falta repetir las de T-026.

## Notas para otros puestos

- **Miriam (tech-artist):** puede exportar `mole_v2_rig.glb` ya. Cuando Yumiko cierre C1 y C2,
  hay que reexportar (solo cambian vértices y sombreado: los huesos y los clips no cambian).
- **Riesgo para `probe` y `flag`:** el hueso `stick` se ha desplazado 0,035 m. El deslizamiento
  del agarre de `idle` a la empuñadura (A3, de 0,67 a 0,92 m) hay que medirlo de nuevo cuando se
  animen esos clips. En esos clips el puño agarra la **empuñadura** (`pal_stick_grip`), no la madera.

— Carla Banks, directora de arte
