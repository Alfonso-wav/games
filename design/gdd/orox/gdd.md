# GDD paraguas — Orox (título del juego por decidir; proyecto interno: orox)

> **[T-365, orden del CEO 2026-12-17] OROX APARCADO. El protagonista vuelve a ser Tento, el topo.** Donde este documento diga «Orox» como protagonista, léase aparcado/histórico; donde diga «Tento queda reservado», léase vigente. El chipeo y el resto del bucle quedan pendientes de decidir con Tento. Cambios mínimos: el resto del texto se conserva como historial.

Versión 0.2 (T-145.6; antes 0.1 esqueleto, T-145.2) · Director creativo (Johannes) · Estudio DarkYneo · 2026-12-15

**Fuente que manda:** `studio/IDENTIDAD.md`. **Orden de origen:** CEO, 2026-12-15 (backlog T-145).
**Relación con otros GDD:** este documento define el juego completo. Cada puzzle tiene su propio GDD; el primero es `design/gdd/minesweeper3d/gdd.md` (v3). Si un GDD de puzzle choca con este en protagonista, progresión, mundo o título, manda este.

**Regla de este esqueleto:** solo se escribe lo que el CEO ha decidido. Lo demás va como **[abierto]** y aparece en §9 como pregunta. Nada se rellena con suposiciones.

## 1. Concepto

**[Provisional]** Orox, un pequeñajo vestido de negro, supera puzzles en lugares cerrados y oscuros, y con cada puzzle superado gana un chip que se monta en su cuerpo y lo cambia.

## 2. Lo decidido por el CEO (2026-12-15)

- **Protagonista: Orox.** Pequeñajo de proporciones chibi, vestido entero de negro, cabeza cubierta como un ninja. Solo se le ven los **ojos azules, enteros (sin blanco) y brillantes**.
- **Progresión por chipeo.** Orox se va «chipeando» conforme avanza: cada puzzle superado le da un chip. Los chips son **módulos 3D que se añaden al personaje**. Se modelarán más adelante.
- **El buscaminas es uno de los puzzles** (el primero que existe).
- **Tento** (el topo) queda **reservado** para más adelante.
- **Look:** más mate y con más contraste entre oscuro y claro (lo concreta la guía de estilo, T-145.1).
- «Vamos a ir definiendo el juego»: este GDD crece por decisiones del CEO.

## 3. Pilares (propuesta de dirección creativa; los confirma el CEO al definir el juego)

1. **Se lee en la oscuridad.** Lo que el jugador necesita para resolver un puzzle emite luz o la recibe a propósito. Hereda el pilar 1 del buscaminas.
2. **El cuerpo cuenta el progreso.** Cada chip se ve en Orox. Mirando al personaje se sabe cuánto ha avanzado el jugador, sin menús ni barras.
3. **Lógica justa.** Cada puzzle se resuelve pensando, sin azar escondido ni trampas. Perder siempre se puede entender.
4. **Cada puzzle es un plató.** Una sala cerrada, una luz con intención, un problema. Pequeño y redondo antes que grande y a medias.
5. **Cada plano aguanta una captura.** Pilar de la identidad.

## 4. Bucle

**Bucle del juego (decidido):**
```
puzzle → superado → chip nuevo → se monta en Orox → Orox mejorado → siguiente puzzle
```
- **[abierto]** Qué pasa al fallar un puzzle (¿se repite sin coste, como en el buscaminas?).
- **[abierto]** Si los puzzles van en orden fijo o el jugador elige.
- **[abierto]** Si un chip cambia cómo se juega (una capacidad nueva) o solo cómo se ve Orox.

**Bucle de cada puzzle:** lo define el GDD de cada puzzle. Buscaminas: `design/gdd/minesweeper3d/gdd.md` §5.

## 5. Orox

- Lo fijado: ver §2.
- Criterio de dirección: **chibi es la proporción, no el acabado.** Materiales de primer plano (tela negra mate, costuras, desgaste, polvo), luz de cine, nunca aspecto de juguete ni de mascota. Un personaje pequeño y estilizado en un mundo realista y hecho para alguien más grande.
- Los ojos emiten luz propia pero no iluminan el decorado (regla de la capa «eyes», GDD del buscaminas, D1).
- **Anclajes para chips** en el modelo desde el primer día (T-145.4), aunque los chips lleguen después.
- **[abierto]** Quién es, qué quiere, por qué resuelve puzzles. Propuesta abierta de narrativa: T-145.3 (Julia).
- **[abierto]** Su defecto físico o tic (la identidad pide uno, regla 3).
- **[abierto]** Cómo interactúa con los puzzles (en el buscaminas: cómo sondea una losa).
- Brief visual: T-145.1 (Carla). Modelo: T-145.4 (Bruno).

## 6. Chips (sistema de chipeo)

- Lo fijado: módulos 3D, se suman al cuerpo de Orox, se ganan superando puzzles.
- **[abierto]** Cuántos hay y en qué parte del cuerpo va cada uno.
- **[abierto]** Si dan capacidades de juego, si son solo estéticos, o una mezcla.
- **[abierto]** Si se pueden quitar o cambiar, o son para siempre.
- Spec del sistema: game-designer (Kenji), cuando el CEO concrete lo anterior.

## 7. Puzzles

| # | Puzzle | Estado | GDD | Chip que da |
|---|---|---|---|---|
| 1 | Buscaminas en 3D en un sótano de apuestas | En producción | `design/gdd/minesweeper3d/gdd.md` | [abierto] |
| 2… | [abierto] | — | — | — |

## 8. Mundo y estructura

- **[abierto]** Si los puzzles son salas de un mismo lugar (un edificio, una ciudad) o lugares sueltos.
- **[abierto]** Cómo se pasa de un puzzle al siguiente (pasillo jugable, corte de montaje, mapa).
- Lo que ya vale para cualquier lugar: la identidad (escenarios cerrados, pocas luces motivadas, cyberpunk de tecnología vieja). La sala del buscaminas sirve como primer lugar.

## 9. Preguntas abiertas para el CEO

1. **Título del juego.** ¿«El Cuarto de Abajo» pasa a ser solo el nombre del primer puzzle, o el juego se sigue llamando así?
2. **Otros puzzles.** ¿Qué otros puzzles quieres, aunque sea por género (lógica, ritmo, sigilo, mecanismos…)? ¿Cuántos imaginas?
3. **Qué da un chip.** ¿Cada chip le da a Orox algo que se usa al jugar, o es solo un cambio de aspecto?
4. **Mundo.** ¿Los puzzles están dentro de un mismo lugar que se recorre, o son salas sueltas que se encadenan?
5. **[Respondida, D-016 A: El lote]** **Quién es Orox.** Es el lote 0417 de *Empeños El Regreso* y paga su deuda resolviendo puzzles; cada puzzle le da un chip. Ficha: `design/narrative/minesweeper3d/characters/orox.md`.
6. **[Respondida, D-018 A]** **Cómo toca Orox el buscaminas.** Apoya la palma plana en la losa y siente la cifra. La vara queda para Tento (reservado, fuera del prototipo).

## 10. Fuera de alcance (por ahora)

- Modelos de los chips (llegarán más adelante, orden del CEO).
- Puzzles distintos del buscaminas hasta que el CEO los defina.
- Tento como personaje jugable o de historia.
- Menús, guardado entre puzzles y selección de puzzles.

## 11. Historial

- 0.1 (2026-12-15, T-145.2): esqueleto con lo decidido por el CEO y las preguntas abiertas.
- 0.2 (2026-12-15, T-145.6): preguntas 5 y 6 respondidas por D-016 (A. El lote) y D-018 (A. Palma plana).
