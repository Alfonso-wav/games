# T-347 — Guion de revisión in-game de Orox v3 (para T-209.6)

Kenji, game designer · 2026-12-17 · Estilo: `studio/IDENTIDAD.md` + brief `art/briefs/orox/T-209-orox-v3.md` («B»). Proceso: `studio/PIPELINE.md` § 2a.
**Se lanza cuando T-209.4 (Paco) y T-209.5 (Miriam) estén «Hecho»** y el glb v3 esté en `game/assets/models/characters/orox_block_rig.glb` (hoy no está: T-209.6a deja `eye_mesh` de `mole.tscn` por repuntar a `orox_eye_L`).

## 1. Cómo llegar a ver a Orox
1. Abrir `game/` en Godot y pulsar F5. Escena principal: `res://scenes/main/main.tscn` (carga `dark_room.tscn`). Orox es el `Mole` jugable.
2. **WASD** mueve a Orox; la cámara va al hombro (2,4–4,5 m). Rueda del ratón = zoom (acerca/aleja entre 2,4 y 4,5 m).
3. **Tab** = vista «Mirar» (cambia la luz y el halo; mirar el ojo con y sin ella).
4. **Clic izq. / Espacio** = sondear; **F / clic dcho.** = bandera. Cada gesto cambia el estado del ojo (spec `design/specs/orox_v3_eyes.md` §4).
5. **Esc** pausa (los ojos se congelan). **R** reinicia (snap a `idle`). Quedarse quieto 10 s para ver el idle y el tic del ojo izquierdo.
6. Perder pisando una mina: secuencia de derrota (3 destellos y brasa). Ganar: ojo más abierto.
7. Si hace falta ver el cuerpo entero de cerca: la hoja de contacto del §4 (el juego no acerca la cámara a 0,5 m).

## 2. Qué mirar (9 puntos; entre paréntesis, criterio de B)
1. **Silueta a 3,2 m, 3/4 trasero y perfil:** ni globo ni caja, curvas que cambian (F1–F6, §2.3); 1,40 m, capucha con punta caída (P1, §2.2).
2. **Cráneo bajo la tela:** ceja, pómulo, occipital se leen; sin cara ni máscara ninja (§2.2).
3. **Traje negro, casi sin reflejo:** ningún brillo duro, sin velo gris en el frente (C1–C2, M4–M5, §3.1–3.2).
4. **Textura visible a la cámara de juego:** costuras, pliegues de codo y axila, polvo, remiendo del hombro izquierdo (M6, §3.3). Si no se lee, avisar: es el riesgo de albedo 38 (§3.1).
5. **Ojos como esferas hundidas:** cuenca, párpado de tela, brillo blanco de la córnea (E1–E4, §4.1–4.2).
6. **Neón azul y halo:** anillo azul (no violeta ni blanco), núcleo casi blanco, halo de 4–10 px; sigue brillando a 4,5 m (E5–E7, §4.3).
7. **Contraste ojo/traje en dark_room:** los ojos «contrastan mogollón»; solo el ojo ilumina la cuenca, la sala no cambia (C7, E8, §4.3–4.4).
8. **Idle en movimiento:** respiración lenta del ojo (0,25 Hz), tic solo en el ojo izquierdo, hombro izquierdo bajo, parpadeo si ya está cableado (spec §3–§8; `design/data/orox_eyes.json`). Tras eso, andar y correr sin saltos de pose (R1, §5).
9. **Distinguir el ojo del número 4 (violeta):** ojo y glifo no se confunden (D-031, E8 de la spec §3.5).

## 3. Borrador de decisión (la registra el Productor en `production/decisiones.json`)
- **id:** D-NNN · **tarea:** T-209.6 · **bloquea:** cierre de T-209 y reanudar T-196b y T-207 · **capturas:** `production/capturas/T-209_orox_v3.png`.
- **Título:** Revisión in-game: Orox v3, ¿capucha o sin capucha?
- **Contexto:** Orox v3 ya está en el juego con capucha ceñida que deja leer el cráneo (variante B de D-028). Carlos (T-211) proponía una cabeza sin capucha. Mira el idle, el perfil y el ojo en `dark_room` y decide.
- **Pregunta:** ¿Mantenemos la capucha, o la quitamos?
- **a) Mantener la capucha (recomendada).** Fiel al concepto de T-145 (pequeño, negro, cabeza cubierta, solo se ven los ojos), conserva la punta caída de D-020 y la silueta «Punta». Rig, clips, sockets y `hood_low` quedan intactos. Coste: 0; solo retoques de Paco si el CEO da notas.
- **b) Sin capucha.** Cabeza con gorro o casco técnico que deja el cráneo a la vista. Rompe el concepto de T-145 y la silueta de D-020; hay que rehacer cabeza, pesos de la capucha y shape keys, repetir E1–E8 y rehacer la hoja de forma. Estimado: nueva ronda de Paco y Miriam, y T-196b/T-207 siguen parados. Sigue sin verse ninguna cara.
- Revisión aparte, con opciones `Aprobado` / `Retocar`; las notas van tal cual a Paco (forma, textura) o Miriam (material, ojo).

## 4. Hoja de contacto (herramienta T-163: `tools/lib/pipeline/contact_sheet.py`; ver `tools/lib/INDEX.md`)
Salida `production/capturas/T-209_orox_v3.png` (B §6.2), con mediana, p10 y p90 de L* por panel y núcleo/anillo en los paneles con ojo. Reutiliza el escenario `shots/t209_2_orox_eye.gd` y, para el juego, `shots/t114f_orox_eyes.gd` (vistas `game_cam` y `eyes_2m`).
1. Juego, 3/4 trasero, 3,2 m, `dark_room`.
2. Juego, de frente, 3,2 m (ojos y bloom contra el traje).
3. Retrato C02, 1,1 m, cabeza 3/4.
4. Ojo a 0,5 m, frontal.
5. Perfil contra la losa clara con contraluz.
6. Textura: recorte de espalda y capucha a 1,1 m.
Extras recomendados (si caben): ojo a 4,5 m (E7) y idle valle/pico del halo (dos fotogramas con 2 s de diferencia).
