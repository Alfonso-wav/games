# T-114e — Referencias (Miriam, tech-artist)

Base: `research/knowledge/T-200-shader-led.md` (Carlos, investigador).

- [Godot Shaders: LED/Dot Matrix spatial](https://godotshaders.com/shader/led-dot-matrix-spatial/). Tomo la estructura de celda (rejilla y distancia al centro). No tomo el borde duro sin AA ni la escritura en ALBEDO: aquí la celda es emisiva y lleva AA con `fwidth`.
- [Unity forums: moiré en panel LED](https://discussions.unity.com/t/moire-effect-in-led-panel-shader/591780). Tomo la idea de atenuar cuando el LED baja de unos píxeles: fundido por cobertura a relleno plano por debajo de 4 px por celda.
- Encaje con DarkYneo: marco negro de chapa entre celdas y una celda muerta al 50 % como máximo por dígito. Es la imperfección de un rótulo viejo de cyberpunk de barrio, sin parpadeo para no ensuciar la lectura del número.
