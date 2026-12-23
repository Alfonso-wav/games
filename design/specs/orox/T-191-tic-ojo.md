# T-191 — Tic del ojo izquierdo de Orox

> Orox aparcado (T-364, CEO 2026-12-17). No se lee con `use_orox = false`.

**Versión 1.1 · 2026-12-16** (v1.0 2026-12-16; v1.1 = T-204, puesta al día tras T-199).
Game designer (Kenji) · Modo desarrollo. Documenta lo ya implementado (T-181, T-174, T-199); no cambia código.
Fuentes: D-019 (CEO: el ojo izquierdo es el defecto de Orox), `studio/IDENTIDAD.md`, T-145.7 §3.
**Valores = código.** Mandan sobre T-145.7, que decía «0,1–0,3 s cada 8–15 s»: queda superado por esta spec.

## 1. Qué es y por qué
De vez en cuando la emisión del ojo izquierdo cae a la mitad y vuelve en 0,35 s. Es un fallo eléctrico en un cuerpo de segunda mano: un contacto que no cierra. Orox no lo nota ni lo arregla. Sin gesto, sin cámara: el jugador lo ve o no. Pilar «el cuerpo cuenta» e identidad (imperfección, tecnología vieja): **nunca** gracioso, **nunca** a cero (el ojo no se apaga, flaquea) y sin patrón (el intervalo aleatorio impide que se lea como animación en bucle).
Sonido: un chasquido eléctrico seco acompaña el tic (§2.6).

## 2. Comportamiento
1. En espera, el ojo queda en `base_energy`. Se sortea una pausa en [`interval_min_s`, `interval_max_s`] (`_next_interval()`).
2. Al agotarse, tic de `duration_s`: pulso `sin²(π·t/duración)` 0→1→0 (`pulse_at()`).
3. Emisión = `lerp(base_energy, base_energy·energy_factor, pulso)` (`energy_for_pulse()`). Con 1,15 y 0,5: baja a 0,575 en el punto medio (t = 0,175 s).
4. Si la malla tiene la blend shape `eye_tic`, recibe el mismo pulso (`_apply()`). Si no existe, solo emisión y sin error.
5. Al terminar se sortea otra pausa. No hay cola ni solape: un tic a la vez.
6. **SFX:** los sonidos `orox_eye_tic_01..03` (T-198) suenan en `trigger()` (tic forzado o por temporizador, en el mismo instante que arranca el pulso). El cableado del audio va en T-202.

## 3. Parámetros (`game/scripts/mole/orox_eye_tic.gd`, `@export`)
| Parámetro | Valor | Línea | Notas |
|---|---|---|---|
| `eye_mesh` | `Orox_eye_L` | 14 | MeshInstance3D del ojo |
| `eye_material_name` | `orox_eye_L` | 16 | la superficie se busca por este material (T-199) |
| `surface_index` | **1** (defecto del script) | 18 | RESPALDO: solo si ninguna superficie lleva `eye_material_name`. En orox_v2 la 0 es el borde y la 1 el ojo. La línea `surface_index = 1` de `mole.tscn` se quita en T-202 |
| `blend_shape_name` | `eye_tic` | 20 | opcional |
| `interval_min_s` | 4,0 | 22 | rango 0,1–60 |
| `interval_max_s` | 11,0 | 23 | si min > max se intercambian |
| `duration_s` | 0,35 | 25 | rango 0,05–3 |
| `energy_factor` | 0,5 | 27 | mínimo = base × factor; 0–1 |
| `base_energy` | 0 → lee el material: **1,15** | 29 | `orox_eye_L.tres` |
| `rng_seed` | 0 = aleatoria | 31 | ≠0 reproducible (tests) |
| `enabled` | true | 32 | apagar el tic |

Resolución de superficie (`find_eye_surface()`): primera superficie cuyo material (override o de la malla) tiene `resource_name` o nombre de fichero igual a `eye_material_name`; si no hay, `surface_index`; -1 si no hay malla o el respaldo cae fuera de rango.

Valor medio ≈ 7,5 s entre tics; con 0,35 s de tic, el ojo flaquea ~4,5 % del tiempo.

## 4. Dónde vive
- Script: `game/scripts/mole/orox_eye_tic.gd` (`class_name OroxEyeTic`, nodo hijo de Mole).
- Cableado: nodo `OroxEyeTic` en `game/scenes/mole/mole.tscn`, `eye_mesh` = `Orox_eye_L`.
- Material: copia local (`duplicate`, en `resolve()`); `orox_eye_L.tres` nunca se modifica ni se guarda sucio.
- Test: `game/tests/mole/test_orox_eye_tic.gd`.
- API para cine y tests: `trigger()`, `advance(delta)`, `is_ticking()`, `pulse_at(t)`, `energy_for_pulse(p)`, `find_eye_surface()`.

## 5. Cómo afinar
- Edita los `@export` del nodo `OroxEyeTic` en `mole.tscn`; no hace falta tocar código.
- Más inquietante = menos frecuente (`interval_min_s` 8) o factor más cercano a 1 (0,7). Más evidente = factor 0,3. No bajar de 0,2 ni subir `duration_s` de ~0,5: deja de leerse como fallo.
- Para planos de cine, forzar con `trigger()` y poner `enabled = false` el resto del tiempo.
- Con el chip `reticle` el ojo sigue con su tic (T-145.7): este nodo no debe desactivarse al cambiar a retícula.

## 6. Datos: decisión cerrada
Los parámetros **se quedan como `@export`**, sin JSON (decisión del Productor). No se crea `design/data/orox/eye_tic.json`: evita duplicar valores y divergencia (L-011).

## 7. Criterios de aceptación
- Con `rng_seed` fijo, el primer tic cae dentro de [4, 11] s y dura 0,35 s.
- Emisión mínima = 1,15 × 0,5 = 0,575; nunca < 0,575 ni > 1,15.
- El ojo derecho no cambia. `orox_eye_L.tres` sin diff tras jugar.
- Sin blend shape: 0 errores en el log.
- Con la línea `surface_index` fuera de `mole.tscn`, el tic sigue actuando en el ojo (superficie hallada por `orox_eye_L`).
- Cada tic dispara un SFX `orox_eye_tic_01..03` (tras T-202).

## 8. Assets
Ninguno nuevo. La blend shape `eye_tic` ya viene en `orox_v2` (T-174). SFX `orox_eye_tic_01..03` ya entregados en T-198.
