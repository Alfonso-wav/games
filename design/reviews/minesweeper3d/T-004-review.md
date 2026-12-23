# Review T-004 — Nombre del juego y guía de estilo (minesweeper3d)

Director creativo · 13-12-2026 · Encargo T-001b
Revisado:
- `design/narrative/minesweeper3d/narrative.md` v1.1 (propuestas de nombre y personaje Tento)
- `art/style-guide/minesweeper3d/style-guide.md` v1.0 (lectura rápida contra la visión)

Referencia: `design/gdd/minesweeper3d/gdd.md` v1.1 (pilares: 1 lectura clara, 2 cuerpo en el tablero, 3 lógica justa, 4 partida corta y reintento al instante).

---

## 1. Nombre del juego

**Veredicto: Aprobado con cambios.** Recomiendo «Toca Madera» como título del juego. El título en inglés *Knock on Wood* no se puede dar por bueno todavía. **La decisión final es del CEO.**

### Por qué «Toca Madera» funciona

- **Pilar 2 (cuerpo en el tablero).** «Tocar madera» es justo lo que hace el jugador: golpear con la vara la losa de madera que tiene delante. El título describe un gesto físico y no una abstracción.
- **Tono.** Une las tres piezas de la visión: el tacto del topo, el diorama de madera y el «toc» del sondeo. Tiene humor blanco y suena a juguete.
- **Pilar 3 (lógica justa).** Es el punto delicado. La frase hecha habla de suerte, y el buscaminas ya arrastra la fama de ser «de adivinar». Lo acepto **como ironía**: el título dice «suerte» y el juego demuestra que no hace falta, porque el primer sondeo siempre abre zona y todo lo demás se deduce. La ironía solo funciona si nada en el juego le da la razón al título (ver cambio 2).
- **Pilar 4.** Es corto, se recuerda y se dice en voz alta sin esfuerzo.

### Por qué no las alternativas

- **«Losa a Losa» / *Tile by Tile*.** Es claro y se traduce bien, pero es genérico, no aprovecha al topo y no transmite tono. Es una buena red de seguridad, no un título.
- **«Pies de Plomo».** El chiste depende del topo y se pierde en inglés. Narrativa ya lo deja en tercer lugar, y estoy de acuerdo.

### Cambios que pido

1. **Título en inglés.** He hecho una comprobación rápida (13-12-2026) y en itch.io ya existe un juego para Windows llamado *Knock On Wood*. Esto contradice la comprobación de originalidad de narrativa, que no lo encontró. *Knock on Wood* no puede ser el título en inglés tal cual. Para el MVP no bloquea, porque la localización está fuera de alcance. Antes de publicar en inglés, narrativa debe proponer un título en inglés distinto, o un subtítulo que lo diferencie, y hay que hacer la revisión de marcas. Mientras tanto, `game_title.en` queda como provisional.
2. **La suerte nunca es una mecánica ni una excusa.** Narrativa ya lo recoge en su tono («No culpar al azar»). Lo elevo a condición del nombre: ningún texto, icono ni sonido puede sugerir que se gana por suerte (tréboles, dados de la suerte, «¡qué mala suerte!»). Si la ironía se rompe, el título va contra el pilar 3.
3. **Riesgo de búsqueda en español.** «Toca Madera» es también una cadena de restaurantes en Estados Unidos con su propia web. Es otro sector y no impide usarlo en el MVP, pero hará más difícil que encuentren el juego buscándolo por nombre y hay que incluirlo en la revisión de marcas antes de publicar.

### Opciones para el CEO

| Opción | Qué supone | Mi recomendación |
|---|---|---|
| A | «Toca Madera» como título. El título en inglés queda pendiente de una propuesta nueva antes de publicar. | **Recomendada.** Es la única que cumple el pilar 2 y el tono a la vez. |
| B | «Losa a Losa» / *Tile by Tile* como título en los dos idiomas. | Segura pero plana. Solo si el CEO quiere evitar cualquier riesgo de marca ya. |
| C | Mantener «Sondeo» como nombre de trabajo y decidir el título al cerrar el MVP. | No la recomiendo: el título ya está en `ui_text.json` y retrasar la decisión no aporta nada. |

---

## 2. Guía de estilo (lectura rápida)

**Veredicto: Aprobado con cambios.** La guía respeta la visión y está bien construida en torno al pilar 1: jerarquía de valor explícita, colores reservados para el resaltado, números sin sombreado y con halo, alturas máximas de props, prueba de silueta a 10 m y sol colocado para que las sombras no caigan sobre los números del lado de la cámara. La ficción visual de «tapa pintada / madera desnuda» hace que tapada y abierta se distingan por valor y altura, no solo por color. Eso es exactamente lo que pide el pilar 1. Pido cuatro cambios, y dos de ellos son obligatorios.

### Cambios obligatorios

1. **Quitar la lámpara del casco** (§3.2 `pal_cream`, §7.3 y §7.4).
   La guía pone a Tento un «casco de minero con lámpara frontal» y basa la silueta en «casco con lámpara». Eso va contra la restricción de originalidad del GDD v1.1 §4 y contra el brief de narrativa, que pide expresamente evitar el casco de minero con lámpara porque es el tópico del topo. La silueta queda así: **casco de ala corta, morro largo con nariz redonda y vara**. Si el casco pierde fuerza sin la lámpara, se compensa con volumen o con la forma del ala, nunca con un elemento emisivo ni amarillo (pilar 1, colores reservados).
   El mismo cambio afecta a `art/briefs/minesweeper3d/brief_3d.md` (líneas 127 y 154), que repite la lámpara. Todavía no hay ningún modelo en `art/source/3d/`, así que corregirlo ahora no cuesta nada.
2. **Restos de humo sobre la losa detonada** (§5, «Mina detonada»).
   La guía dice que `fx_smoke_lemon` (`#FFE27A`) nunca aparece en el tablero quieto, pero la mina detonada deja «restos de humo de color» sobre el tablero ya parado. Hay que especificar que esos restos usan solo rosa, menta y lila. Un amarillo limón persistente junto al resaltado `fx_target` (`#FFD23F`) es justo la confusión que el pilar 1 prohíbe.

### Cambios recomendados (no bloquean)

3. **Cabecera y fuentes.** El título de la guía dice «Sondeo» / «Losa a Losa» y cita la narrativa v1.0. Hay que actualizarlo cuando el CEO decida el nombre y citar la narrativa v1.1 y el GDD v1.1.
4. **Chaleco.** Narrativa pedía el chaleco del mismo color que el casco, y la guía lo hace azul (`pal_vest`). **Doy por buena la decisión de arte:** limitar el naranja al casco hace que sea un único punto de color y refuerza la jerarquía de valor. Narrativa debería alinear su brief con esto en su próxima revisión.

### Puntos para la prueba de lectura (los verifica QA o arte, no son cambios)

- **Casco naranja junto al resaltado con bandera.** `pal_helmet` (`#E8772E`) y `fx_target_flag` (`#FF5A3C`) están cerca en matiz. La guía lo justifica por la emisión y la altura, y lo acepto. Aun así, en la prueba de los 8 m del GDD hay que incluir una captura con Tento de pie junto a una losa objetivo con bandera.
- **Número 8.** El 8 gris tiene un contraste de 2,9 : 1 sobre la losa abierta y depende del halo. Se acepta porque el 8 casi no sale con 15 minas, pero tiene que pasar la misma prueba.
- **Mina.** La guía la describe como «mina de broma» redonda, y la ficción ahora la llama petardo de feria. Mantened la silueta de mina: el sabor de feria va en el humo y el sonido (GDD v1.1 §10).

---

## 3. Resumen

| Elemento | Veredicto | Bloquea |
|---|---|---|
| Nombre «Toca Madera» | Aprobado con cambios (falta título en inglés propio y revisión de marcas). Decide el CEO. | No bloquea el MVP |
| Guía de estilo | Aprobado con cambios (quitar la lámpara y quitar el limón de los restos de humo) | Bloquea el modelado de Tento y el VFX de la mina detonada hasta que se corrija |
