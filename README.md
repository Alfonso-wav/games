# El Cuarto de Abajo

Un buscaminas en 3D y en tercera persona, casi a oscuras. Eres **Tento**, un topo cojo que paga su deuda despejando con una vara de hierro, losa a losa, el suelo minado del sótano de una casa de apuestas, mientras arriba apuestan a si vuelve a salir.

![Tento en el estudio de la casa, a la luz de una lámpara de pie](docs/estudio.png)

| | |
|---|---|
| ![Tento aparece en la puerta](docs/puerta.png) | ![La casa de noche, con Tento llegando por el camino](docs/casa.png) |

Hecho con **Godot 4.8**, Blender y GIMP. Está en desarrollo: el bucle de juego ya funciona y se está terminando el primer nivel con su arte definitivo.

Las imágenes son fotogramas de un paseo de 77 segundos por la casa, renderizado con trazado de rayos ([cómo se hizo](tools/rtx/README.md)). El juego usa la iluminación normal de Godot, así que en pantalla se ve distinto.

## Probarlo

1. Instala [Godot 4.8](https://godotengine.org/).
2. Importa `game/project.godot`. La primera vez tarda, porque procesa los modelos y las texturas.
3. Pulsa F5.

| Control | Acción |
|---|---|
| WASD | Andar |
| Ratón / rueda | Cámara / zoom |
| Clic izquierdo o Espacio | Sondear la losa |
| Clic derecho o F | Clavar una baliza |
| Mantener Tab | Mirar alrededor |
| Mantener R | Reiniciar |

## Qué hay aquí

```
game/     Proyecto de Godot: código, escenas, shaders, modelos y sonido
design/   Documento de diseño, especificaciones, datos y narrativa
art/      Guía de estilo, encargos, conceptos y scripts de Blender y GIMP
audio/    Listas de sonidos, encargos y niveles
tools/    Utilidades de captura, medición y exportación
```

Para empezar a leer: el [documento de diseño](design/gdd/minesweeper3d/gdd.md) y la [arquitectura del juego](game/ARCHITECTURE.md).

Es una copia sin historial del repositorio de trabajo. Los `.blend` y `.xcf` originales no están porque pesan varios gigas, así que algunos documentos y scripts citan ficheros que aquí no aparecen.

## De otros

- Animaciones base: [Universal Animation Library](https://quaternius.com/) de Quaternius, CC0.
- Óxido de la lata: [Rust Coarse 01](https://polyhaven.com/a/rust_coarse_01) de Poly Haven, CC0.
- Tipografías con licencia OFL: [detalle](game/assets/ui/fonts/LICENSES.md).
- `game/addons/godot_ai`: complemento de terceros, con su [licencia](game/addons/godot_ai/LICENSE).

## Licencia

El código (`.gd`, `.gdshader`, `.py` y demás scripts) va con licencia [MIT](LICENSE). El arte, los modelos, las texturas, el sonido, los personajes, los textos y el diseño del juego no: todos los derechos reservados. Lo de terceros conserva su propia licencia.
