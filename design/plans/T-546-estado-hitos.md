# T-546 — Estado real de los hitos (Minesweeper 3D)

Autor: Johannes (director creativo). Fecha: 2026-12-18. Modo desarrollo.
Fuentes:
- `production/milestones.md`
- `production/backlog.md` (filas leídas con grep)
- `design/gdd/minesweeper3d/gdd.md` (v3.3, con el aviso T-365)
- `design/specs/minesweeper3d/T-003-core.md` (v2.11)
- `T-401-revision-lanzamiento.md`
- `production/bugs/`

Identidad: `studio/IDENTIDAD.md`.

**Diagnóstico en una línea:** la tabla de hitos se quedó congelada en el día 1. El trabajo avanzó, pero ningún hito tenía una tarea de cierre viva. M2 se quedó sin ella cuando T-015 (QA contra el checklist del MVP) se marcó «Obsoleta» y nadie la rehízo.

---

## 1. Hito a hito

### M0 — Estudio operativo

**Criterio:** los 4 MCP responden y la oficina muestra la actividad.

**Cumplido:**
- **Godot (godot-ai):** se usa a diario, por ejemplo en T-473 (411 tests, 300 frames sin errores).
- **Blender:** modelo de Tento v31 y sus clips (T-376, T-392.3).
- **GIMP:** UI, fuentes y gobo (T-049e, T-079k).
- **audio-studio:** SFX (T-010, T-373, T-385, T-392.2, T-409).
- **Oficina:** funciona con decisiones, hilo y cascada (T-030, T-048).

**Falta:** nada. Solo marcarlo como hecho.

### M1 — Concepto

**Criterio:** GDD con pilares y alcance de la vertical slice, aprobado por el CEO.

**Cumplido:**
- **GDD:** T-001 y T-001b; v2 en T-037.1 y T-037.8; v3 en T-145.2. Tiene 5 pilares, bucle, reglas, cámara, controles, alcance y fuera de alcance.
- **Protagonista:** el cambio a Tento está registrado en T-365 y T-381.
- **Guía de estilo:** T-005 y T-037.2.
- **Narrativa:** T-004, T-037.6 y T-049.
- **Título:** lo eligió el CEO (D-003).

**Falta:**
- El cuerpo del GDD todavía describe a **Orox**. A Tento solo lo nombra el aviso de cabecera (T-365), y su parte real vive en la spec (Parte T).
- El §9 (checklist del MVP) tiene todas las casillas sin marcar, aunque casi todas están hechas.
- No hay una aprobación formal del CEO sobre un GDD que diga lo que el juego es hoy.

**Lectura:** M1 está cumplido en sustancia. Para cerrarlo formalmente hace falta el GDD v4 (T-546.2).

### M2 — Prototipo (bucle jugable)

**Criterio:** QA verifica el bucle principal.

**Cumplido:**
- **Bucle jugable:** con placeholders desde T-013 (39/39 tests) y con el prototipo v2 de T-037.4.
- **Revisiones de código:** T-014, T-037.12, T-078 y T-081b.
- **QA funcional parcial:** T-014c, T-080 (175/175), T-080b, T-101 (221/221), T-155d, T-194 y T-473 (411 tests, 0 fallos, 300 frames sin errores).
- **Derrota y victoria de Tento:** con reentrada ganar–R–perder–R–ganar (T-383, D-058 a).
- **Lanzamiento de bandera:** T-392, T-413 y T-415 (D-060 a), con su hoja de revisión T-401.
- **Capa de presentación:** CRT (T-037.13), gobo y selector (T-079k, T-079t) y cinemáticas (T-049i).

**Falta:**
1. **La verificación de QA del bucle principal como tal**, que es el criterio de salida. T-015 está «Obsoleta» y ninguna tarea la sustituyó. Todas las QA posteriores son de salud (tests y log) o de una pieza suelta, no del bucle de punta a punta.
2. **Un checklist vigente.** Los criterios están repartidos en tres sitios:
   - spec §20;
   - V.11;
   - Parte T (T-1 a T-6) y T.8.

   Parte de ellos sigue hablando de Orox (aparcado, `use_orox = false`).
3. **Riesgos que pueden bloquear la verificación:**
   - T-549: Tento aparece pegado a una pared.
   - BUG-T541 (T-548/T-541): los autoloads dan falsos rojos en `test_run` del editor. Es un fallo de la herramienta, no del juego, pero ensucia el veredicto.
   - BUG-003: un test rojo a propósito, pendiente de T-184.
   - El mando y el interruptor de sacudida de cámara no se han verificado.

### M3 — Vertical slice

**Criterio:** un nivel con arte, audio y UI finales, y QA sin bugs bloqueantes.

**Cumplido (parcial):**
- **Arte:**
  - Tento v31 con sus clips (T-376, T-392.3).
  - Look-dev de la sala (T-037.11).
  - Lata v2 (T-509, D-071 A).
- **UI:** fuentes y temas (T-049e, T-049b) y textos `ui_text` v2.7.
- **Audio:** SFX en T-010, T-373, T-385, T-392.2 y T-409.

**Falta:**
- **Revisión del CEO:**
  - Escucha del audio (T-049y-e).
  - Revisión in-game del conjunto.
- **Assets en curso o pendientes:**
  - SFX de frenada (T-530).
  - Bigotes (T-540).
  - Hoja de balanceo de cabeza (T-542).
- **Legibilidad:**
  - La sala es demasiado oscura: L* ≈ 1 en zonas jugables (T-388). Choca con el pilar «Se lee en la oscuridad». Oscuro sí, ilegible no.
  - La férula está reservada en diseño y no tiene modelo.
- **Bugs menores abiertos:** BUG-001, BUG-002, BUG-003 y BUG-004 (menores o cosméticos). Hay que confirmar que ninguno es bloqueante.
- **QA de hito sin bugs bloqueantes:** depende de que se cierre M2.

---

## 2. Qué falta para cerrar M2: subtareas

Orden de la cadena: T-546.1 → T-546.2 (en paralelo) → T-546.3 → T-546.4 → T-546.5.

| ID | Puesto | Qué | Criterio de aceptación |
|---|---|---|---|
| T-546.1 | `game-designer` (sonnet) | Unificar el checklist de salida de M2 en `design/specs/minesweeper3d/T-546-checklist-m2.md`. Fuentes: spec §20, V.11, Parte T (T-1 a T-6) y T.8. Marcar como «Obsoleto (Orox)» lo que ya no aplica. | Una lista numerada en la que cada criterio se puede comprobar a mano en menos de 1 min. Cubre como mínimo los 12 puntos del bucle de T-546.3. Cero criterios de Orox activos. |
| T-546.2 | `director-creativo` | GDD v4 con Tento: la Parte T pasa al cuerpo, Orox va a un anexo «aparcado» y el §9 se marca con los IDs que lo demuestran. | El GDD no nombra a Orox fuera del anexo y cada casilla marcada del §9 cita al menos un T-NNN. Cierra M1 cuando el CEO lo aprueba. |
| T-546.3 | `qa` (sonnet) | Verificar el bucle principal de punta a punta contra el checklist de T-546.1 (12 puntos, abajo). Informe en `production/bugs/T-546-m2.md`. | Cada criterio queda en «pasa / falla / no verificable» con su evidencia. Una sola hoja de contacto. Los bloqueantes se abren como BUG-NNN. |
| T-546.4 | `gameplay-programmer` (sonnet) | Arreglar los bloqueantes que salgan de T-546.3. Incluye T-549 (aparecer contra una pared) y, si ensucia el veredicto, BUG-T541. | Las regresiones de T-546.3 pasan y el log queda con 0 errores. |
| T-546.5 | Productor y CEO | Revisión in-game del bucle completo, en una sola partida. Después cerrar M2 y actualizar `milestones.md` (texto en la §3). | Decisión D-NNN registrada en `production/decisiones.json` y M2 marcado «Hecho». |

**Los 12 puntos del bucle para T-546.3:**
1. Arranque.
2. Mover a Tento (1,25 m/s).
3. Sondear con la vara.
4. Cascada de casillas vacías.
5. Lanzar y quitar bandera (las 6 pruebas B de T-401).
6. Mirar.
7. Victoria con la lata.
8. Derrota con caída.
9. R para reiniciar en menos de 1 s, 10 veces seguidas, incluida la reentrada ganar–R–perder–R–ganar.
10. Pausa.
11. HUD (contador de 15 minas y tiempo).
12. Mando, si está en el alcance del GDD; si no, se marca «fuera de alcance».

Lo que **no** entra en M2: arte final, luz, audio final y la férula. Todo eso es de M3.

---

## 3. Propuesta de texto para `production/milestones.md`

El Productor la aplica. Yo no escribo en `production/`.

```
# Hitos

| Hito | Objetivo | Criterio de salida | Estado |
|---|---|---|---|
| M0 — Estudio operativo | Herramientas conectadas y oficina en marcha | Los 4 MCP responden y la oficina muestra la actividad | Hecho (2026-12-18, T-546: godot-ai, blender, gimp y audio-studio en uso; oficina con decisiones y cascada) |
| M1 — Concepto | GDD aprobado por el CEO | GDD con pilares y alcance de la vertical slice | Hecho en sustancia (T-001, T-037.1, T-145.2, T-365; estilo T-005; narrativa T-004). Cierre formal: GDD v4 con Tento (T-546.2) y aprobación del CEO |
| M2 — Prototipo | Bucle principal jugable con placeholders | QA verifica el bucle principal contra el checklist T-546.1 | En curso: jugable desde T-013, QA de salud T-473 (411 tests, 0 fallos). Falta la verificación del bucle (T-546.3) y la revisión del CEO (T-546.5) |
| M3 — Vertical slice | Un nivel con arte, audio y UI finales | QA sin bugs bloqueantes y revisión in-game del CEO | En curso: Tento v31, sala, lata v2, UI y SFX hechos. Falta: escucha del CEO (T-049y-e), legibilidad de la sala (T-388), T-530, T-540, T-542 y QA de hito tras M2 |
```

Regla que propongo añadir debajo de la tabla:

> Cada hito «En curso» tiene una tarea de cierre viva (QA o aprobación del CEO) citada en su fila. Si esa tarea se marca «Obsoleta», el Productor la sustituye en el mismo turno.
