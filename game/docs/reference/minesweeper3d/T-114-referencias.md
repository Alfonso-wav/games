# T-114 — Referencias (Fernando, gameplay)

Números del buscaminas hechos de cubos (pixel art con volumen).

- https://itch.io/game-assets/tag-pixel-font/tag-voxel — fuentes voxel de rejilla grande (13×15). Tomo lo contrario: a 0,9 m de alto y vistas desde la cámara cenital, una rejilla 5×7 con trazo de un píxel se lee mejor que una fina. 
- https://www.cgtrader.com/3d-model-collections/cyberpunk-alphabet-vol-01-solid-and-neon — letras sólidas frente a letras de neón. Tomo la idea de «letra de canal»: la cara emite y el canto es chapa oscura. Encaja con dy_emissive_glyph (tapa +Z emite, laterales metal).
- https://www.1001fonts.com/pixelvolt-font.html — pixel retro cyberpunk. Tomo las esquinas mordidas (2, 3, 6, 8 sin esquinas llenas) para que no parezca una fuente de juguete.

Cómo encaja con DarkYneo: los cubos llevan un hueco del 10 % que deja ver la chapa en sombra entre bloques (rótulo de LEDs viejo), y cada cara sobresale una cantidad aleatoria (voxel_jitter_m) para que la luz rasante rompa el plano. Fuente 5×7 diseñada para el juego, no copiada.
