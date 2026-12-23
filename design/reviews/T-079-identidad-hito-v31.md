# T-079 — Revisión de identidad, hito Tento v31 (Johannes, director creativo)

Fecha 2026-12-15. Juzgado contra `studio/IDENTIDAD.md` y `archivo/canon-darkyneo.md`.
Límite de 15 llamadas: abrí 9 de las 19 capturas (una o varias por carpeta). No vistas: `T-049y-w/d1_room_tento`, `t5_topdown_m5`, `T-049y-z/01_m5_t5_baliza`, `T-049p2/s02_floor_cine_lying`, finales defeat_01/02/04, victory_01/02/04/05. Lo dicho de esas carpetas se apoya en las hermanas vistas.

## 1. ¿Encaja? (una frase por captura)
- **T-037.v31/01_opening_hatch**: Medio. Cámara baja, vano negro y suelo húmedo con brillo dan tensión, pero Tento es silueta casi plana con un contorno magenta que no pertenece a ninguna fuente.
- **T-037.v31/02_walk_slow**: No. La baliza es un rectángulo blanco de bordes duros pegado al suelo, parece UI de editor, y Tento sigue siendo una mancha con borde rosa.
- **T-037.v31/03_idle_profile_fins**: No. Misma silueta con borde magenta, sin pelo ni poros a la vista; la sala es buena pero el protagonista no aguanta captura.
- **T-049y-z/02_d1_tento_room**: Sí en sala. Bombilla única, niebla, azulejo sucio, CRT con texto (NO SALE, DEBE 3.112) y negros reales: es la identidad. Tento a esa distancia es un puntito con borde magenta.
- **T-049p2/d3_trunk_cine_lying**: Sí a medias. Es el primer plano donde Tento se ve como topo (gorra, hocico, camiseta, vara, lata «1 KG», vaho). Luz cálida de lado con sombra, buen cine. Pero el borde magenta/rosa se come el realismo y la piel es mate sin pelo legible.
- **T-049y-w/s02_floor_lata**: Sí en composición. Contraluz de la bombilla, vía en el suelo, silueta cojeando con la vara; legible y lúgubre. Mismo borde magenta.
- **T-049y/finales/defeat_03_d03_trunk**: Sí. Plano a ras de suelo, Tento caído con la vara, bombilla al fondo; lástima, no comedia (L de T-049q cumplida). Magenta otra vez.
- **T-049y/finales/defeat_05_d05_stamp**: Sí. Tarjeta negra, stencil rojo sello y firma a lápiz del Contable: Tarantino puro y legible. Algo vacía (solo texto), pero correcta.
- **T-049y/finales/victory_03_v03_crt**: Sí, muy. Plano detalle de CRT con scanlines, aberración y números diegéticos, azulejo con pátina. Cyberpunk sucio bien hecho.

## 2. Las 3 cosas que más alejan el juego de la identidad (por impacto en el CEO)

### 1. El contorno magenta/rosa de Tento (aparece en 8 de 9 capturas)
- **Qué se ve:** un borde fucsia brillante recorre toda la silueta de Tento, incluso a 8 m y de espaldas. Ninguna luz de la sala es magenta. Rompe «luz de cine / fuentes motivadas» y lo hace parecer recortado.
- **Posible causa:** el truco de contraluz T1 (rim) del canon, con tinte o sin tope, o un contorno/outline de depuración. Sospecho del rim: el canon exige `min(max(0,25·clave, RIM_FLOOR), RIM_CAP)` y Fresnel de 6 px.
- **Puesto:** `lookdev-artist`.
- **Cambio concreto:** pasar el color del rim al color de la bombilla (2.400–2.800 K, ámbar) en vez de magenta; bajar RIM_CAP un 50 % y pasar la prueba de apagado (L-085). Medir en las capturas `02_walk_slow` y `d3_trunk` antes y después. Si es un outline de depuración, quitarlo.

### 2. Tento sigue sin tener densidad de primer plano: pelo, poros, piel (ni en el plano cercano)
- **Qué se ve:** en `d3_trunk_cine_lying`, la mejor captura, el cuerpo es una masa oscura lisa con hocico rosa plástico y manos de goma lisas. A cámara de juego (`02_walk_slow`) es una mancha. Choca con las reglas 3 y 4 (densidad real, pelo).
- **Puesto:** `character-artist` (con `lookdev-artist` para el shader).
- **Cambio concreto:** (a) activar `dy_fur_shell` en cuerpo y brazos con 64 capas (ya medido +0,82 ms) y pelo negro pizarra de la guía; (b) subir el roughness y bajar la saturación de hocico y manos (rosa chicle a piel curtida gris-rosada, con poros en normal ×1,7 según A11d); (c) dar un fill muy débil frío (azul, ≈4.500 K) a Tento para que su volumen se lea sin rim.

### 3. La baliza y la UI de juego se ven como editor, no como objeto del mundo
- **Qué se ve:** en `02_walk_slow` y `03_idle`, la baliza es un cuadrado de baldosa a todo color con borde blanco duro, brillante contra un suelo apagado; en `03` aparece cortada con forma de mancha. Además el texto de controles en la base es gris plano de pantalla. Rompe la regla 5 (legible porque emite luz propia, no porque sea un parche).
- **Puesto:** `lookdev-artist` para el material de la baliza y `artista-2d` para la UI.
- **Cambio concreto:** sustituir el borde blanco por un hilo de neón estrecho (regla T-049t: núcleo + halo) en color de peligro apagado, con la baliza como decal que recibe la luz de la sala (sombra y grano de baldosa) y no color puro; la franja de controles, ocultarla tras 10 s o pasarla a una etiqueta de CRT con VT323 y fondo translúcido oscuro.

## 3. Una cosa a la altura: no tocar
**Las CRT y la sala de abajo** (`victory_03_v03_crt`, `02_d1_tento_room`): luz única de bombilla, niebla, azulejo con pátina, negros reales, texto VT323 con aberración y numeración diegética. Es Little Nightmares + cyberpunk sucio sin copiar a nadie. Cualquier retoque de luz de sala debe pasar por mí.

## Veredicto
**Aprobado con cambios.** Sala, cine y tarjetas: a nivel. Protagonista y objetos de juego: por debajo. Orden de ataque: 1 (barato, un parámetro) → 3 → 2 (el más largo). Todo cambio mantiene la coherencia con la guía v2.3 y el canon.
