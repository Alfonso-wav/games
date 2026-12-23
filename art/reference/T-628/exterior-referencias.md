# T-628.3d — Referencias del exterior PBR (Paco, artista 3D)

Identidad: lúgubre, hiperrealista, imperfecta, nunca infantil (`studio/IDENTIDAD.md`). Inspirarse no es copiar: no se ha
descargado ninguna textura de terceros; los sets se generan por código (`exterior_textures.py`).

| Referencia | Qué tomo | Cómo encaja |
|---|---|---|
| [Poliigon: weathered tongue-and-groove timber cladding](https://www.poliigon.com/texture/weathered-tongue-and-groove-timber-cladding-texture-grey/11283) (solo la ficha) | Tablas gris plata con restos de pintura levantada, nudos y cabezas de clavo visibles | `clap`: pintura oscura desgastada que deja ver madera gris descubierta en parches alargados siguiendo la veta |
| [Wikipedia: Clapboard](https://en.wikipedia.org/wiki/Clapboard) | Sin tratar se grisean al lavarse los taninos | La madera descubierta de `clap` y `clap_rot` tira a gris frío, no a marrón nuevo |
| [Wisconsin Historical Society: problemas de revestimiento de madera](https://wisconsinhistory.org/Records/Article/CS4286) | Con la erosión la madera de primavera se desgasta y la tardía queda en relieve | Normal de `clap`: la veta tardía sobresale; fibras finas rectas por U, sin ondas gordas |
| [A Concord Carpenter: clapboard paint or replace](https://www.aconcordcarpenter.com/?p=36198) | La pintura falla primero en testas y por humedad desde dentro | Manchas de humedad y moho en el borde, tablas podridas oscuras en `clap_rot` |
| [Poliigon: old slate roofing texture grey](https://www.poliigon.com/texture/old-slate-roofing-texture-grey/3031) (ficha) | Superficie de clivaje rugosa, capas visibles, bordes astillados, manchas de musgo | `slate`: capas finas alargadas por U, escalones suaves en el normal, líquenes en motas |
| [NACHI: Slate roofs part 4](https://nachi.org/slate-roofs-part4-123.htm) | La delaminación ocurre por capas y se ve primero en los bordes | Aclarado y escalones de capa en el borde de cada pizarra; sin teselas con rejilla |
| [Copper in architecture (Wikipedia)](https://en.wikipedia.org/wiki/Copper_in_architecture) | Pátina de sulfato (urbana) o carbonato (rural); marrón-rojizo antes del verde | `patina`: núcleo de cobre oscuro/pardo asomando bajo el verdín, verde azulado apagado |
| [Copper Patina (metalroofing.org.nz)](https://www.metalroofing.org.nz/node/3860) | Rayas por escorrentía de agua ácida desde material inerte | Rayas verticales (por V) en `patina`, más oscuras bajo los bordes |
| [Iñigo Quilez: texture repetition](https://iquilezles.org/articles/texturerepetition) | Desplazamiento aleatorio por tile para romper el patrón | Desplazamiento aleatorio por pieza suelta en pizarra, piedra y tablas |
| [Unity Shader Graph terrain solutions](https://docs.unity3d.com/Packages/com.unity.shadergraph@17.4/manual/Shader-Graph-Sample-Terrain-Solutions.html) | Capas de macro variación a otra escala + máscaras | Terreno: tile grande (8 y 6 m), deformación suave de UV y variación de baja frecuencia en color de vértice (COLOR_0) |

Búsquedas: 4 (revestimiento erosionado, pizarra, pátina de cobre, repetición en terreno). No se encontraron fotos de
referencia directas en abierto para ladrillo/piedra de cimentación: criterio propio (ladrillo inglés 215x65x102,5 con junta de 10 mm,
sillares de granito con liquen) y la hoja de contacto final.
