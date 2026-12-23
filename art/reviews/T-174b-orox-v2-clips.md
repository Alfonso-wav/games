# T-174b — Revisión clips walk/run Orox v2 (Carla, directora de arte)

Modo desarrollo, una ronda. Hoja: `art/source/3d/_previews/T-174a_orox_v2_clips.png` (gris, solo lateral; luz y material no se juzgan).

**Veredicto: APROBADO** (pasa a T-174). Dos notas no bloqueantes.

## Cola de la capucha (tail_L/R_1..3)
- Cuelga pegada a la espalda en los 8 frames, sin cruzar el torso ni la pierna, sin latigazo. El anclaje más bajo (y 0,08) no se nota como error; se lee como capa pesada. Aceptable.
- En run_03 y run_06 se separa del cuerpo y vuelve en run_09: lectura correcta de inercia.

## Contactos y peso
- walk_00 (L) y walk_08 (R): pie plantado en el suelo, talón primero, círculo sobre la línea. walk_04 y walk_12: cruce con pies juntos, sin deslizamiento visible.
- run_00 (L) y run_06 (R): contacto limpio sobre la línea de suelo.
- Peso: torso inclinado en run, brazos opuestos a piernas, sin flotar. Bien.

## Notas no bloqueantes (para la animadora, si hay tiempo; no frenan T-174)
1. Vuelo del run flojo: en run_03 y run_09 el pie libre queda ~12 px (~3 cm) sobre el suelo, casi sin fase aérea. Si se retoca: subir 2–3 cm la elevación de root en run frames 3 y 9 y levantar el pie libre otros 2 cm. Con luz de cine y cámara de juego apenas se notará.
2. Rebote vertical del walk casi plano (L* p10 estable entre frames; torso a la misma altura). Opcional: root Z -1 cm en contactos (walk 0, 8), +1 cm en pasos (walk 4, 12).

Limitación: solo vista lateral; no he podido comprobar la cola en vista frontal. Si en juego se ve atravesar un hombro, es retoque de tail_L/R_1 ±5° en Z, frames de run 3 y 6.

## T-174e — Segunda lectura del retoque T-174d (Carla, modo desarrollo)

Fuentes: `T-174d_orox_v2_clips.png` y `T-174d_orox_v2_heights.json` (before/after). Gris, solo lateral.

**Veredicto: APROBADO** (T-174 pasa a fase 2). Una nota opcional, no bloqueante.

### Walk
- Root −10 mm en contactos (f0/f8) y +10 mm en pasos (f4/f12): ahora hay rebote de 20 mm pico a pico (346 / 354 mm en la hoja). Es poco, pero suficiente para peso con cámara de juego. En los frames de contacto pie libre a 0 mm, patinaje 0,0 mm, costura del bucle 0,0 mm. Sin cambios que pedir.

### Run
- Pie libre en run_03/run_09: vértice mínimo 106,3 → 126,3 mm (+20, como pedí). Contactos intactos (vértice mínimo 0 mm, slip 0,0 mm, costura 0,0 mm). Paso máximo de pierna 182° → 177°: no empeora.
- Root +25 mm en f3/f9 aplicado, pero en cifras absolutas queda 347 mm, igual que el contacto (348 mm). Lo único que hace es quitar el hundimiento previo (322 mm); el pico real está en f5/f11 (356 mm, solo +8 mm sobre el contacto).

### Discrepancia: mis ~3 cm de T-174b contra los 10,6 cm del animador
Vale la cifra del animador: 106,3 mm es el vértice mínimo del pie libre en run_03 (before). Mi lectura estaba mal, por dos motivos:
1. Medí en píxeles sobre la hoja, y los ~12 px (a ~0,27 px/mm, ~3,7 px/cm) corresponden a la altura de la bola del pie de **apoyo** (45 mm, el punto azul bajo), no a la del pie libre. Lo confirma la hoja: 12 px / 45 mm = 0,27 px/mm.
2. Leí a ojo el pie libre sin fijarme en que su suela está inclinada. El vértice mínimo (punta o talón, según el frame) no es el punto que se ve más bajo en silueta.
Conclusión: el pie libre ya estaba a 10,6 cm; mi nota de «casi sin fase aérea» partía de una medida errónea. Lo que sí se sostiene es que **el vuelo es corto**, y los datos lo muestran: la fase aérea real es f5/f11, con el pie más bajo a solo 11,4 mm (L en f5, R en f11) y el pico de root +8 mm sobre contacto.

Además, mi nota nombraba f3/f9 como frames de vuelo, y no lo son: en f3/f9 el pie de apoyo sigue a 0 mm. Los frames aéreos son f5/f11. Error mío, no del animador.

### Nota opcional (no bloquea)
Si hay hueco: root +15 mm en run f5 y f11 (con IK del pie de apoyo liberándose en f5/f11, para no estirar la pierna), dejando la fase aérea en ~25 mm de luz. Con luz de cine y cámara de juego a escala de personaje de 0,9 m no es necesario. Se aprueba tal como está.
