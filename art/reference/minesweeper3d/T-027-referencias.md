# T-027 — Referencias de iluminación (Carla Banks, directora de arte)

Objetivo: que el diorama parezca **una foto de una maqueta de juguete real sobre una mesa**, sin
cambiar el estilo de los modelos. Inspiración, no copia: no se reproduce ninguna foto ni obra concreta.

| Referencia | Qué tomo | Cómo encaja |
|---|---|---|
| [Lighting options for toy photography (toyphotographers.com)](https://toyphotographers.com/2025/02/05/lighting-options-for-toy-photography/) | Una sola luz clave blanda (panel LED o ventana) que manda sobre el ánimo de la escena | Una clave cálida con sombra blanda (§6.3.1) en lugar del sol duro + ambiente plano |
| [Cinematic lighting (toyphotographers.com)](https://toyphotographers.com/2025/06/17/cinematic-lighting/) | Contraluz suave detrás del sujeto para separarlo del fondo | Contra pegada a la cámara que recorta a Tento sobre las losas tapadas (pelaje 2,6 : 1 de valor, §7.4) |
| [Toy photography: cinematic diorama (Digital Camera World)](https://www.digitalcameraworld.com/tutorials/shoot-toy-photography-this-star-wars-day-and-create-a-mini-cinematic-scene) | Panel lateral que dibuja sombras definidas; la sombra larga da el volumen | Clave más baja (40°) y lateral, no frontal: las losas y el bordillo ganan relieve |
| [Lightstalking, toy photography](https://www.lightstalking.com/toy-photography/) y [Loot Studios, miniature photography](https://blog.lootstudios.com/paint/dont-blame-your-camera-for-bad-miniature-photography/) | Clave a unos 45° a un lado y por encima; relleno con cartulina blanca o papel de aluminio en el lado contrario, sin sombra propia | Relleno sin sombras, frío y suave, que sigue a la cámara como un reflector de fotógrafo: la cara de Tento nunca queda negra |
| [Godot docs, Environment and post-processing](https://docs.godotengine.org/en/stable/tutorials/3d/environment_and_post_processing.html) | AgX (blanco 6–8 para luz realista, `AGX Contrast`), SSIL solo en Forward+, SSAO `Light Affect`, DOF lejano con distancia y transición | Parámetros concretos de §6.3 |
| [Godot docs 4.8, Using VoxelGI](https://docs.godotengine.org/en/4.8/tutorials/3d/global_illumination/using_voxel_gi.html) | VoxelGI es tiempo real y pensado para escenas pequeñas o medianas | Elegido para el diorama (unos 40 × 40 m): rebote de la mesa y del césped sin hornear lightmaps |

## Fase 5 (v1.8, prioridad al realismo, D-001)

| Referencia | Qué tomo | Cómo encaja |
|---|---|---|
| [Digital Camera World, escenas cinematográficas con figuras en miniatura](https://www.digitalcameraworld.com/tutorials/how-i-photograph-realistic-hollywood-action-scenes-with-miniature-figures-at-home) | Un panel LED lateral da sombras definidas y «de cine»; la luz manda sobre el color | Vuelve la clave fuerte 1,9 con Filmic; la sombra de las tapadas sobre las abiertas (R2) |
| [Adaptalux, fotografiar miniaturas de wargame](https://adaptalux.com/photograph-miniatures-warhammer-40k/) | Macro a f/11 a un metro: figuras nítidas y fondo muy desenfocado | El tablero entero nítido y el fondo de `02` suavizado (R8) |
| [Shotkit, fotografía de miniaturas](https://shotkit.com/miniature-photography/) | Reflectores de papel blanco para levantar las sombras sin matarlas | Ambiente mezclado frío: sombras profundas (25–40 %) pero con detalle (R5, R7) |

Lo que leo en las fotos de maquetas reales: lo que delata la escala es el **contacto** (juntas
negras, sombra pegada al pie), el **brillo del barniz que se mueve** al girar y el fondo blando.
El color exacto nunca es lo que hace que una foto «parezca real».

**Lo mío, dentro de la guía:** fotografía de calle de Bristol a la hora dorada, una luz baja y
cálida que viene de un lado y una sombra con cuerpo, nunca negra. Aplicado aquí: clave cálida y
lateral, sombras azuladas por el cielo y un contraluz que recorta la silueta. Nada de contraste de
videoclip: los números y la jerarquía del §2 mandan.
