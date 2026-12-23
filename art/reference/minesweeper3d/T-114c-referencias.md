# T-114c — Referencias (números de cubos)

- [Macro de matriz LED cian (sampleshots)](https://www.sampleshots.com/photos/s3-2wPcP72s/): cada píxel tiene un núcleo, una caída de luz y un marco negro. Tomo esa anatomía para la cara del cubo (ajustes 1 y 2 de la revisión). No copio la imagen.
- [Rótulo de matriz de puntos de noche (Flickr, lukeharold)](https://www.sampleshots.com/flickr-photos/54945754534/): con fondo oscuro, el color se queda saturado si la luz no llega a blanco. Me confirma que hay que mantener el núcleo bajo (`core_whiten` 0,18) para no lavar el color con AgX.
- [Watchfire, conceptos básicos de LED](https://www.watchfire.com/led-basics/what-are-led-signs): con un paso de píxel grande, la rejilla se ve más. Es el argumento para subir `voxel_gap` a 0,13: la rejilla negra forma parte del lenguaje.

Encaje con la identidad: un panel LED barato y gastado, con píxeles desiguales y alguno medio muerto. Cyberpunk sucio dentro de la penumbra de cine, sin juguete ni brillo limpio.
