# Casa steampunk: exterior (T-625.5)

Identidad: `studio/IDENTIDAD.md` (lúgubre, hiperrealista, imperfecta, cuento oscuro). Autor: Paco (artista 3D).

## La idea

Una casa de madera de dos plantas y buhardilla, vieja y un poco torcida, con una torre estrecha en la esquina sureste. Tejado de pizarra muy empinado (unos 50 grados) y dos chimeneas desiguales: contra el cielo se lee un triángulo roto con una aguja al lado. Entablado de clapboard con tablas nuevas y viejas mezcladas, tablas alabeadas o ausentes, tejas caídas, óxido en los herrajes y humedad en el zócalo de piedra. Alrededor casi nada: barro, un árbol seco al oeste, una valla vencida y niebla baja.

Luz de noche: luna fría y lateral desde el suroeste, ventanas ámbar encendidas solo donde hay vida (estudio, dormitorio, torre) y un farol de gas junto a la puerta.

## Elementos steampunk y su función (v2, T-625.6: «engranaje honesto»)

Todo sale de algo y va a algo. Los tres que se leen a plano general desde la cámara hero:

1. **Caldera y chimenea de hierro con vapor** (anexo oeste, a la izquierda del hero): tambor de chapa remachada y boca de fuego con ventana encendida; el tubo de hierro sube con bridas y tirantes hasta z = 16,1 m (por encima del caballete) y suelta un penacho de vapor volumétrico. Quema carbón y saca el humo.
2. **Red de tubos de cobre con válvulas y manómetros** (fachadas oeste y sur, a z ≈ 6,7 m): sale de la caldera, recorre la fachada oeste bajo los alféizares del piso alto, dobla la esquina por la sur con válvula de volante, purga con vapor y manómetro, sube por el torreón con otro manómetro y termina en un **silbato** de tres tubos de latón. Rama norte hacia el estudio como en la v1. Calienta las habitaciones y avisa con el silbato.
3. **Reloj mecánico de la torre** (cara oeste del torreón, a la derecha del hero): esfera de latón emisiva con agujas, dos engranajes visibles debajo y un cilindro de vapor que los mueve, alimentado por el riser de cobre del torreón.

Soporte:
4. **Aljibe** (oeste, sobre un andamio de madera) con bajante y salida: es el agua de la caldera, recogida del canalón.
5. **Montacargas**: pescante en el hastial sur, cuerda al cabrestante y cajón colgado bajo, junto a la puerta (z 2,2-2,8, cuerda hasta z 2,95).

Desvío declarado: las tuberías exteriores tienen Ø 80 mm (interiores: Ø 15-28 mm) para que se lean a distancia.

## Silueta torcida (v2)

Inclinación del cuerpo hacia el oeste con la altura (hasta ~0,5 m en el alero alto), torre inclinada hacia el este, caballete combado (~0,55 m) y chimeneas desviadas. La deformación es solo de cizalla en las zonas bajas y no cambia el tamaño de los huecos. Medidas tras deformar: ventana del estudio 1,50 x 1,40 m, ventana del dormitorio 1,20 x 1,40 m, puerta 1,25 x 2,10 m. Se ha quitado la ventana alta de la cara oeste del torreón (la ocupa el reloj).

## Puerta principal (guion T-628 v2)

Hueco x -1,85..-0,60 (1,25 m), z 0,6..2,7, en la fachada sur. La hoja es un objeto aparte (4 objetos hijos del empty `door_leaf`, con propiedad `open_angle_deg = 95`), con el pivote en la bisagra OESTE (-1,85; -4,255; 0,6). Abre hacia dentro girando +95 grados en Z: la hoja abierta queda en x -1,98..-1,79, y -4,29..-3,01, dentro del hueco y sin chocar con el farol ni el porche. Se ha quitado la hoja blanquecina de la trampilla del hastial sur (era la lámina `oak.x`).

## Suelo, camino y cancela

- Barro mate e irregular (`dirt`, 148 x 188 celdas, x -27..22, y -38..24) con roderas a lo largo del camino (x = -1,2 + 0,1 sen(0,4 y) para y < -10,8) y charcos pequeños (disco de agua en depresión). Más allá, terreno lejano (±220 m) que sube en colinas suaves y se funde con la niebla: sin línea de horizonte dura.
- Camino de losas al ras (cara superior a z = 0,008, subida < 1 cm), de y -10,6 a -6,7, centrado en x ≈ -1,225.
- Valla en y = -10,5 con cancela: **paso libre 0,98 m** entre las caras interiores de los postes (x -1,69..-0,71), sin pinchos en el hueco; la hoja abierta gira hacia fuera sobre el poste este.

## Luz y cristales (v2)

El disco de la luna, de las luces de ventana y del farol ya no son visibles para la cámara, ni por reflejo ni a través del cristal (`visible_camera`, `visible_glossy`, `visible_transmission` en falso): fuera las manchas redondas de la v1.

Polígonos: 225 888 triángulos (sin volúmenes de niebla ni vapor). Huesos: ninguno.

## Plantas (croquis)

```
N (caldera + chimenea, anexo)
        +----------------------+
 O      | PB: ESTUDIO 5,0x4,5  |   ventana N 1,5 m (z 1,0-2,4 sobre su suelo)
        |     (puerta interior)|
        | PB: entrada, S       |   puerta 1,0 x 2,1 m, 4 peldaños de 0,15 m
        +----------------------+  + TORRE (SE): escalera y cuarto
 P1: DORMITORIO 4,7x4,2, ventana O 1,2 m (z 1,0-2,4); resto: pasillo, trastero
 Buhardilla: trampilla S (montacargas), ventana N
S (fachada principal, puerta)
```

Las puertas de estudio y dormitorio son interiores y no salen en fachada.
