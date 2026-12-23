# T-079h — Highlight de la casilla objetivo (Johannes, director creativo)

Fecha: 2026-12-15. Identidad: `studio/IDENTIDAD.md` (luz motivada, cyberpunk sucio, imperfección).

## Corrección de T-079 (cambio 3)

~~El rectángulo blanco de borde duro es la baliza.~~ Error mío. Es el `Highlight` de `game/scripts/board/board.gd` (quad con `game/shaders/fx/ms_gobo_outline.gdshader`, color `ms_gobo` #D6E4FF, contorno cerrado de 0,08 m). Confirmado en `T-079b/01_baliza_partida.png` y `T-037.v31/02_walk_slow.png`: marco blanco cerrado, plano, sin luz. Todo en la sala es luz motivada; esto es una línea de UI pegada al suelo.

## Decisión: (d) mezcla de (b) y (c)

No (a): el marco blanco cerrado grita "interfaz" y compite con el neón naranja de la baliza.
No (c) puro: el naranja/rojo ya significa baliza. Un segundo hilo de neón cerrado duplica el lenguaje y llena el suelo de rectángulos.

Se queda la luz proyectada, que ya existe (`GoboLight`, SpotLight3D hijo de Highlight). Esa luz pasa a ser el selector. El contorno deja de ser marco y pasa a cuatro esquinas.

## Aspecto concreto

- **Luz (selector principal):** foco tenue, lectura de linterna de casco de Tento. Color frío #BFD8E6 (blanco azulado sucio), energía baja: que se note en el suelo mojado y la niebla, sin iluminar la sala. Borde del gobo blando (penumbra amplia), forma cuadrada algo irregular, con leve ruido de polvo.
- **Contorno:** ~~marco cerrado #D6E4FF, 0,08 m~~ pasa a cuatro esquinas en L (brackets), brazo = 22 % del lado, grosor 0,03 m, color cian apagado #6FB7C9, emisivo bajo (similar al neón de la baliza pero en cian, intensidad ~60 % de la baliza). Sin lado completo.
- **Relleno** (`fill_alpha`): casi nulo, tapada 0,05, abierta 0,02; destello al sondear 0,35 y vuelve en 0,25 s.
- **Animación:** deslizamiento ease-out cúbico se mantiene. Respiración de intensidad ±8 % a 0,5 Hz. Al sondear, parpadeo de neón defectuoso de 2 ticks, no un flash blanco plano.
- **Con baliza en la casilla:** se mantiene el cambio actual a cálido (`ms_gobo_flag` #FFC25A) en la luz; las esquinas pasan a ámbar apagado.
- **Regla de color:** cian/frío = "dónde miro"; naranja/rojo = "lo que he marcado". No mezclar.

## Quién lo hace

- `lookdev-artist` (Opus): shader `ms_gobo_outline.gdshader` (esquinas, emisivo, parpadeo), parámetros de luz y color en `GoboLight`, textura/ruido del gobo.
- `gameplay-programmer`: solo exponer los parámetros nuevos desde `board.gd` si hace falta; sin tocar lógica.
- `director-arte` (Carla): una ronda de revisión de estilo con captura a cámara de juego, junto a una baliza.
- Aceptación: en captura no hay línea blanca cerrada; el selector se lee a 3 m de cámara sin parecer UI; no se confunde con la baliza.
