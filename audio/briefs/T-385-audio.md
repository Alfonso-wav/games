# T-385 — Audio: golpe de la lata 0417 (primera victoria de Tento)

Spec: `design/specs/minesweeper3d/T-003-core.md`, Parte T.5 (T-4 y T-5).

| Nombre | Evento | Duración | Carácter | Bucle | Prioridad |
|---|---|---|---|---|---|
| `tento_can_drop_01` | Cobro: la lata 0417 se para en el gancho a t = 2,6 s | 1–2 s | Golpe metálico seco de lata de conserva sobre chapa o mostrador, sala oscura, micro cerca, sin cola reverberante | No | Alta |
| `tento_can_drop_02` | Variante de `tento_can_drop_01` (mismo evento, otro golpe) | 1–2 s | Igual, otro golpe, algo más de chapa | No | Alta |

Restricciones: sin música, sin voces, pico menor de −1 dBFS. No toca escenas ni scripts (cableado en T-383, Fernando).
