# Guía de estilo — minesweeper3d · v2.1 «DarkYneo»

Versión 2.1 · T-037.2b · Directora de arte (Carla Banks) · 2026-12-14
Manda sobre esta guía: `studio/IDENTIDAD.md`. Esta guía manda sobre cualquier brief anterior.
**Reparto con el GDD** (`design/gdd/minesweeper3d/gdd.md` v2.0, L-072): en lo de diseño (reglas,
ficción, ritmo, cámara, controles, velocidad) manda el GDD; en lo visual (paleta, materiales, luz
concreta, presupuestos, acabado) manda esta guía. Lo dudoso va marcado **[→ Johannes]**.

**Cambios en la v2.1 (T-037.2b, alineación con el GDD v2.0).** La parte A no cambia. La parte B se
reescribe entera; cada cambio va marcado **[v2.1]**. La parte B de la v2.0 queda como **Anexo G,
derogada**, solo para leer el historial.
1. **Ficción:** «El Sótano de Sondeo» pasa a ser **«El Cuarto de Abajo»** (sótano de apuestas bajo
   una tienda de empeños, escala ×6,67). Fuera las trampillas de madera, las tres bombillas y el
   neón «SONDA». Entran la canaleta, la compuerta de rejilla, la cámara de vigilancia, el foco de
   seguimiento y el respiradero con neón de la calle.
2. **Vocabulario:** banderas → **balizas** (con piloto rojo); minas → **cargas de percusión** (lata
   de conserva con fulminante). «Mina» queda solo como término de reglas y de código.
3. **Losas:** tapada = **baldosa hidráulica** entera; abierta = **cajón de cemento oscuro** al
   retirarse la tapa. Se invierte el valor: ahora la abierta es la oscura.
4. **Tento:** sin casco, sin chaleco y sin rodillera de chapa. Lleva arnés de cuero, tubo de lata
   con balizas, etiqueta de la casa y **férula de alambre** en la pierna izquierda. La vara es de
   hierro y **hace de muleta en la mano derecha**.
5. **Glifos:** 0,9 m de alto, base a 0,5 m, grosor 0,12 m, giro frenado del GDD
   (ω = 45 + 255·|sen φ| °/s, ≈ 2,2 s por vuelta, ≥ 65 % legible).
6. **Cámara:** la del GDD (3,2 m, rango 2,4–4,5 m, 25°) y la vista «Mirar». Fuera la «vista de
   mapa» y el balanceo con la cojera.
7. **Velocidad:** se quitan las cifras de autor (0,52 m/s). La fija la cuenta de locomoción de
   Kenji (T-037.5). Aquí solo queda el rango visual aceptable (§B3.6).
8. **Objetivo:** el marco láser verde ácido pasa a ser el **recorte del foco** (luz fría, ámbar con
   baliza). `ms_target` se deroga.
9. **HUD:** sobreimpresión de cámara de vigilancia en las esquinas, como pide el GDD. Fuera la
   propuesta de marcador en los CRT.

**Cambios en la v2.4 (T-145.1, orden del CEO del 2026-12-15).** Se marcan **[v2.4]**.
1. **Regla general: más mate, más contraste y brillos menos luminosos.** Vale para todo, no solo para el
   personaje. Nueva §A3.5 y valores nuevos en §A1 (prueba del negro), §A2.2 (contraste AgX, ambiente y glow)
   y §B6.2 (D1).
2. **Nada de formas «redonditas»:** planos, aristas y pliegues de cuña (§A3.4 y §A3.5).
3. **Nuevo protagonista: Orox** (chibi, todo negro mate y ojos azules emisivos), con sistema de sockets para los
   módulos de chipeo. Resumen en §B11 y detalle en `art/briefs/minesweeper3d/T-145.1-orox.md`.
4. **Tento queda reservado para más adelante** (§B3). No se borra ni se toca.

**Qué cambia y por qué.** El CEO rechaza el aspecto de la v1.x (capturas
`game/tests/captures/T-027/v5/02_board_full.png` y `03_tento_close.png`): plano, poco detalle,
nada realista, de baja resolución, infantil y con aspecto de sandbox. Diagnóstico de la revisión:

1. **Luz de mediodía en todo el plano.** No hay ni un negro: la escena entera está entre L\* 45 y 90.
   Sin zonas negras no hay misterio ni volumen.
2. **Materiales de color plano** sin textura, sin desgaste y sin variación de una losa a otra: 100
   losas idénticas son un patrón de baldosa, no un sitio.
3. **Cámara cenital a 10 m:** Tento mide 60 px de alto. Ningún detalle sobrevive a esa distancia, así
   que nadie lo hizo. La cámara define el presupuesto de detalle.
4. **Paleta de juguete** (teal, crema, naranja, césped lima) y números de pegatina con halo.
5. **Espacio abierto** (césped, mesa, cielo): se lee como un sandbox, no como un lugar.

La v2.0 lo sustituye todo: estilo, paleta, luz, cámara, materiales, presupuestos, Tento, losas,
números y entorno. **Lo único que se conserva son las reglas de juego** (rejilla 10 × 10, paso de
2 m, altura de 1,40 m de Tento, estados de la losa) y las convenciones técnicas de §10 del anexo
(ejes, unidades, glb). La v1.10 entera queda al final como **Anexo H, derogada**, solo para leer las
revisiones antiguas.

**Esta guía tiene dos partes:**
- **Parte A — Identidad DarkYneo.** Vale para cualquier juego del estudio. Ningún proyecto la
  rebaja; un proyecto solo puede **añadir** reglas.
- **Parte B — Buscaminas.** Lo propio de este juego.

---

# PARTE A — IDENTIDAD DARKYNEO (precedente de todos los proyectos)

## A1. El estilo en una frase

**Realismo de maqueta siniestra:** personajes pequeños, hechos con materiales creíbles y llenos de
imperfecciones, dentro de espacios cerrados enormes y oscuros, iluminados por muy pocas luces
motivadas que dejan negro de verdad entre ellas. Tecnología vieja y remendada (CRT, cables, neón
sucio) como único acento de color saturado.

Tres pruebas que todo plano tiene que pasar:
- **Prueba de la captura:** cualquier fotograma a cámara cercana aguanta como fondo de pantalla a
  1080p. Si un plano no lo aguanta, falta detalle donde mira la cámara.
- **Prueba del negro:** al menos un **25 %** del encuadre está en sombra profunda (L\* < 12) **[v2.4;
  antes 20 %]**. Si todo se ve, nada da miedo.
- **Prueba del contraste [v2.4]:** en la captura de juego, el percentil 5 de L\* es ≤ 6 y el percentil 95 es
  ≥ 70. Hay negro de verdad y claro de verdad, no un gris medio en todo el plano.
- **Prueba de la fuente:** de cada luz que se ve en pantalla se puede señalar de dónde viene
  (bombilla, pantalla, rendija, neón). Una luz sin fuente visible o deducible se rechaza, salvo los
  trucos de cine de §A2.3.

## A2. Luz

### A2.1 Principios
1. **Pocas fuentes motivadas.** Entre 2 y 5 fuentes que proyectan sombra por espacio. Cada una se ve
   o se deduce (cono de bombilla, reflejo de pantalla, haz de rendija).
2. **Cálido contra frío.** Las fuentes humanas (bombilla, vela, sodio) son cálidas (2.200–3.000 K).
   El ambiente, la luna y las pantallas son frías (6.500–9.000 K o cian). Nunca dos fuentes cálidas
   del mismo tono enfrentadas: aplanan.
3. **Islas de luz.** La luz cae en charcos con bordes claros (cono de foco, atenuación corta). Entre
   charcos hay penumbra y negro. El jugador va de isla en isla.
4. **Negro de verdad, pero con forma.** Las zonas negras no son un vacío: una silueta, un brillo de
   borde o un reflejo húmedo dicen que ahí hay algo. Negro sin ninguna forma solo en el fondo lejano.
5. **Niebla volumétrica siempre.** Polvo en suspensión que hace visibles los conos de luz. Es la
   herramienta principal de profundidad.
6. **La luz se mueve un poco.** Una bombilla que oscila, un neón que parpadea o una pantalla que
   late. Despacio (ver §A2.4): la luz viva es lo que da sensación de sitio habitado.

### A2.2 Ajustes base de Godot 4.8 Forward+ (partida para cualquier proyecto)

| Ajuste | Valor de partida | Nota |
|---|---|---|
| Renderer | Forward+ | La niebla volumétrica, VoxelGI, SDFGI y SSIL no existen en Mobile ni en Compatibility |
| `tonemap_mode` | **AgX** (`tonemap_agx_contrast` **1,25–1,45** [v2.4; antes 1,1–1,3]) | Rango alto sin quemar las bombillas. Filmic como plan B. Linear prohibido |
| Exposición | Fija (`tonemap_exposure` 0,9–1,4). **Sin autoexposición** | La oscuridad tiene que ser estable al girar la cámara |
| Ambiente | `ambient_light_source` = Color, `#0E1218` a energía **0,03–0,10** [v2.4; antes 0,05–0,15] | Solo evita el negro absoluto en las caras de cerca. El relleno lo dan el rebote (GI) y las fuentes |
| Fondo | `background_mode` = Color `#000000` (o Sky solo en exteriores) | En interiores no se ve cielo |
| GI | **VoxelGI** para espacios cerrados de hasta 40 m (geometría estática horneada, luces dinámicas válidas); SDFGI solo en espacios abiertos grandes | VoxelGI admite luces que se mueven y cambian de energía |
| SSAO | `radius` 0,6–1,0, `intensity` 1,5–2,5, `light_affect` 0,1–0,3 | Contacto en pies, juntas y esquinas |
| SSIL | Activado, `radius` 2–3 m, `intensity` 0,5–1,0 | El rebote de color de los neones en el suelo |
| SSR | Activado solo si hay suelo mojado o metal pulido a cámara | Charcos y chapa mojada |
| Sombras | `directional_shadow/size` 4096, `positional_shadow/atlas_size` 4096, `soft_shadow_filter_quality` High | Las sombras blandas con contacto duro dependen de esto |
| Niebla volumétrica | `volumetric_fog_enabled`, `density` 0,02–0,05, `albedo` gris cálido `#A39C94`, `anisotropy` 0,5–0,7, `length` 30–64 m, `detail_spread` 2, `temporal_reprojection` sí con `amount` 0,9 | `anisotropy` alta hace que los conos brillen mirando hacia la luz |
| Glow | **[v2.4]** `glow_hdr_threshold` **1,2**, `intensity` **0,3–0,6**, `bloom` **≤ 0,02**, mezcla Softlight (Additive solo en una prueba de look-dev aprobada) [antes 1,0 · 0,6–1,0 · 0,02–0,05] | Solo brillan las fuentes y los emisivos, con halo **corto**: la legibilidad la da el núcleo, no el halo |
| Antialiasing | TAA + FXAA desactivado, o MSAA 4× si el pelo por capas hace ruido. Se elige mirando el pelo y los números en movimiento | Las capas de pelo con *alpha hash* necesitan TAA para no centellear |

### A2.3 Trucos de cine permitidos
- **T1, luz de personaje.** Una luz de relleno o de contra que solo ilumina la capa «hero» (capa de
  render 2), sin sombra y con energía volumétrica de niebla 0, a ≤ 25 % de la energía de la clave
  (≤ 35 % con la cámara a < 2 m). Siempre en la dirección de una fuente real que se vea o se sugiera
  en el plano, y **con el color de esa fuente**: nunca un color que no exista ya en la escena.
- **T2, ojos.** Una luz puntual diminuta que solo afecta a los ojos para darles el brillo húmedo
  (`light_cull_mask` = capa 3, «eyes»).
- **Emisivos que no iluminan.** Un emisivo no es una luz. Si un emisivo tiene que teñir el suelo,
  se finge con un decal aditivo o con una luz pequeña sin sombra, contados en el presupuesto.

### A2.4 Movimiento de luces
- Oscilación de una lámpara colgada: ±2–4°, periodo 4–7 s. Más rápido deja estelas en la niebla
  volumétrica (reproyección temporal).
- Parpadeo: solo en luces sin sombra o con `volumetric_fog_energy` = 0 durante el parpadeo, por la
  misma razón.
- Ninguna luz que el jugador necesite para leer el juego parpadea hasta apagarse del todo.

### A2.5 Postproceso (es parte del arte, lo hace look-dev)

| Efecto | Valor | Regla |
|---|---|---|
| Grano de película | Intensidad 0,03–0,06, grano de 1,5 px a 1080p, animado a 24 fps | Más visible en sombras que en altas luces (como una película). Nunca sobre la UI |
| Aberración cromática | ≤ 0,6 px en el centro y ≤ 2 px en las esquinas | Solo radial. Nunca en el centro de la pantalla |
| Viñeta | 0,25–0,40, suave | Cierra el plano hacia el personaje |
| Gradación | LUT o ajuste de curvas: negros levantados ≤ 2 %, sombras hacia azul-verde frío, altas luces hacia ámbar | Un solo LUT por espacio. Nada de virados de color fuertes |
| Profundidad de campo | Lejana siempre; cercana solo en cinemáticas | En juego, nunca sobre lo que el jugador tiene que leer |
| Distorsión de lente | No | |

## A3. Materiales e imperfección

### A3.1 Reglas PBR
- **Albedo realista:** ningún no metal por debajo de sRGB 30 ni por encima de sRGB 240. Carbón y
  hollín rondan 30–45; hormigón 90–130; tela vieja 60–110.
- **Metales:** `metallic` 1,0 y albedo 150–230 (hierro oxidado: `metallic` 0 en las zonas de óxido,
  con máscara). Nada de metales intermedios (0,3–0,7) salvo en transiciones de máscara.
- **La rugosidad cuenta la historia.** Cada material tiene un mapa de rugosidad con variación de al
  menos ±0,15 (huellas, grasa, zonas pulidas por el uso, humedad). Rugosidad constante = plástico =
  rechazado.
- Texturas en flujo metal/rugosidad, empaquetadas como **ORM** (R = oclusión, G = rugosidad,
  B = metal).

### A3.2 Imperfección obligatoria
Nada sale limpio de fábrica. Todo asset visible a menos de 5 m de la cámara lleva **al menos tres**
de estas capas, con máscaras (curvatura, oclusión, posición en altura o pintadas):
1. **Suciedad acumulada** en cavidades y en la parte baja (gradiente desde el suelo).
2. **Desgaste de bordes:** pintura saltada, madera pulida o metal brillante en las aristas.
3. **Manchas:** humedad, aceite, óxido que gotea, cal.
4. **Daño:** arañazos, abolladuras, grietas, desgarros, remiendos.
5. **Asimetría:** ningún objeto orgánico o hecho a mano es simétrico. Un tornillo falta, una tabla
   está más hundida.
6. **Variación por instancia:** cuando hay repetición (losas, ladrillos, tornillos), cada instancia
   cambia de tono (±5 % de valor), de rotación de textura y de cantidad de suciedad mediante
   `instance_shader_parameter`. Dos instancias vecinas nunca se ven iguales.

### A3.3 Densidad de detalle por distancia de cámara
La cámara manda: el detalle se gasta donde mira.

| Banda | Distancia a la cámara | Qué se exige | Densidad de textura |
|---|---|---|---|
| **H — Héroe** | 0–3 m (personaje principal, lo que tiene en las manos, su suelo) | Esculpido horneado a normales, poros o fibra, pelo individual en la silueta, SSS, desgaste pintado a mano, micro-normales de detalle | ≥ **2.048 px/m** (mapa base) + mapa de detalle a ≥ 8.192 px/m efectivos |
| **M — Medio** | 3–10 m (suelo de juego, props interactivos, paredes cercanas) | Normales horneadas o trim sheets, 3+ capas de imperfección, variación por instancia | ≥ **1.024 px/m** + detalle tileable |
| **F — Fondo** | > 10 m | Silueta y valor. Texturas tileables, decals grandes, la niebla y la oscuridad hacen el resto | ≥ **256 px/m** |

Regla de LOD: cada malla de banda H o M tiene al menos 2 LOD (los genera el importador de Godot o
se hacen a mano si la silueta se rompe) y ningún salto de LOD se nota a 1080p.

### A3.4 Contorno y estilización
- Sin shader de contorno en 3D. La separación la dan la luz, el contraluz y la niebla.
- Proporciones sí pueden ser raras (cabezas grandes, cuerpos encorvados): la estilización está en la
  **forma**, nunca en el material. Un personaje estilizado con piel, pelo y tela creíbles.
- **[v2.4] Estilizado no es inflado.** Una cabeza grande se construye con planos y aristas, no con una
  esfera. Ver §A3.5.

### A3.5 Mate, contraste y forma con aristas [v2.4, orden del CEO 2026-12-15, T-145.1]

> CEO: «el modelado me parece demasiado redondito y los brillos demasiado luminosos, querría algo más mate
> y con más contraste oscuro/claro en general». Vale para **todo** asset y todo plano: personajes, props,
> sala, VFX y postproceso.

**Mate**
1. **Rugosidad mínima de los no metales: 0,55.** Excepciones: superficies mojadas (`dy_wet_surface`), la córnea
   de un ojo (`dy_eye`) y el vidrio. Tela de 0,75 a 0,95, cuero de 0,6 a 0,8, goma de 0,65 a 0,8, piedra y
   hormigón de 0,7 a 0,95.
2. **Metales:** rugosidad ≥ 0,35, salvo en las aristas gastadas por máscara (≥ 0,2). El metal oscuro de uso
   (pavonado o pintado) es el de por defecto, y el metal claro brilla solo donde se ha gastado.
3. **Especular** de 0,25 a 0,40 en los no metales (nunca el 0,5 por defecto en tela ni en piel seca). El sheen
   de tela y pelo es ≤ 0,15.
4. **Tope de brillo:** en la captura de juego, ningún reflejo especular de un no metal seco pasa de L\* 70. Lo
   único que pasa de L\* 85 son las fuentes, los emisivos y los charcos.

**Contraste oscuro/claro**
5. Cada plano tiene **las dos puntas del rango:** negro de verdad (prueba del negro de §A1, 25 %) y claro de verdad
   (percentil 95 de L\* ≥ 70: baldosa bajo la bombilla, recorte del foco o neón). Se prohíbe el plano de grises medios.
6. **El contraste se consigue bajando, no subiendo:** se oscurece el ambiente (§A2.2), se acorta la atenuación de las
   fuentes y se sube `tonemap_agx_contrast`. **Nunca** se suben la exposición ni el glow para «dar contraste».
7. **Brillos menos luminosos:** el halo de glow es corto (§A2.2 v2.4). La energía de un emisivo se fija por legibilidad
   (§A8, 4,5 : 1) y no por espectáculo. Si un emisivo ya se lee, no se le sube energía.
8. **Valor antes que color:** cada asset tiene un plan de 3 valores (masa, arista y acento) que se ve en la miniatura en
   gris. Un objeto negro se separa del fondo por la luz de borde y por el desgaste de sus aristas, nunca porque se aclare su albedo.

**Forma: nada redondito**
9. **Planos y aristas.** Los volúmenes se bloquean con cajas, cuñas y chaflanes. Sirven las curvas tensas, pero no la
   superficie hinchada: ningún contorno de silueta es un arco de curvatura constante de más de 40°.
10. **Radios de bisel** a escala de juego: ≤ 0,012 m en las aristas principales de personaje y de prop héroe; en las de
    decorado, ≤ 0,02 m o el 2 % de su lado mayor. Un bisel solo suaviza el reflejo, nunca la forma.
11. **Tela con pliegues de cuña** (perfil triangular, cresta de radio ≤ 0,008 m) y costuras en escalón. La tela no son tubos.
12. **Prueba de la esfera:** la silueta de un personaje o de un prop héroe, puesta junto a una esfera y una cápsula a la
    misma escala, no se parece a ninguna de las dos.
13. **Assets antiguos:** se aplica a todo lo nuevo. Lo ya aprobado se revisa con estas reglas cuando se toque, y la sala y
    la luz se reajustan en una pasada de look-dev (→ tech-artist).

## A4. Paleta lúgubre con acentos cyberpunk

La paleta define **albedos y colores de luz**. El color final en pantalla lo decide la luz. Los
tokens `dy_*` son del estudio y valen para cualquier juego. Cada proyecto añade los suyos con su
prefijo (aquí `ms_*`).

### A4.1 Base lúgubre (el 85–90 % de cualquier plano)

| Token | HEX | Uso |
|---|---|---|
| `dy_void` | `#07080A` | Negro de fondo, color de niebla en zonas sin luz. Nunca como albedo |
| `dy_soot` | `#1C1D21` | Hollín, goma, metal pintado de negro, carbón |
| `dy_concrete` | `#5E5C58` | Hormigón, yeso sucio, cemento |
| `dy_concrete_wet` | `#3A3936` | Hormigón mojado o manchado de humedad |
| `dy_brick` | `#5A3528` | Ladrillo viejo |
| `dy_wood_old` | `#4A3A2C` | Madera vieja, tablones, muebles |
| `dy_wood_rot` | `#2F2820` | Madera podrida, húmeda o quemada |
| `dy_rust` | `#6B3A1F` | Óxido (con `dy_rust_light` en las zonas secas) |
| `dy_rust_light` | `#9A5A2E` | Óxido seco, polvo de óxido |
| `dy_iron` | `#8C8F93` | Hierro, acero (metálico) |
| `dy_copper_old` | `#7A5B44` | Cobre y latón viejos (metálico); pátina `#4F6B5E` en cavidades |
| `dy_cloth_faded` | `#4C5560` | Lona y tela descoloridas |
| `dy_grime` | `#2A241D` | Capa de suciedad (se multiplica sobre el albedo) |
| `dy_bone` | `#C9BFAE` | Hueso, cerámica vieja, papel amarillento: el claro más claro de un no emisivo |

### A4.2 Colores de luz

| Token | HEX | Fuente |
|---|---|---|
| `dy_light_tungsten` | `#FFB46B` | Bombilla incandescente (≈ 2.700 K). La clave cálida del estudio |
| `dy_light_sodium` | `#FF8F3A` | Farola de sodio, luz de emergencia vieja |
| `dy_light_moon` | `#7E9CC8` | Luna, cielo de noche por una rendija |
| `dy_light_crt` | `#7FE8E0` | Pantalla CRT encendida |
| `dy_ambient` | `#0E1218` | Ambiente frío de base |

### A4.3 Acentos cyberpunk (≤ 5 % del encuadre, siempre emisivos o reflejados)

| Token | HEX | Uso |
|---|---|---|
| `dy_neon_magenta` | `#FF2E88` | Neón publicitario roto, cables con LED |
| `dy_neon_cyan` | `#22E5FF` | Interfaces, hologramas, LED de equipos |
| `dy_neon_acid` | `#C8FF2E` | Avisos y peligro tecnológico. Cada proyecto puede reservarlo |
| `dy_led_red` | `#FF2020` | Piloto de grabación, LED de alarma |

**Regla de acentos:** un acento saturado siempre emite luz o la refleja. Nunca hay un objeto pintado de
neón que no brille. Si en un plano hay más de dos acentos distintos, uno manda y los otros son
pequeños.

## A5. Presupuestos de rendimiento (Godot 4.8 Forward+, 1920 × 1080, 60 fps)

**Equipo de referencia:** el PC del estudio. La tech-artist mide y anota el modelo de GPU la primera
vez. Objetivo: **≤ 14 ms de GPU por fotograma** en el plano de juego más cargado.

### A5.1 Polígonos (triángulos, LOD0)

| Pieza | Máximo | Nota |
|---|---|---|
| Personaje principal (cuerpo + ropa + accesorios) | **40.000** | Sin contar el pelo |
| Pelo del personaje principal | Proxy de capas ≤ **8.000** × 16–24 capas + ≤ **3.000** tarjetas de pelo de guarda | Cada capa vuelve a dibujar el proxy entero: el proxy se optimiza aparte |
| Personaje secundario | 15.000 | |
| Prop héroe (en la mano o a < 3 m) | 5.000 | |
| Prop de juego repetido (×100) | 1.500 en LOD0, 300 en LOD1 | Con LOD obligatorio |
| Prop de decorado | 500–3.000 | |
| Espacio cerrado completo (arquitectura y decorado) | 300.000 | |
| **Escena visible** | **≤ 1.000.000** | Con los LOD activos |

### A5.2 Texturas

| Pieza | Resolución | Mapas |
|---|---|---|
| Personaje principal, cuerpo | 4.096² | Albedo, normal, ORM, máscara SSS/grosor, mapas de pelo (densidad, largo, dirección, color de punta) |
| Personaje principal, ropa y accesorios | 2.048² (1 o 2 atlas) | Albedo, normal, ORM |
| Prop héroe | 2.048² | Albedo, normal, ORM |
| Props repetidos | Trim sheet compartida de 2.048² | Variación por instancia |
| Arquitectura | Materiales tileables de 2.048² + mapa de detalle de 1.024² | Más decals de suciedad (atlas de 2.048²) |
| Decals | Atlas de 2.048² | Albedo + normal + ORM |

- Compresión: **VRAM Compressed** (BPTC/BC7 en escritorio) para albedo y ORM; normales con la
  opción *normal map* (RGTC/BC5) en calidad alta. Mipmaps en todo lo 3D.
- **VRAM total ≤ 1,5 GB.**
- Fuentes: los mapas de cuerpo de personaje y los horneados se hacen en Blender; los tileables,
  decals y retoques en GIMP. Siempre se guarda la fuente editable (`.blend` / `.xcf`).

### A5.3 Luces y efectos

| Elemento | Máximo en pantalla |
|---|---|
| Luces con sombra | **4** (más la direccional si la hay) |
| Luces sin sombra | 16 |
| Volúmenes de niebla (`FogVolume`) | 8 |
| Partículas (polvo, chispas) | 2.000 en GPU |
| Pasadas de postproceso propias | 2 (una de grano + aberración + viñeta, una de gradación) |

Si una escena pasa de 14 ms, se recorta en este orden: capas de pelo (24 → 16), resolución de la
niebla volumétrica, SSIL a media resolución, luces con sombra (4 → 3), `subdiv` de VoxelGI (128 → 64).
**Nunca** se recortan antes la textura del personaje ni la legibilidad.

## A6. Shaders: catálogo base del estudio

Cada proyecto parte de estos shaders y los afina. Los escribe y mantiene el **tech-artist**. Se
guardan con nombre `dy_<nombre>.gdshader` para reutilizarlos entre juegos.

| Shader | Qué hace | Mínimo exigido |
|---|---|---|
| `dy_fur_shell` | Pelo por capas | Mapa de densidad, largo y dirección (flow map); mechones agrupados (*clumping*); suciedad y humedad que aplastan y oscurecen el pelo; brillo de borde (*sheen*) y oclusión por capa (la raíz más oscura); inercia con el movimiento del hueso |
| `dy_fur_cards` | Tarjetas de pelo de guarda en la silueta | Alpha hash, translucidez y la misma paleta que las capas |
| `dy_skin` | Piel con dispersión | `subsurface_scattering` y transmitancia con mapa de grosor; mapa de detalle de poros; capa de humedad (rugosidad baja) por máscara; suciedad en arrugas |
| `dy_eye` | Ojo húmedo | Córnea brillante (rugosidad ≤ 0,05), reflejo de la luz de ojos, oscurecimiento del borde |
| `dy_layered_grime` | Material de capas para props y decorado | Base + óxido/pintura saltada por curvatura + suciedad por altura y oclusión + humedad. Variación por instancia (`instance_shader_parameter`) |
| `dy_cloth` | Tela vieja | Sheen de fibra, mapa de detalle de trama, desgaste y deshilachado con alpha en los bordes |
| `dy_wet_surface` | Charcos y suelo mojado | Máscara de charco: rugosidad 0,05 y albedo más oscuro; ondas opcionales |
| `dy_emissive_glyph` | Letras y símbolos emisivos (neón, números) | Núcleo emisivo HDR, borde más tenue, parpadeo opcional por parámetro, sin recibir sombra |
| `dy_crt` | Pantalla CRT | Líneas de barrido, curvatura, viñeta, ruido y brillo de fósforo |
| `dy_post` | Postproceso | Grano, aberración cromática radial y viñeta de §A2.5 |

## A7. Personajes (reglas del estudio)
1. **Siempre actúan.** Idle con respiración (pecho 0,5–1,0 cm, periodo 3–4,5 s), peso desplazado a
   una pierna y al menos una variación de idle (tic, mirada, olfateo) cada 4–10 s. Nunca rígidos.
2. **Defecto físico propio.** Cada personaje tiene una cojera, un tic o una asimetría que se ve en su
   forma **y** en su movimiento.
3. **Densidad real.** Esculpido de ≥ 1 M de polígonos horneado a normales y oclusión. Retopología
   limpia con bucles en articulaciones y en la cara.
4. **Cara a cámara cercana.** Los rasgos se leen por **luz** (brillo de ojos, brillo húmedo de la
   nariz, contraluz), no por color plano.
5. **Proporciones extrañas pero creíbles:** cabeza grande, cuerpo encorvado o hundido, extremidades
   cortas o largas. Peso visible en cada pose.

## A8. Legibilidad dentro de la oscuridad
- Lo que el jugador necesita leer **emite su propia luz** o recibe una luz puesta a propósito.
- Contraste mínimo de lo legible (números, iconos de peligro) frente a su fondo inmediato en pantalla:
  **4,5 : 1** WCAG.
- La UI de pantalla puede seguir existiendo, pero el estudio prefiere la **UI diegética** (pantallas,
  neones, marcas en el mundo). La UI en pantalla, si existe, es sobria: sin placas de juguete.
- Antes de cerrar un plano, se mira en gris (sin color) y en miniatura a 320 × 180: lo legible tiene
  que seguir leyéndose.

## A9. Proceso de arte del estudio
- **Imagen objetivo antes que medidas** (L-005, L-025): cada asset con margen creativo empieza con
  una imagen (paintover, render de bloque o captura en Godot) que el director de arte aprueba.
- **Se juzga en Godot y a cámara de juego** (L-019, L-048): nada se aprueba con renders de Blender.
- **Resultado visible pronto** (L-003, L-021): la primera iteración llega a Godot aunque sea con
  materiales provisionales.
- Revisión en dos partes (L-005): primero «¿da miedo, es bello, se mueve con peso?», luego los
  números.

---

# PARTE B — BUSCAMINAS (minesweeper3d) · v2.1

> Alineada con el GDD v2.0 (§3, §4.2, §6, §7, §8, §10). Lo marcado **[v2.1]** cambia respecto a la
> v2.0 (Anexo G). Lo marcado **[→ Johannes]** es una propuesta de arte que toca diseño: vale hasta
> que el director creativo diga otra cosa. Vocabulario: **baliza** (no bandera), **carga** (no mina,
> salvo en reglas y código), **losa** = baldosa hidráulica del tablero.

## B1. La sala: «El Cuarto de Abajo» [v2.1]

### B1.1 Ficción visual (GDD §3.1, manda el GDD)
El sótano de una tienda de empeños convertido en foso de apuestas. Pequeño, cerrado y húmedo **en la
ficción**; enorme para Tento. El público está arriba y no se ve: se oye y se deduce (cuotas en los
CRT, piloto de la cámara de vigilancia, polvo que cae del techo cuando ríen).

### B1.2 Escala y dimensiones [v2.1]
**Escala ×6,67** (GDD §3.2): todo prop se modela a su tamaño real × 6,67. Tento = topo de ≈ 21 cm.

| Elemento | Medida de juego | Medida real equivalente | Nota |
|---|---|---|---|
| Tablero | 20 × 20 m, 10 × 10 losas de 2 m (huella visible 1,9 m) | Baldosa de 30 cm | Sin cambios de juego |
| Canaleta de desagüe | 1 m de ancho por lado, rejilla de hierro, escalón de 0,3 m hacia arriba | 15 cm | Infranqueable. Rejilla `dy_iron` oxidada, agua negra con brillo (`dy_wet_surface`) debajo |
| Planta interior | 22 × 22 m | 3,3 × 3,3 m | Paredes justo detrás de la canaleta |
| Techo | **16 m** | 2,4 m | Forjado con vigas. Por encima de la bombilla, casi negro |
| Bombilla | Cuelga a **8 m** del suelo (cable de 8 m), ampolla de 0,75 m | Bombilla A60 | Desnuda, sin tulipa |
| Monitores CRT | 4–5, de 2,0–2,6 m de ancho, en estantería metálica | Televisores de 14" | Pared norte |
| Compuerta de rejilla | 2 × 1,6 m a ras de suelo, pared sur, celda (fila −1, columna 4) | Rejilla de 30 × 24 cm | Barrotes con óxido, bisagras, candado abierto |
| Respiradero | 3 × 1,2 m con lamas, alto en la pared este | 45 × 18 cm | Por aquí entra L4 |

### B1.3 Fuentes de luz (las seis del GDD §3.3; aquí las cifras de partida, las afina look-dev) [v2.1]

| # | Fuente | Tipo en Godot | Color | Energía de partida | Sombra | Notas de arte |
|---|---|---|---|---|---|---|
| L1 | **Bombilla desnuda** central, a 8 m | `OmniLight3D` (rango 20 m, atenuación 1,2–1,8) + emisivo del filamento | `dy_light_tungsten` `#FFB46B` | 6–12 | **Sí** | Oscila ±0,5°, periodo ≈ 4 s (GDD). Una sola isla grande: el centro del tablero bien leído, el borde en penumbra, las esquinas en negro |
| L2 | **Foco de seguimiento** en un riel del techo junto a la cámara de vigilancia (norte) | `SpotLight3D` con `light_projector` = máscara cuadrada de bordes nítidos (el recorte) | `ms_gobo` `#D6E4FF` (≈ 7.500 K) | La necesaria para ΔL\* ≥ 20 entre la losa objetivo y su vecina | **Sí** | Ilumina a Tento desde arriba y detrás. Recorte del tamaño de una losa, desliza en 0,08 s. Con baliza: `ms_gobo_flag` `#FFC25A` |
| L3 | **Monitores CRT** de la pared norte | `SpotLight3D` ancho o `OmniLight3D`, sin sombra + `dy_crt` en las pantallas | Mezcla de `ms_crt_green` `#7DFF9E` y `ms_crt_blue` `#6FA0FF` | 1–2 | No | Relleno frío y débil. El barrido modula la luz ≤ 10 %, sin energía de niebla (§A2.4) |
| L4 | **Respiradero** de la pared este: neón de un cartel de la calle | `SpotLight3D` desde fuera, a través de las lamas, en diagonal hacia abajo | `dy_neon_magenta` `#FF2E88` ensuciado por la niebla | 3–6 | **Sí** (la 3.ª sombra) | Rayos en la niebla. Cada 40–90 s, barrido de faros (`#FFE2B8`, 1,5 s) con una segunda luz sin sombra que usa la misma máscara de lamas |
| L5 | **Números** de las losas abiertas | Emisivo + decal aditivo de su color (radio 0,8 m); luz real sin sombra (rango 1,5 m) solo en los 4 más cercanos si el presupuesto del lead lo permite | Tabla §B5.4 | Emisivo 3–5 | No | Ver §B5 |
| L6 | **Balizas** | Emisivo del piloto + decal aditivo rojo (radio 0,4 m) | `dy_led_red` `#FF2020` | Late de 25 % a 100 %, ciclo de 2 s | No | Nunca se apaga del todo (§A2.4) |

- **Trucos de cine** (§A2.3) [v2.2, T-037.2c]: **T1**, contraluz «hero», viene siempre del lado de
  L4 (preferente) o de L2, y su color es el de esa fuente: `dy_neon_magenta` `#FF2E88` rebajado por la
  niebla, o `ms_gobo` `#D6E4FF`. **T2**, luz de ojos, viene de L1 o de L2, la más cercana a la cámara.
  No iluminan la sala: no son fuentes nuevas. **Decidido en el GDD, «Decisiones T-037.8» (D1).**
  T1: ≤ 25 % de la clave en la cara de Tento con la cámara de juego (≤ 35 % con la cámara a < 2 m),
  sin sombra y con energía volumétrica de niebla 0. T2: 0,2–0,5, sin sombra y con niebla 0.
  Prueba: con L1–L6 apagadas solo quedan el borde de Tento y el punto de los ojos.
- **Sombras:** 3 luces con sombra (L1, L2, L4) de las 4 de §A5.3. La 4.ª queda de reserva.
- **Niebla:** volumétrica global baja (§A2.2) + un `FogVolume` de 0–3 m de altura más denso junto al
  suelo + uno en el haz del respiradero.
- **Negro:** las cuatro esquinas, el techo por encima de la bombilla y la parte baja de las paredes
  lejos de L1 (L\* < 8). Las losas tapadas lejos de L1 se leen por su borde y el polvo (GDD §11).
- Si F2 falla en la penumbra, se sube el rebote (VoxelGI) o la atenuación de L1, nunca luz plana.

### B1.4 Materiales y decorado [v2.1]

| Superficie | Material | Imperfección mínima |
|---|---|---|
| Paredes, mitad baja (hasta 8 m) | Azulejo de baño blanco amarillento `ms_wall_tile` `#C9C2AE` con juntas negras `dy_soot` | Azulejos saltados con el yeso a la vista, grietas, humedad que sube, cal, carteles de apuestas despegados (texto inventado) |
| Paredes, mitad alta | Ladrillo `dy_brick` con salitre `ms_saltpetre` `#BDB6A6` | Cables grapados, tubería de cobre viejo (`dy_copper_old`) que gotea, manchas de óxido |
| Techo | Forjado con vigas de hierro y bovedilla | Telarañas en tarjetas, polvo, el cable de la bombilla con empalme de cinta |
| Canaleta | Rejilla de hierro sobre canal de cemento `dy_concrete_wet` | Agua negra con reflejos de L4, lodo, una rejilla mal encajada |
| Estantería de CRT | Estantería metálica `dy_iron` con carcasas de plástico amarillento | Cinta aislante, cables colgando, una pantalla con nieve, cuotas y el plano de vigilancia en las demás (contenido → 2D y narrativa) |
| Cámara de vigilancia | Carcasa vieja en la esquina norte con piloto `dy_led_red` | Polvo, cable suelto. Es el punto de vista de «Mirar» |
| Compuerta sur | Rejilla de barrotes `dy_iron` y `dy_rust` | Óxido que gotea, barrotes doblados, marcas de roce de la vara de Tento |

Fuera: neón «SONDA», trampillas de madera, bordillo de vigas, tres tulipas, sillas y bidones de
la v2.0. Presupuesto de la sala: §A5.1 (≤ 300.000 triángulos).

## B2. Cámara (GDD §7, manda el GDD; arte valida el encuadre) [v2.1]

| Parámetro | Valor (GDD) | Nota de arte |
|---|---|---|
| Tipo | 3.ª persona sobre el hombro derecho | |
| Pivote | Nuca de Tento, ≈ 1,2 m | |
| Desplazamiento lateral | 0,45 m a la derecha | |
| Distancia | **3,2 m** al inicio, rango 2,4–4,5 m con la rueda | |
| Inclinación | **25°** al inicio, rango 10°–50° | |
| FOV vertical | 50° | |
| Seguimiento | Pelvis filtrada, no la cabeza; temblor de hombro ±0,3° (desactivable) | **Fuera el balanceo con la cojera de la v2.0** |
| Colisión | Brazo con muelle contra paredes, techo y estantería | |

- **[v2.4] Con Orox** (1,40 m, cabeza de 0,56 m), la nuca queda a ≈ 0,84 m. Propuesta de arte: pivote a
  **1,0 m** (→ ingeniería; lo valida el lead con una captura). Lo que se dice de Tento en esta sección vale
  para Orox.
- A 3,2 m y 25°, Tento ocupa **≈ 40–45 % de la altura** a 1080p. **Tento es banda H siempre**,
  aunque esté a más de 3 m de la cámara. Las losas a menos de 5 m de la cámara son banda H; hasta
  12 m, banda M.
- **Vista «Mirar»** (GDD §7.3): corte seco a la cámara de vigilancia de la esquina norte, picado de
  ≈ 60°, tablero entero. Arte define el filtro (§B7.2). Se borra el riesgo de «vista de mapa» de la
  v2.0: lo resuelve el GDD.

## B3. Tento hiperrealista (v3) [v2.1: vestuario, vara y cojera según GDD §4.2]

> **[v2.4] RESERVADO PARA MÁS ADELANTE** (orden del CEO, 2026-12-15, T-145). Tento deja de ser el
> protagonista: el protagonista es **Orox** (§B11). Esta sección y los ficheros de Tento (`tento_v3*`,
> `tento_v31*`, rig y clips) se conservan intactos para un uso futuro. No se borran ni se canibalizan
> sus mallas para Orox. Si Tento vuelve, se le aplica antes la §A3.5 (mate, contraste y nada de formas
> redonditas).

> **Para Bruno (artista-3d, A8) y Paco (artista-3d):** esta sección sustituye entera a la
> §B3 de la v2.0. No hay casco, chaleco, rodillera de chapa ni carcaj de cuero.

### B3.1 Concepto
Topo europeo realista, erguido, encorvado, sin cuello visible y con los hombros muy anchos. Un
profesional cansado en un trabajo absurdo: no es mascota ni víctima. Su historia se lee en el cuerpo:
la pierna izquierda rígida con una férula casera, la vara que usa de muleta, la etiqueta de la casa
al cuello. **Nadie puede confundirlo con un topo conocido de animación o videojuegos ni con ningún
personaje de Little Nightmares** (nada de chubasquero, sombrero ni máscara).

**Lectura por orden** (a cámara de juego y en silueta): (1) cabeza-cono con hocico rosa húmedo,
(2) vara vertical en la mano derecha, (3) tubo de lata en diagonal a la espalda con trapos rojos,
(4) pierna izquierda tiesa con la férula, (5) palas enormes giradas hacia fuera.

### B3.2 Proporciones (1,40 m en pie sin la vara; encorvado en reposo 1,30 m)

| Parte | Medida (±5 %) | Nota |
|---|---|---|
| Cabeza con hocico | 0,62 m de la nuca a la punta, ≈ 38 % de la altura | Sin cuello visible: la cabeza sale de los hombros |
| Hocico | Cono de 0,32 m, 5° hacia abajo; carne desnuda los últimos 0,12 m | Arrugas transversales, fosas nasales húmedas, **vibrisas largas (0,08–0,12 m), una rota** [v2.1, GDD] |
| Ojos | Ø 0,03 m, cuentas negras húmedas casi escondidas en el pelo | Se leen por el brillo de L1/L2. El izquierdo más cerrado. Ningún chiste con la vista |
| Orejas | Ninguna visible | |
| Postura | Columna en C, hombros 0,08 m por delante de la cadera | |
| Hombros | **Muy anchos: 0,66 m** [v2.1, GDD «hombros muy anchos»] | Más anchos que la barriga |
| Torso | 0,50 m de alto, 0,58 m de ancho en la barriga | |
| Brazos | 0,44 m del hombro a la punta de las garras | |
| Palas | 0,20 × 0,17 m, giradas 40° hacia fuera | 5 garras de 0,06 m, **una partida** [v2.1, GDD]; piel cuarteada, tierra bajo las uñas |
| Piernas | **Cadera a 0,46 m** [v2.2, T-037.2c; antes 0,40 y 0,32] (pierna de 0,43 m + 0,03 m de tobillo y pie) ; pies de 0,20 × 0,12 m, planos y anchos, nunca bulbosos | Es la cifra del esculpido v2 de Bruno, y se fija. Con 1,40 m de altura es el 33 %: el cuerpo crece hasta 1,40 m con torso y cabeza, no con más pierna (el esculpido v2 mide 1,19 m, y con 0,46 m de cadera eso es un 39 % de pierna: lectura de troll). Froude 0,5 → ≈ 1,5 m/s sin vuelo (§B3.6) |
| Cola | Muñón de 0,05 m | |

### B3.3 Pelo, piel e imperfecciones (obligatorio, se comprueba uno a uno)
- **Pelo:** terciopelo corto (8–12 mm) casi vertical que cambia de tono según la dirección del peinado.
  **[v2.2, T-037.A8c] Negro pizarra, no pardo:** `ms_fur` `#1F2024`, puntas `ms_fur_tip` `#4E5258`
  (brillo gris azulado frío en los ángulos rasantes, que es lo que da el terciopelo), barriga
  `ms_fur_belly` `#34302E` (lo único templado). Antes `#2B2528` / `#6A5F5C` / `#4A403C`: con luz
  cálida se leían como marrón de peluche. El pardo solo aparece como suciedad (`dy_grime`, tierra de
  las patas, carbón del lomo). Pelo de guarda (20–30 mm) en nuca, hombros y mejillas, con la punta
  `ms_fur_tip`.
- **Imperfecciones del GDD [v2.1]:** **calvas por roce del arnés** (bajo las correas, en el hombro
  izquierdo y el costado derecho), **cicatriz sin pelo en el muslo izquierdo** (sustituye a la calva
  de la rodilla), **pelo apelmazado por la humedad en la barriga**, **polvo de carbón en el lomo**.
- **De arte (se mantienen):** cicatriz vieja que cruza el hocico, zona rala en el codo derecho,
  tierra seca en patas (gradiente desde el suelo hasta 0,5 m), pelo aplastado bajo la férula.
- **Piel** (hocico, palas, plantas): `ms_skin` `#B87C7A`, arrugas `#7E4E4E`, SSS rojo cálido, punta
  de la nariz húmeda (rugosidad 0,15–0,25), resto 0,45–0,6. Poros, callos y piel cuarteada en las
  palmas.
- **Garras:** `ms_claw` `#B9A27E`, estrías, raíz más oscura, una partida.

### B3.4 Vestuario y accesorios [v2.1: todo nuevo, GDD §4.2]

| Pieza | Forma y material | Color | Desgaste obligatorio |
|---|---|---|---|
| **Arnés** | Bandolera de cuero de 0,05 m del hombro izquierdo a la cadera derecha + correa horizontal al pecho, unidas por una anilla de hierro a la espalda. Deja el brazo derecho libre para la vara | `ms_harness` `#3A2A1E`; hebillas `dy_iron` | Cuero cuarteado, bordes pulidos más claros, costuras de bramante abiertas, un agujero de hebilla rasgado y otro hecho a navaja. Calvas de roce bajo las correas |
| **Tubo de balizas** | Bote alargado de lata galvanizada (Ø 0,14 m, 0,55 m) colgado del arnés en diagonal a la espalda. Asoman 4 balizas: varillas y trapos rojos, **pilotos apagados** | `ms_tin` `#A3A29B` (metálico) | Abolladuras, óxido en las costuras y el fondo, restos de una etiqueta de papel inventada. Decorativo: **no se vacía** |
| **Etiqueta de la casa** | Cartón de 0,10 × 0,06 m con ojal, colgado del cuello con cordel de bramante; precinto de plomo aplastado en el nudo | Cartón `ms_tag` `#A39274`; plomo `ms_lead` `#8E9094` (metálico, rugoso) | Esquinas dobladas, mancha de humedad, código estarcido inventado (texto → narrativa, decal → 2D). Se balancea con un hueso de muelle |
| **Férula** (pierna izquierda) | Dos varillas de alambre grueso (Ø 0,02 m) a los lados, de medio muslo al tobillo, atadas con 4 tiras de trapo y vueltas de alambre fino retorcido. Una de las ataduras es un trozo de cable eléctrico con la funda rota (el detalle de tecnología remendada) | Trapo `ms_splint_rag` `#7D735F`; alambre `dy_iron`; cobre `dy_copper_old` | Trapo manchado y deshilachado, alambre oxidado, una punta de alambre doblada hacia fuera, pelo aplastado debajo |
| **Vara** (muleta y sonda) | Varilla de hierro corrugado oxidada, **1,15 m** (Ø 0,035 m), punta afilada; mango envuelto en cinta aislante y trapo entre 0,80 y 1,05 m desde la punta. **Se usa de muleta en la mano derecha** (GDD) | `dy_rust` / `dy_iron` en la punta pulida | Punta brillante por los golpes, óxido en el resto, cinta despegada a trozos, marcas de lima. Fuera la vara de madera con marcas de profundidad de la v2.0 |

**Prohibido [v2.1, GDD]:** casco, chaleco, cualquier prenda que se lea como uniforme, y colores de
juguete (saturación de cualquier pieza de Tento ≤ 25 % en HSV, salvo los trapos rojos de las
balizas, ≤ 55 %). Siguen prohibidos lámparas, linternas, gafas de cualquier tipo y bastón blanco.
Cualquier accesorio nuevo lo aprueba el CEO en revisión in-game.

### B3.5 La pierna que arrastra
- Pierna izquierda rígida (flexión máxima 15° al andar), pie girado 10° hacia dentro. **Al andar
  la arrastra: la planta roza el suelo** (GDD), despeje ≤ 0,02 m.
- Se ve en la forma (férula, cicatriz del muslo, pierna algo más delgada) y en el movimiento.

### B3.6 Animación (Yumiko; clips del GDD §10) [v2.1]

| Clip | Qué se exige |
|---|---|
| `idle` | Respiración visible en los flancos (0,6–1,0 cm). **≥ 70 % del peso en la pierna derecha**, la izquierda apenas apoyada. Vara apoyada en el suelo con la mano derecha. Olfateo cada 3–6 s. Nunca quieto |
| `idle_var_1` / `idle_var_2` | Tics del GDD: se rasca la férula con la pala; mira al foco (L2). Cada 6–12 s |
| `walk_limp` y `walk_limp_slow` | Andar cojeando rápido (el techo) y lento (stick poco inclinado). **Ritmo de muleta contralateral:** la vara y la pierna izquierda avanzan y apoyan juntas; la derecha da el paso largo. La izquierda arrastra la planta. Cadera que sube en el lado malo (+0,03–0,05 m), tronco que carga sobre la vara en el apoyo malo |
| `probe` | Levanta la vara de muleta y la clava al frente: impacto a 0,10 s, control de vuelta a 0,15 s, apoyado **solo en la pierna buena**. Solo después del toc acerca el hocico a la vara |
| `flag` (baliza) | Saca una baliza del tubo y la clava con la vara, ≈ 0,4 s |
| `victory` | Se apoya en la vara y recupera el aliento. Sin saltos ni bailes |
| `defeat` | Cae de espaldas y tose (humo y tos deseables, nunca retrasan R) |

- **Fuera `turn_in_place`** y fuera `walk_limp_fast` (GDD: sin trote ni clip de giro).
- **Velocidad [v2.1]:** la cifra la fija la **cuenta de locomoción de Kenji (T-037.5)** dentro del
  rango del GDD (techo 2,2 m/s, no menos de 1,8 m/s sin avisar a dirección creativa). Arte no da cifra.
  **Rango visual aceptable** (lo que la revisión exige, sea cual sea la cifra):
  1. Sin fase de vuelo: siempre hay un pie o la vara en el suelo.
  2. Patinaje de cada pie y de la punta de la vara ≤ 0,02 m por apoyo a la velocidad de juego.
  3. `TimeScale` entre 0,9 y 1,15 de la velocidad de autor del clip; fuera de eso se rehace el clip.
  4. Relación de paso derecho/izquierdo entre 1,4 y 2,0.
  5. Riesgo para Kenji: con cadera a 0,40 m, un andar sin vuelo se ve natural hasta ≈ 1,4–1,5 m/s
     (Froude ≈ 0,5). Para 1,8–2,2 m/s la zancada tiene que apoyarse en la vara (el cuerpo «salta»
     por encima de la muleta con la pierna buena). Arte acepta esa marcha; no acepta un trote.
- El arrastre deja una marca de polvo (→ ingeniería) y un roce (→ audio). El pelo, la férula y el
  tubo no atraviesan la malla en ningún clip.

### B3.7 Presupuesto de Tento [v2.1]
- Cuerpo 22.000 · arnés 2.000 · férula y ataduras 2.500 · tubo y 4 balizas 3.000 · etiqueta, cordel
  y precinto 500 · ojos 500 · vibrisas 500 · vara 1.000. **Total 32.000, ≤ 40.000** (§A5.1). El
  margen se reserva para correctivos.
- Pelo: proxy ≤ 8.000 × 16–24 capas + ≤ 3.000 tarjetas. Texturas: cuerpo 4.096²; arnés, férula,
  tubo, etiqueta y vara en dos atlas de 2.048².
- Esculpido ≥ 1 M (cuerpo) y ≥ 300.000 (accesorios). LOD1 de 15.000.
- **Rig:** esqueleto de `mole_v2_rig.blend` ajustado. Huesos nuevos: párpados, nariz ×2, mejillas,
  muelle de nuca y barriga, **tubo**, **etiqueta** (muelle) y **vara** (con objetivo IK para el
  apoyo en el suelo).

## B4. Losas [v2.1: baldosa hidráulica, GDD §3.1]

| Estado | Aspecto | Medidas |
|---|---|---|
| **Tapada** | **Baldosa hidráulica entera** de cemento prensado: capa de color de 0,02 m (se ve en las esquinas saltadas) sobre base gris. Dibujo geométrico original de 2–3 pigmentos gastados (`ms_tile_base`, `ms_tile_pigment_a`, `ms_tile_pigment_b`). **Las 4 centrales forman una roseta; el resto repite un motivo que cambia de orientación por cuadrante** (GDD). Grietas, esquinas saltadas, humedad, polvo de carbón. Variación por instancia (tono, suciedad, grietas) **sin rotar el motivo** (orienta al jugador) | Huella 1,9 × 1,9 m, cara a y = 0,05 m, bisel redondeado de 0,015 m |
| **Abierta** | La tapa se levanta y se retira (0,2 s, polvo; → look-dev). Queda un **cajón**: marco de angular de hierro oxidado en el borde y fondo de cemento crudo oscuro `ms_pit` `#34312C` con polvo de carbón y humedad | Fondo a y = 0,0 (sin cambios de juego) |
| **Abierta con 0** | Cajón sin glifo: «abierta y oscura» (GDD) | |
| **Abierta 1–8** | Cajón + glifo (§B5) + charco de su color en el fondo | |
| **Objetivo** | **Recorte cuadrado del foco L2** de bordes nítidos + contorno fino emisivo en la junta del mismo color (respaldo si Tento lo tapa). Desliza en 0,08 s | `ms_gobo` |
| **Objetivo con baliza / bloqueado** | El recorte y el contorno en ámbar `ms_gobo_flag`; bloqueado = destello de 0,15 s | |
| **Baliza** | Varilla de hierro corrugado de 1,0 m clavada en el centro de la tapa, trapo rojo `ms_flag` de 0,30 × 0,20 m y **piloto** `dy_led_red` (cápsula de 0,05 m) que late cada 2 s | 600 triángulos LOD0 |
| **Carga revelada** | **Lata de conserva oxidada** (Ø 0,45 × 0,55 m) en el cajón, con un **fulminante** de latón (`dy_copper_old`) atado con alambre encima y un brillo rojo apagado `ms_charge_glow` `#7A1410` (emisivo 0,5–0,8). Se lee «explosivo» de un vistazo, sin restos ni nada anatómico | 2.000 triángulos |
| **Carga detonada** | Fogonazo (1–2 fotogramas, blanco cálido), corte a negro de 0,4 s (GDD). Al volver: tapa partida y ennegrecida, lata reventada, hollín, humo gris y polvo | VFX de look-dev |
| **Baliza errónea** | Baliza con el piloto apagado + cruz de spray de plantilla `ms_hud` sobre la tapa | Decal → 2D |

- **Valor [v2.1]:** ahora la **tapada es la clara** (dibujo hidráulico) y la **abierta la oscura**
  (cajón). La diferencia se apoya en valor y en altura (bisel y canto del cajón), no en color.
- Presupuesto: tapa 1.200 / 300 (LOD1); cajón 300; trim sheet de 2.048² compartida.

## B5. Números 3D flotantes y giratorios [v2.1: cifras del GDD §6.6]

### B5.1 Forma
- **Tubo de neón sucio** con forma de dígito, dentro de un **marco fino de metal** (GDD). Cada cara:
  tubo de sección ovalada de 0,12 m (frente) × 0,05 m (fondo); en el centro, chapa-soporte de 0,02 m.
  **Grosor total 0,12 m.** Electrodos oscuros no emisivos (0,04 m) en los extremos de cada tubo y
  2–3 grapas que lo sujetan al marco: es lo que hace creíble el neón a la escala ×6,67 (13,5 cm).
- **Dos caras** espalda con espalda, cada una del derecho. Nunca en espejo.
- **Alto 0,9 m; base a 0,5 m de la losa** (centro a 0,95 m, la parte alta a la altura de la cabeza
  de Tento). Flotación ±0,04 m, periodo 3 s, desfasada por losa.
- Dígitos de una sans OFL de trazo grueso (contraformas abiertas, el 1 con pie y pico, el 7 sin
  barra), adaptada a trazo de tubo continuo. ≤ 2.000 triángulos por glifo. Los 8 en un `.glb`.

### B5.2 Material (`dy_emissive_glyph`)
Núcleo emisivo HDR 3–5, más claro en el centro del tubo. Polvo que apaga el 5–10 % del tubo en
manchas, electrodos ennegrecidos. Marco metálico `dy_iron` que sí recibe luz y sombra; el tubo no.
**Ningún parpadeo** salvo el encendido. Charco de luz por decal (§B1.3 L5).

### B5.3 Movimiento (manda el GDD)
- **Giro frenado:** ω(φ) = 45°/s + 255°/s · |sen φ|, con φ el ángulo entre la cara del glifo y la
  dirección horizontal a la cámara. ≈ 2,2 s por vuelta, ≈ 70 % del tiempo a menos de 45° de
  mirar a la cámara. **Aceptación: ≥ 65 % legible y ninguna pausa completa.**
- Fase fija por celda. Siempre el mismo sentido de giro.
- **Al aparecer:** sube desde el cajón en **0,15 s** con parpadeo de tubo que se enciende; en
  cascada, en cadena siguiendo la onda.
- **A menos de 1,5 m de la cámara:** transparente al 30 % (GDD).
- **En «Mirar»:** dejan de girar y miran a la cámara.
- **Tento atraviesa el glifo** de su losa: a menos de 0,9 m del eje, disuelve con ruido (0,25 s)
  hasta el 15 %; vuelve a más de **1,1 m** (histéresis, para que la cojera junto al borde no lo haga
  parpadear). Ida y vuelta en 0,25 s, sin girar más rápido ni parpadear. **El decal de color de la
  losa se queda al 100 %**: el número sigue en el suelo mientras Tento lo cruza. **Decidido en el GDD,
  «Decisiones T-037.8» (D2).**

### B5.4 Colores emisivos [v2.2, T-028: cambian el 1 y el 4 por daltonismo]

| Nº | HEX emisivo | Familia |
|---|---|---|
| 1 | `#2FA8FF` | Azul cielo eléctrico (argón). Antes `#3D8BFF` |
| 2 | `#1FD6A4` | Verde agua |
| 3 | `#FF4632` | Rojo |
| 4 | `#6B2DFF` | Violeta UV (luz negra). Antes `#9A6BFF` |
| 5 | `#FF9F1C` | Ámbar |
| 6 | `#FF4FC8` | Magenta |
| 7 | `#EDE6D8` | Blanco hueso |
| 8 | `#8C95A3` | Gris azulado, emisión atenuada al 70 % (`dim_energy` 1,2). **Obligatorio** |

**[v2.2] Escalera de luminosidad de los fríos: 1 claro, 6 medio, 4 oscuro.** Con la paleta anterior,
el 1 y el 4 eran el mismo color en deuteranopía (ΔE00 0,3), y 1–4, 4–6 y 1–6 caían en protanopía.
Tabla completa y método en `art/reviews/minesweeper3d/T-028-daltonismo.md`. Dos reglas:
- El 4 no se compensa con energía ni con `display_gain`. En la captura con simulación de
  deuteranopía queda ≥ 15 L\* por debajo del 1.
- El 8 conserva su atenuación. Sin ella, 6–8 cae a ΔE00 7,9 en deuteranopía.

Prueba de daltonismo (Machado 2009, **ΔE00** ≥ 10). Pares a vigilar: 2–7, 3–5, 4–6, 1–2 (tritanopía) y **[v2.1]** el 3 frente
al piloto de baliza, el 5 frente al recorte ámbar y el 6 frente al neón del respiradero. Se separan
por forma (dígito frente a punto, cuadrado o haz) y, si hace falta, por energía, nunca por tono de
familia.

## B6. Criterios de aceptación medibles [v2.1]

### B6.1 Capturas oficiales (1920 × 1080, sin HUD salvo `C01h`)

| Captura | Encuadre |
|---|---|
| `C01_gameplay` | Cámara de juego por defecto (3,2 m, 25°), Tento en el centro mirando al norte (CRT al fondo), números alrededor |
| `C01h_gameplay_hud` | La misma con el HUD |
| `C02_tento_portrait` | Cámara a 1,1 m de la cara, 3/4 frontal, a la altura de los ojos |
| `C03_tento_full` | Tento entero en 3/4, a 2,5 m, bajo la bombilla, con la vara apoyada |
| `C04_room_wide` | Plano general desde una esquina alta (solo revisión de decorado) |
| `C05_numbers_turn` | Tira de 8 fotogramas de un 2 y un 6 a 3 m durante 2,2 s (una vuelta) |
| `C06_limp_strip` | Tira de 8 fotogramas de `walk_limp` de perfil y de espaldas, cámara que sigue al cuerpo |
| `C07_defeat` | Carga detonada a cámara de juego, tras el negro |
| `C08_mirar` | Vista «Mirar» con 20+ losas abiertas y 3 balizas |

### B6.2 Criterios

| # | Criterio | Cómo se mide | Pasa si | Bloquea |
|---|---|---|---|---|
| D1 | **Oscuridad y contraste** [v2.4] | `C01`, histograma de L\* | Mediana ≤ 30; ≥ **25 %** con L\* < 12 (antes 20 %); percentil 5 ≤ 6; percentil 95 ≥ 70; percentil 99,5 ≥ 90 | Sí |
| D5 | **Mate** [v2.4] | `C01`, `C03` | Ningún reflejo especular de un no metal seco pasa de L\* 70 (§A3.5) | Sí |
| D2 | **Negro con forma** | `C01`, `C04` | Ninguna zona ≤ `0x06` mayor que el 5 % de la pantalla a menos de 6 m de Tento | Sí |
| D3 | **Fuentes motivadas** | `C01`, `C04` | Solo las seis de §B1.3; cada charco tiene fuente; se ven cálida y fría | Sí |
| D4 | **Volumétrico** | `C01`, `C04` | Se ven el halo de L1 y los rayos de L4. Sin estelas al girar a 90°/s | No |
| F1 | **Números legibles** | `C01`, `C05`, `C08` | a) Glifo ≥ 4,5 : 1 frente a su fondo. b) Vistazo de 2 s: todos bien a ≤ 10 m. c) Ninguno en espejo. d) Daltonismo §B5.4. e) En 6,6 s de vídeo (3 vueltas), cada número a ≤ 6 m legible ≥ **65 %** del tiempo y sin pausas completas. f) En `C08`, todos legibles | Sí |
| F2 | **Tapada y abierta se distinguen** | `C01`, también en la penumbra | Tapada más clara que abierta: ΔL\* ≥ 15 bajo L1 y ≥ 8 en la penumbra. Miniatura 320 × 180 en gris sin errores | Sí |
| O1 | **Objetivo** [v2.1] | `C01` y otra con Tento tapando la mitad del recorte | Losa objetivo frente a su vecina: ΔL\* ≥ 20; con baliza se distingue el ámbar; el contorno se ve aunque Tento tape el recorte | Sí |
| T1 | **Densidad de Tento** | `C02` | Pelos sueltos en la silueta, poros en el hocico, brillo húmedo en nariz y ojos, ≥ 6 imperfecciones de §B3.3–B3.4 reconocibles | Sí |
| T2 | **Pelo** | `C02`, `C03` | ΔL\* ≥ 8 entre raíz y punta; apelmazado en barriga; sheen en el borde | Sí |
| T3 | **SSS** | `C02` a contraluz | Δb\* ≥ 5 en palas y hocico | No |
| T4 | **Cojera** [v2.1] | `C06`, rig | Los 5 puntos del rango visual de §B3.6 y la pierna buena con ≥ 70 % en `idle` | Sí |
| T5 | **Idle vivo** | Vídeo de 15 s | Respiración visible, ≥ 1 tic, nada totalmente quieto | Sí |
| T6 | **Vestuario** [v2.1] | `C02`, `C03` | Ni casco ni chaleco; saturación de §B3.4; se reconocen arnés, tubo, etiqueta, férula y vara | Sí |
| M1 | **Materiales** | `C01`, `C03` | Sin rugosidad constante a < 5 m; dos baldosas vecinas nunca idénticas; ≥ 3 capas de imperfección en H y M | Sí |
| P1 | **Rendimiento** | Monitor de Godot | ≥ 60 fps a 1080p, GPU ≤ 14 ms, VRAM ≤ 1,5 GB | Sí |
| J | **Juicio DarkYneo** | Directora de arte | «Da miedo, es bello y ningún plano parece de juguete» | Sí |

## B7. HUD y vista «Mirar» [v2.1, GDD §6.5 y §7.3]

### B7.1 HUD
- Sobreimpresión de cámara de vigilancia: contador de minas arriba a la izquierda (admite «−2»),
  cronómetro mm:ss arriba a la derecha, pista de controles abajo en el centro hasta el primer sondeo.
- Tipografía monoespaciada de código de tiempo (OFL), `ms_hud` `#D8D2C4`, sin paneles ni contornos;
  sombra de 1 px negra al 50 % para el contraste de §A8. Pequeño: altura de cifra ≈ 2,2 % de la
  pantalla. Sin grano ni aberración encima (§A2.5).
- Los CRT de la pared muestran cuotas, «PAGA», el plano de vigilancia y nieve (contenido → 2D y
  narrativa). Ya no son el marcador.

### B7.2 Filtro de «Mirar» (`dy_crt` a pantalla completa)
Líneas de barrido (opacidad 10–15 %), grano más fuerte que en juego (0,08), aberración ≤ 2 px en los
bordes, viñeta 0,45, piloto «REC» `dy_led_red` y código de tiempo en `ms_hud`. **Los glifos y las
balizas conservan ≥ 80 % de su saturación**: el color por número tiene que seguir sirviendo. Corte
seco de entrada y de salida.

## B8. Paleta del proyecto (tokens `ms_*`) [v2.1]

| Token | HEX | Uso |
|---|---|---|
| `ms_fur` · `ms_fur_tip` · `ms_fur_belly` | `#1F2024` · `#4E5258` · `#34302E` | Pelo de Tento: negro pizarra [v2.2, T-037.A8c; antes `#2B2528` · `#6A5F5C` · `#4A403C`] |
| `ms_skin` · `ms_claw` · `ms_eye` | `#B87C7A` · `#B9A27E` · `#050505` | Piel, garras, ojos |
| `ms_harness` | `#3A2A1E` | Cuero del arnés [v2.1] |
| `ms_tin` | `#A3A29B` | Lata galvanizada del tubo (metálico) [v2.1] |
| `ms_tag` · `ms_lead` | `#A39274` · `#8E9094` | Etiqueta de cartón, precinto de plomo [v2.1] |
| `ms_splint_rag` | `#7D735F` | Trapos de la férula [v2.1] |
| `ms_flag` | `#8E2A22` | Trapo rojo de las balizas |
| `ms_tile_base` · `ms_tile_pigment_a` · `ms_tile_pigment_b` | `#B8AE9C` · `#7A4A3A` · `#5E6A66` | Baldosa hidráulica (tapada) [v2.1] |
| `ms_pit` | `#34312C` | Fondo del cajón de la losa abierta [v2.1] |
| `ms_wall_tile` · `ms_saltpetre` | `#C9C2AE` · `#BDB6A6` | Azulejo de pared, salitre [v2.1] |
| `ms_gobo` · `ms_gobo_flag` | `#D6E4FF` · `#FFC25A` | Recorte del foco: objetivo / con baliza [v2.1] |
| `ms_crt_green` · `ms_crt_blue` | `#7DFF9E` · `#6FA0FF` | Luz y fósforo de los CRT [v2.1] |
| `ms_charge_glow` | `#7A1410` | Brillo rojo apagado de la carga revelada [v2.1] |
| `ms_hud` | `#D8D2C4` | HUD, código de tiempo, cruz de baliza errónea [v2.1] |
| Números 1–8 | §B5.4 | Solo números |
| `ms_orox_cloth` · `ms_orox_knit` · `ms_orox_rubber` | `#26272C` · `#2B2B30` · `#1F2023` | Orox: lona del traje, punto de la capucha (el negro más claro) y goma (el más oscuro) [v2.4] |
| `ms_orox_tape` · `ms_orox_thread` | `#303036` · `#4A4A50` | Orox: cinta y vendas; hilo de costuras y desgaste gris de las aristas [v2.4] |
| `ms_orox_eye` · `ms_orox_eye_edge` | `#2364FF` · `#0B2A7A` | Ojos de Orox, emisivos, y acento de luz de los módulos de chipeo. ΔE00 ≥ 10 frente a los números 1 y 4 [v2.4] |

**Derogados [v2.1]:** `ms_helmet`, `ms_reflect`, `ms_vest`, `ms_target`, `ms_target_flag`,
`ms_tile_open` (pasa a `ms_tile_base`). El resto usa los `dy_*` de §A4.

## B9. Convenciones técnicas [v2.1]
- Siguen las del anexo §10 (1 u = 1 m, glb con +Y arriba, transformaciones aplicadas, `snake_case`).
- Materiales por función (`ms_tento_body`, `ms_hydraulic_tile`). Texturas `_albedo`, `_normal`,
  `_orm`, más `_thickness` y `_fur_*` en el personaje.
- Personaje: glb con esqueleto, sin capas de pelo (proxy aparte `tento_fur_proxy`).
- Ficheros: `art/source/3d/characters/tento_v3*.blend`, `art/source/3d/props/hydraulic_tile.blend`
  (tapa y cajón), `number_glyphs.blend`, `beacon.blend`, `percussion_charge.blend`,
  `art/source/3d/environment/cellar_room.blend` (sala, canaleta, compuerta, estantería de CRT, cámara
  de vigilancia, respiradero, bombilla y riel del foco). Fuera `trapdoor`, `mine_device` y `flag_rag`.

## B9b. Convención de ángulos [v2.5, T-510; L-353, T-490, T-507; mástil T-514]
Manda sobre todo plan, spec y brief. Todo ángulo dice nodo, eje, signo, sentido visual y referencia.

**Regla de escritura:** «X° desde la vertical (Y° desde el suelo)», con Y = 90 − X. Un ángulo de vara sin esa pareja es un error. Escribir junto al signo correcto el signo prohibido cuando exista (L-353).

**Hechos fijados.** La malla de Tento mira a −Z (`Model` girado 180°). En `rotation.x` del visual, **X− inclina hacia delante y X+ hacia atrás** (torso, hocico). Acelerar = X−; frenar = X+. Anticipación del lanzamiento = +`lean_back`; retroceso = −`lean_forward`. Valor y signo se leen en el fuente, no en el plan.

| Magnitud | Nodo | Eje | Signo (+ / −) | Referencia | Fuente |
|---|---|---|---|---|---|
| Inclinación por aceleración (±8°) | visual de Tento | `rotation.x` | + frenar, torso atrás y hocico arriba / − acelerar, torso delante y hocico abajo | rotación local, reposo 0° | `mole.gd:1108`, `:1091` |
| Anticipación del lanzamiento (`flag_throw_lean_back_deg` 9°) | visual de Tento | `rotation.x` | + (se echa atrás) | rotación local | `mole.gd:1081` |
| Retroceso del lanzamiento (`flag_throw_lean_forward_deg` 7°) | visual de Tento | `rotation.x` | − (cae hacia delante) | rotación local | `mole.gd:1088` |
| Tope del total (14°) | visual de Tento | `rotation.x` | módulo, ambos signos | rotación local | `mole.gd:41`, `:1091` |
| Vara `probe_stick_deg` 43° | hueso `stick` | eje Y local (base→punta) | grados sin signo; la punta cae hacia fuera (−X) | **vertical** (47° desde el suelo) | `tento_v31_A14_gestures.py:56`, `:469` |
| Vara `flag_stick_deg` 26° | hueso `stick` | eje Y local | idem | **vertical** (64° desde el suelo) | `tento_v31_A14_gestures.py:154`, `:469` |
| Vara `flag_clip_stick_deg` 5° | hueso `stick` | eje Y local | idem | **vertical** (85° desde el suelo) | `tento_v31_A14_gestures.py:1318` |
| Mástil plantado en reposo (`mole.flag_throw_rest_tilt_deg` 2°) [T-514] | instancia de `FlagMasts` (`set_pose`) | eje horizontal `UP × dir_tiro` | módulo 2°; la punta cae **hacia Tento** (lado de procedencia); **prohibido** hacia el lado del tiro (lejos de Tento). Vibración ±12° (`flag_throw_wobble_deg`) alrededor de este reposo | **vertical** (88° desde el suelo) | T-003:204; `flag_throw_math.gd:69`, `mole.gd:1164` (corregido en T-520: tilt>0 = punta hacia Tento) |
| Tapa de `can_0417` (`can_lid_open_deg` −6°) | `can_0417_lid` | `rotation.x` | − abre más; + cierra (**prohibido** en el gesto) | **delta** sobre la pose base 96,9° (cerrar del todo = +97°) | `tento_can_scene.gd:43`, `:238` |
| Tilt de la lata E6 (−4°) | `Can0417` | `rotation.x` | − baja el lado −Z; la lata se aleja de Tento hacia el fondo; + sería hacia Tento | rotación local | T-490 Resultado T-499 |
| Balanceos (gancho ±4°, bombilla, vara lanzada ±12°) | nodo propio | `rotation.z` | péndulo simétrico, sin signo propio | reposo 0° | T-003, T-490 §2 |
| Cámara `pitch_min/max_deg` 10/50, `defeat_cam_pitch_deg` 38 | rig de cámara | pitch | más grados = más cenital | **suelo** (elevación) | T-003:701, :729 |
| Giro en planta (yaw) | visual | `rotation.y = −deg_to_rad(ángulo)` | ángulo horario desde el norte | norte del tablero | T-003:1264, :1463 |

Reglas de uso: (1) las varas se miden **desde la vertical** porque así lo hace el script del juego, que es la referencia (T-507); los valores no se convierten. (2) La elevación de cámara y el pitch se miden **desde el suelo**; no son varas. (3) Los planes que escriben «desde el suelo» (A14, A14ee) lo hacen como pareja explícita con su equivalente desde la vertical, nunca solos. (4) Delta y absoluto no se mezclan: la tapa es delta −6° sobre 96,9°. (5) Un signo se verifica en el fuente o midiendo en Godot antes de cerrar el plan. (6) **Mástil plantado [T-514]:** una sola cifra, 2° desde la vertical (88° desde el suelo), clave `mole.flag_throw_rest_tilt_deg`. `flag_mast.tilt_deg` (0,0) es obsoleta: ningún script la lee. Los 6° de A14dd y los 0–3° / 87–90° de A14kk y A14ee quedan superados. `flag_stick_deg` 26° y `flag_clip_stick_deg` 5° son la vara/antebrazo, no el mástil. Excepción de sentido: en el gesto v5 de respaldo (`flag_throw_enabled = false`) Tento está pegado al mástil y la punta cae hacia fuera (−X), nunca hacia el cuerpo. Nota de signo: `planted_basis` gira +θ sobre `UP × dir`, lo que lleva la punta hacia `dir` (lejos de Tento); hasta que ingeniería lo invierta, el juego difiere de esta tabla en el sentido, no en el módulo.

## B10. Tarjetas y títulos [v2.3, T-049b; Carla Banks]

Para el paquete de cine `design/narrative/minesweeper3d/T-049-cine.md` (§0 y §1). Identidad: Tarantino
(tarjeta blanca, corte seco, estructura fuera de orden) + cyberpunk sucio de CRT. Nada de fuentes de
película. **Fredoka (`game/assets/ui/fonts/Fredoka.ttf`) es del HUD v1, redondeada y de juguete: no se
usa aquí ni en el HUD v2.1.** El repo aún no tiene la fuente monoespaciada del HUD; la de CRT de abajo
sirve también como candidata (decide Miriam/ingeniería).

### B10.1 Fuentes (todas OFL 1.1; licencia leída en `google/fonts` METADATA.pb, 2026-12-14; no descargadas)

| Rol | Fuente | Autor | Enlace | Licencia |
|---|---|---|---|---|
| **Principal** (capítulo, tampón) | **Big Shoulders Stencil**, pesos 800–900 (variable, `wght` 100–900) | Patric King (Chicago Park District / Typeco) | https://fonts.google.com/specimen/Big+Shoulders+Stencil · fuente: https://github.com/xotypeco/big_shoulders | SIL OFL 1.1 |
| **Apoyo A** (CRT, fecha, cifras) | **VT323**, Regular | Peter Hull | https://fonts.google.com/specimen/VT323 · https://github.com/google/fonts/tree/main/ofl/vt323 | SIL OFL 1.1 |
| **Apoyo B** (voz del Contable) | **Reenie Beanie**, Regular | James Grieshaber (Typeco) | https://fonts.google.com/specimen/Reenie+Beanie · https://github.com/google/fonts/tree/main/ofl/reeniebeanie | SIL OFL 1.1 |

Por qué: Big Shoulders Stencil es condensada, pesada y con puentes de plantilla, como el rótulo de
una plancha de almacén o de un cartel de obra. Grita sin ser alegre. VT323 es terminal de fósforo
real. Reenie Beanie es lápiz de contable con prisa, nada de «letra bonita». Uso del OFL: se puede
incrustar en el juego y modificar; no se vende suelta. Guardar `OFL.txt` junto a cada `.ttf` en
`game/assets/ui/fonts/`. Suplentes si alguna falla: Stardos Stencil (OFL), Share Tech Mono (OFL),
Nanum Pen Script (OFL).

### B10.2 Reglas de cada tarjeta

| Tarjeta | Fuente | Tamaño (alto de mayúscula, % de pantalla) | Tracking | Color | Soporte |
|---|---|---|---|---|---|
| **Capítulo, línea 1** (`CAPÍTULO 3`) | Big Shoulders Stencil 700 | 3,0 % | +220 (0,22 em) | `ms_hud` `#D8D2C4` al 85 % | Negro `dy_void` `#07080A` o CRT |
| **Capítulo, línea 2** (subtítulo) | Big Shoulders Stencil 900 | 9,0 % (máx. 22 caracteres en una línea, ancho ≤ 70 % de pantalla) | +180 (0,18 em); interlínea 1,0 | `ms_hud` `#D8D2C4` | ídem |
| **Casa** (derrota/victoria): sello | Big Shoulders Stencil 900 | 12 % | +90 | **`ms_stamp` `#A8352A`** (nuevo: óxido rojo; `ms_flag` `#8E2A22` queda demasiado hundido sobre negro, ≈ 2,3:1; este da ≈ 3,2:1, válido para texto grande) | Negro. Giro 1–2° (alternar signo), borde de tinta fallida |
| **Voz del Contable** | Reenie Beanie | 4,2 % (la «x» ≈ 2,0 %) | 0, minúsculas | `ms_hud` al 80 %, sin sombra | Reverso de la etiqueta y última línea de cada tarjeta final; nunca solo en pantalla |
| **Rótulo CRT** (plano en monitor) | Big Shoulders Stencil 800 (título) + VT323 (dato) | Título 7 %, VT323 3,2 % del ancho de la pantalla física | +120 / 0 | `ms_crt_green` `#7DFF9E` (principal) o `ms_crt_blue` `#6FA0FF` (alerta); nunca los dos a la vez | Dentro del monitor |
| **UNA HORA ANTES** / rebobinado | Big Shoulders Stencil 900 + VT323 «−01:00:00» debajo | 8 % / 3 % | +200 / +40 | `ms_hud`; VT323 en `ms_crt_green` | Negro |

Acabado común del estarcido (la imperfección obligatoria de §A3.2 también vale en pantalla): máscara
de grano de tinta (ruido 0,5–1 px, 6–10 % de agujeros), borde comido por humedad en 2–3 px
irregulares, un puente de plantilla roto por tarjeta, desplazamiento de registro de 1 px entre las
dos líneas. Sin sombra proyectada, sin contorno, sin brillo en el blanco. Sobre negro: grano de película
≤ 0,04, viñeta 0,3. Sobre CRT: barrido 10–15 %, aberración ≤ 2 px, parpadeo de fósforo ≤ 5 %, sin
emisión HDR (el texto no debe iluminar la niebla).

### B10.3 Tiempos

| Tarjeta | Entrada | Duración | Salida |
|---|---|---|---|
| Capítulo de ronda | **Corte seco**, el texto entero en un fotograma | **1,2 s**, no bloquea el juego (narrativa §5) | Corte seco |
| Tarjetas a negro de la apertura (incl. UNA HORA ANTES) | Corte seco | **3,0 s mínimo**, 4,0 s la más larga; audio corta con la imagen | Corte seco al plano siguiente |
| Sello de la casa | **Golpe**: aparece en un fotograma a escala 108 %, vuelve a 100 % en 2 fotogramas (60 fps), con el impacto de audio en ese fotograma | 2,5 s | Corte a negro (derrota: fundido a negro permitido, GDD §6.4) |
| Línea del Contable | **Tipo máquina**: 1 carácter cada 45 ms (≈ 22 cps), sin cursor, con 0,4 s de espera tras la tarjeta | Hasta 1,5 s tras acabar de escribirse (total ≤ 3,5 s en tarjetas finales) | Corte seco con la tarjeta |
| Rótulo CRT | **Tipo máquina** en VT323 a 1 carácter cada 30 ms; el título de Big Shoulders entra de golpe con un fotograma de nieve | 1,2 s (ronda) o lo que dure el plano (cine) | Corte seco; la pantalla vuelve a nieve |

Regla: dos entradas por tarjeta como máximo (título de golpe + línea a máquina). Nunca fundidos,
deslizamientos ni escalados lentos. Siempre cabe en la duración de narrativa; si la frase no cabe, se
acorta el texto, no el tiempo.

### B10.4 Maquetas (pantalla 1920 × 1080; centro = 960, 540)

**M1 · Capítulo de ronda, sobre negro (1,2 s, corte seco)**
```
+--------------------------------------------------------------+
|                         (negro dy_void)                      |
|                                                              |
|                                                              |
|               C A P I T U L O   3                            |  linea 1: 3 %, +220, hueso 85 %, centrada en x
|                                                              |  (alto de mayuscula 32 px, y = 460)
|        E L   L O T E   0 4 1 7                               |  linea 2: 9 %, +180, hueso, y = 520-620
|                                                              |
|                                                              |
+--------------------------------------------------------------+
```
Ambas líneas centradas, separación entre líneas 28 px. Línea de 4 px `ms_hud` al 40 % bajo el bloque, ancho
= 30 % de la línea 2, desplazada 12 px a la izquierda del centro (regla de plancha, rota a la derecha).
Grano y viñeta de §B10.2. Sin música nueva: la tarjeta corta el ambiente 0,1 s.

**M2 · Sello de la casa + voz del Contable, derrota (sobre negro, 2,5 s + línea)**
```
+--------------------------------------------------------------+
|                                                              |
|                 ______________________________               |
|                |  P A G A   L A   D E U D A   |  -1,5 grados  |  Big Shoulders 900, 12 %, ms_stamp #A8352A
|                |______________________________|              |  marco de tampon 6 px, borde de tinta fallida
|                                                              |
|                                                              |
|        no pasa nada. manana hay otro lote.                   |  Reenie Beanie, 4,2 %, hueso 80 %, y = 880
+--------------------------------------------------------------+
```
El sello es el bloque a 38 % de altura, centrado, giro −1,5° (victoria: +1°). La línea del Contable se
escribe a máquina tras 0,4 s, alineada a la izquierda en x = 480, minúsculas, sin punto final
decorativo. Tono de la narrativa: humor negro, sin referencia a muerte (regla +12).

**M3 · Rótulo sobre CRT (plano de pared, 1,2 s)**
```
   marco del monitor (plastico sucio, ms_tin)
  +----------------------------------------+
  | [REC]                      CAM 2  03:12 |  VT323, 3,2 %, ms_crt_green; REC en dy_led_red
  |                                        |
  |        C A P I T U L O   3             |  Big Shoulders 800, ms_crt_green, +120
  |       EL LOTE 0417                     |  titulo 7 %, barrido 12 %, aberracion 2 px
  |                                        |
  | > cuota: 40 / 52 / 60_                 |  VT323, tipo maquina, 30 ms/car, sin cursor al acabar
  +----------------------------------------+
```
El texto es parte del contenido del monitor (textura dinámica; si es fija, usar plano repetido, ver
riesgos de narrativa §7.3). La luz que el CRT arroja sobre la sala sigue siendo L3 (energía 1–2), el
texto no la sube.

### B10.5 Criterios de aceptación (revisión in-game del CEO)
- [ ] Solo las tres fuentes de §B10.1, con su `OFL.txt` junto al `.ttf` y enlace en `game/assets/ui/fonts/README`.
- [ ] Leer cada tarjeta a 1,2 s en una captura a 1920 × 1080 sin HUD y a 1280 × 720: contraste ≥ 3:1 en texto grande, ≥ 4,5:1 en VT323.
- [ ] Ningún color fuera de `ms_hud`, `ms_stamp`, `ms_crt_green`, `ms_crt_blue`, `dy_led_red`.
- [ ] Ningún fundido, salvo el de derrota; el sello golpea en el fotograma del audio.
- [ ] Se nota grano, borde comido y un puente roto: no vector limpio.
- [ ] Reenie Beanie solo en voz del Contable; nunca en menús ni HUD.

## B11. Orox, el protagonista [v2.4, T-145.1; Carla Banks]

> **v3 (T-209, CEO 2026-12-16; Johannes):** `art/briefs/orox/T-209-orox-v3.md` manda sobre esta sección en forma, materiales y ojos. Para Orox quedan anuladas varias reglas:
> - la «cabeza de bloque facetado», el torso en trapecio y los pliegues de cuña
> - el ojo «azul entero emisivo sin blanco, pupila ni iris», que pasa a ser una esfera incrustada con córnea y neón
> - las reglas de forma 9–12 de §A3.5 y el suelo de sRGB 30 de §A3.1, que baja a 22
> - la cabeza «con planos y aristas» de §A3.4
>
> El concepto, la escala, los sockets y los módulos siguen como abajo. El tic es del ojo izquierdo, cada 4–11 s (T-191), no del derecho.

**Detalle completo:** `art/briefs/minesweeper3d/T-145.1-orox.md`. Este resumen manda sobre los briefs de
módulos; el brief manda en las cifras de detalle.

- **Qué es.** Un pequeñajo chibi de 1,40 m de juego (2,5 cabezas, cadera a 0,42 m), vestido entero de negro mate,
  con la cabeza cubierta por una capucha y una máscara de tela. Solo se le ven los ojos: **azul entero emisivo**
  (`ms_orox_eye`), sin blanco, pupila ni iris. Es la única fuente de color del personaje.
- **Forma.** Chibi por proporción, nunca por volumen (§A3.5): cabeza de bloque facetado, torso en trapecio,
  pliegues de cuña y costuras en escalón.
- **Valor.** Tres negros (goma, lona y punto, del más oscuro al más claro) más el desgaste gris de las aristas.
  Sobre la baldosa tapada da ΔL\* ≥ 35.
- **Defecto.** Hombro izquierdo bajo con desgarro cosido, y el ojo derecho falla cada 8–15 s.
- **Presupuesto.** Base de 28.000 triángulos y 12.000 de reserva para los módulos (≤ 40.000 en total, §A5.1). No
  lleva pelo ni SSS.

### B11.1 Sockets de chipeo (módulos que se ganan con los puzzles)

| Socket | Hueso padre | Envolvente máxima | Triángulos |
|---|---|---|---|
| `socket_back` | `chest` | 0,30 × 0,36 × 0,22 m | 3.000 |
| `socket_forearm_L` · `socket_forearm_R` | `forearm_L` · `forearm_R` | 0,14 × 0,07 × 0,05 m | 2.000 cada uno |
| `socket_temple_R` | `head` | 0,08 × 0,06 × 0,04 m (nunca tapa los ojos) | 1.500 |
| `socket_belt_L` | `hips` | 0,12 × 0,10 × 0,07 m | 2.000 |
| `socket_shin_L` | `shin_L` | 0,07 × 0,12 × 0,04 m | 1.500 |

**Regla de encaje (resumen):**
- Cada socket es un hueso sin deformación de 0,05 m, con la cabeza sobre la superficie vestida, +Y por la normal
  saliente y +Z hacia el «arriba» del módulo.
- El módulo se modela con el origen en su cara de contacto (plano Y = 0), crece hacia +Y y va en un glb propio
  (`game/assets/models/characters/orox_modules/`).
- En Godot se cuelga de un `BoneAttachment3D` vía `AttachModule.attach()`, que aplica la **única** corrección de ejes
  (+90° en X, por código). Ni el hueso ni el glb del módulo llevan corrección (T-153). No se pesa al cuerpo.
- Nombres: `socket_<zona>[_L|_R]`, minúsculas y sufijo de lado en mayúscula, como los huesos del rig (T-153).
- Su huella cubre el **puerto vacío** de esa zona (una placa achaflanada, apagada y cosida al traje).
- Lleva un solo acento de luz en `ms_orox_eye`, de ≤ 6 cm². Los ojos siguen mandando: la suma de los acentos de
  todos los módulos es ≤ 2 × la superficie de los ojos.
- Sigue la §A3.5 (mate y nada redondito).

---

# ANEXO G — Parte B v2.0 (DEROGADA por la v2.1; solo historial)

> Las referencias §B… de este anexo son a la v2.0. No se produce nada con ellas.

## B1. La sala

### B1.1 Ficción visual [PROPUESTA, pendiente GDD v2]
**«El Sótano de Sondeo».** Un sótano de servicio enorme, sellado, debajo de un viejo local de
reparación de electrónica. El suelo original es de **baldosa hidráulica clara**; alguien lo tapó con
**trampillas de tablones** y enterró minas debajo de algunas. Tento, un topo obrero, tiene que
destapar el suelo trampilla a trampilla. Arriba, en la pared norte, un banco de **monitores CRT**
remendados muestra el marcador. En una esquina, el **neón roto** de una marca inventada («SONDA»,
dos letras fundidas) zumba y parpadea.

Por qué funciona: justifica cada fuente de luz, justifica que lo destapado sea más claro que lo
tapado (legibilidad F2) y mete el acento cyberpunk de forma natural.

### B1.2 Dimensiones (escala: Tento pequeño en un espacio enorme)

| Elemento | Medida | Nota |
|---|---|---|
| Tablero | 20 × 20 m (10 × 10 losas de 2 m) | Sin cambios de juego |
| Margen hasta la pared | 3–4 m por lado | Sitio para la cámara y para el decorado |
| Planta de la sala | ≈ 27 × 27 m | Cerrada por los cuatro lados |
| Techo | **7 m** (5 veces Tento) | Vigas de hormigón, tuberías y cables colgando a 5–6 m |
| Puerta | Una sola, de chapa, en el muro sur, detrás de la celda de salida, **cerrada** | El jugador entra por ella en la intro |
| Escala del mobiliario | Humana (una persona de 1,80 m sería 1,3 veces Tento) | Sillas, estanterías y monitores a escala humana: Tento es pequeño en un mundo de adultos |

### B1.3 Fuentes de luz motivadas

| # | Fuente | Tipo en Godot | Color | Energía de partida | Sombra | Función |
|---|---|---|---|---|---|---|
| L1 | **Tres bombillas colgantes** con tulipa de chapa, en fila norte-sur sobre el tablero (a 5,5 m de altura, en x = 0, z = −6, 0, +6) | `SpotLight3D` (ángulo 55°, atenuación 1,5) + una pequeña `OmniLight3D` sin sombra en la tulipa | `dy_light_tungsten` `#FFB46B` | 6–10 (spot) | **Sí** (las 3) | Clave. Tres charcos de luz sobre el tablero con penumbra entre ellos. La central oscila ±3°, periodo 6 s |
| L2 | **Banco de 4–6 CRT** en la pared norte, a 2–3 m de altura | `OmniLight3D` o `SpotLight3D` ancho, sin sombra + emisivo de pantalla | `dy_light_crt` `#7FE8E0` | 1,5–3 | No | Contra fría para Tento cuando mira al norte; tiñe el hormigón de la pared |
| L3 | **Neón roto** «SONDA» en la esquina noreste | `OmniLight3D` sin sombra + emisivo | `dy_neon_magenta` `#FF2E88` | 1–2, parpadeo irregular (2 letras fallan) | No (`volumetric_fog_energy` 0) | Acento cyberpunk y rebote magenta en el suelo mojado |
| L4 | **Rejilla de ventilación** alta en el muro oeste, con luz de luna | `SpotLight3D` estrecho desde fuera, en diagonal | `dy_light_moon` `#7E9CC8` | 3–5 | Sí (la 4.ª sombra) | Haces volumétricos sobre el borde oeste del tablero. Frío contra la clave cálida |
| T1 | Contraluz «hero» (truco de §A2.3) [v2.2: antes L5 y `#9FD4E0`, derogado] | `OmniLight3D` sin sombra, capa «hero», niebla 0, del lado de L4 o L2 | Magenta de L4 rebajado por la niebla o `ms_gobo` `#D6E4FF` | ≤ 25 % de la clave en su cara (≤ 35 % a < 2 m) | No | Contraluz continuo para separar el pelo oscuro del fondo. GDD, «Decisiones T-037.8» |
| T2 | Luz de ojos (truco de §A2.3) [v2.2: antes L6] | `OmniLight3D` mínima, capa «eyes» | `#FFFFFF` | 0,2–0,5 | No | Brillo húmedo de los ojos |

- **Las cuatro esquinas de la sala quedan en negro** (L\* < 8). Las paredes se ven por el borde de luz
  de L1 y el rebote de L2/L3.
- **Suelo de fuera del tablero:** hormigón con charcos (`dy_wet_surface`) donde caen L3 y L4. Los
  reflejos de neón en los charcos son el principal acento de color.
- La luz del tablero no puede bajar tanto que falle F1 o F2 (§B6). Si en las zonas entre charcos de
  L1 una tapada y una abierta no se distinguen, se sube la luz de rebote (VoxelGI) o la apertura del
  spot, nunca se añade luz plana.

### B1.4 Materiales y decorado de la sala

| Superficie | Material | Imperfección mínima |
|---|---|---|
| Muros | Ladrillo `dy_brick` en la mitad inferior + hormigón `dy_concrete` encalado arriba | Humedad que sube del suelo (0–1,2 m), salitre, grafiti en plantilla (números de inventario, flechas de cuadrilla: texto inventado), cables grapados |
| Suelo exterior al tablero | Hormigón `dy_concrete` con baldosa hidráulica rota en zonas | Charcos, grietas, polvo acumulado en las esquinas, huellas de topo |
| Techo | Bóveda de hormigón con vigas, tuberías de cobre viejo y manguera de cables | Goteos, telarañas en tarjetas, una tubería que gotea (partícula + sonido → audio) |
| Banco de CRT | Carcasas de plástico amarillento, cinta aislante, cables | Pantallas con `dy_crt`; una apagada y una con imagen corrupta |
| Mobiliario | Estantería metálica con cajas, una silla volcada, un carro de herramientas, bidones | Todo a escala humana, en la penumbra del margen |
| Bordillo del tablero | Marco de vigas de madera `dy_wood_rot` con escuadras de hierro oxidado | Sustituye al bordillo de nogal barnizado |

Presupuesto de la sala: §A5.1 (≤ 300.000 triángulos con todo el decorado).

## B2. Cámara (la monta ingeniería, la valida arte)

**Tercera persona muy cercana, por encima del hombro.**

| Parámetro | Valor | Nota |
|---|---|---|
| Distancia al personaje | **2,6 m** por defecto (rango 2,0–3,5 con la rueda) | Medida desde el pivote |
| Pivote | Nuca de Tento, a 1,15 m del suelo | |
| Desplazamiento lateral | 0,35 m a la derecha (por encima del hombro derecho) | Deja ver la losa de delante y el número |
| Inclinación | −22° (rango −12° a −40°) | Más picado deja ver más tablero, menos picado es más cine |
| FOV vertical | 50° | Teleobjetivo moderado: comprime y da escala |
| Colisión | Con muros y techo; se acerca, nunca atraviesa | |
| Retraso de seguimiento | 0,15–0,25 s | La cámara pesa, no va pegada |
| Balanceo | Pequeño balanceo con la cojera de Tento (±0,5°) | Opcional; se quita si marea |

Consecuencia: a 1080p, Tento ocupa **≈ 40–55 % de la altura de la pantalla**. Todo su cuerpo es banda
H. Las losas a menos de 3 m son banda H; hasta 10 m, banda M; el resto se pierde en la oscuridad y la
niebla. Así queda resuelto el «sandbox»: el jugador nunca ve el tablero entero desde arriba.

**Ayuda de lectura del tablero** [PROPUESTA, pendiente GDD v2]: como ya no se ve todo, se propone
una vista de «mapa» en uno de los CRT de la pared (o una tecla que sube la cámara a −55° y 6 m
durante 2 s). Lo decide diseño.

## B3. Tento hiperrealista (v3)

### B3.1 Concepto
Topo obrero, viejo y cansado, que sigue trabajando con una pierna mala. Bonachón pero gastado:
el pelo apelmazado de tierra, el chaleco remendado, una rodillera hecha con chapa y cables. Ya no es
un juguete: es un animal creíble con cuerpo de hombrecillo, a medio camino entre topo real y
personaje de cuento oscuro. **Nadie puede confundirlo con un topo conocido de animación ni de
videojuegos.**

Lo que se conserva de la v2 (identidad del personaje): cabeza-cono con hocico rosa, palas enormes
giradas hacia fuera, casco detrás de la frente, chaleco, carcaj con banderas a la espalda, vara de
sondeo, altura de 1,40 m.
Lo que cambia: todo el acabado, los ojos (de crema con pupila a cuentas negras húmedas), las
proporciones (más encorvado y con la cabeza más grande), el color de la ropa y la cojera.

### B3.2 Proporciones (altura en pie sin la vara 1,40 m; encorvado en reposo 1,30 m)

| Parte | Medida (±5 %) | Nota |
|---|---|---|
| Cabeza con hocico | 0,62 m de largo (de la nuca a la punta de la nariz), **≈ 38 % de la altura** | Cabeza grande y pesada que tira del cuello hacia delante |
| Hocico | Cono de 0,32 m, inclinado 5° hacia abajo en reposo | Carne rosada y desnuda los últimos 0,12 m, con arrugas transversales, dos fosas nasales húmedas y brillantes y pelillos táctiles (vibrisas) cortos alrededor |
| Ojos | **Ø 0,03 m**, cuentas negras húmedas, medio ocultas en el pelo | Se leen por el brillo especular (luz de ojos L6), no por el color. Un poco asimétricos: el izquierdo más cerrado |
| Orejas | Ninguna visible; un pliegue de piel bajo el pelo | Como el topo real |
| Postura | Columna en C, hombros 0,08 m por delante de la cadera, cabeza adelantada | Encorvado de trabajador viejo |
| Torso | 0,52 m de alto, 0,60 m de ancho en la barriga | Pera con barriga caída |
| Brazos | 0,44 m del hombro a la punta de las garras | Gruesos y cortos |
| Palas | 0,20 × 0,17 m, giradas 40° hacia fuera de forma permanente | 5 garras largas (0,06 m), amarillentas, con la punta rota en dos de ellas; palma rosa-gris con callos y tierra incrustada |
| Piernas | Cadera a 0,32 m; pies de 0,20 × 0,12 m | **La izquierda es la mala** (§B3.5) |
| Cola | Muñón de 0,05 m con pelo ralo | |

### B3.3 Piel, pelo e imperfecciones (obligatorio, se comprueba uno a uno en la revisión)

**Pelo:**
- Terciopelo corto (8–12 mm) y casi **vertical** respecto a la piel, como el topo real: no tiene un
  «peinado» marcado. Dirección ligera hacia atrás solo en la cabeza y el lomo.
- Color base `ms_fur` `#2B2528` (gris pizarra casi negro con un punto cálido), puntas más claras
  `ms_fur_tip` `#6A5F5C` que dan el brillo de terciopelo. Barriga y barbilla `ms_fur_belly`
  `#4A403C`.
- **Apelmazado:** mechones agrupados por tierra seca en patas, barriga y espalda baja (gradiente desde
  el suelo hasta 0,5 m). Pelo húmedo y aplastado alrededor del hocico.
- **Calvas y cicatrices:** una calva de 4 × 2 cm con cicatriz rosada sobre la rodilla izquierda (bajo
  la rodillera), una cicatriz vieja que cruza el hocico y una zona rala en el codo derecho.
- **Pelo de guarda:** pelos más largos (20–30 mm) y sueltos en la silueta (nuca, hombros, mejillas)
  que rompen el escalonado de las capas.

**Piel (hocico, palas, plantas de los pies):**
- Albedo `ms_skin` `#B87C7A` (rosa carne apagado, no de juguete), más oscura en las arrugas
  (`#7E4E4E`) y con manchas de tierra.
- SSS rojo cálido (radio corto en el hocico, largo en los bordes de las palas, que transmiten la
  contraluz).
- Fosas nasales y punta de la nariz húmedas (rugosidad 0,15–0,25), resto de la piel 0,45–0,6.
- Poros y arrugas en un mapa de detalle; callos en las palmas.

**Garras:** queratina amarillenta `ms_claw` `#B9A27E`, más oscura en la raíz, con estrías, tierra
incrustada bajo la punta y dos puntas rotas.

### B3.4 Vestuario y accesorios (todo viejo, todo usado)

| Pieza | Material y color | Desgaste obligatorio |
|---|---|---|
| **Casco** | Casco de minero de chapa, pintura naranja apagada `ms_helmet` `#A8541E`, inclinado 18° hacia atrás, detrás de la frente | Abolladura grande en el lateral derecho, pintura saltada en el borde (chapa `dy_iron` debajo), óxido en los remaches, barro seco. La franja crema pasa a ser **cinta reflectante agrietada** `ms_reflect` `#C9C4B5` que devuelve la luz como un retrorreflectante |
| **Chaleco** | Lona `ms_vest` `#3B4652` (azul descolorido casi gris) | Bordes deshilachados, un desgarro en el costado izquierdo, un remiendo cosido con hilo grueso de otro color (`#6B5A3A`), manchas de aceite y de tierra, la cinta reflectante pelada a trozos. Dos bolsillos con solapa (ya se leen a cámara cercana) |
| **Rodillera** (nueva, aprobada aquí) | Chapa curva `dy_iron` sujeta con cables eléctricos de colores apagados y cinta aislante, sobre una venda sucia `#8F8572` | Óxido, cable pelado con el cobre a la vista, venda manchada. Es la explicación visible de la cojera y el detalle cyberpunk de Tento: «tecnología remendada» |
| **Carcaj** | Tubo de cuero viejo `#3E2A1C` con correa diagonal | Cuero cuarteado, costuras abiertas, hebilla oxidada |
| **Banderas** (3 en el carcaj) | Trapo rojo desvaído `ms_flag` `#8E2A22` en mástil de varilla corrugada | Tela rota y sucia, bordes con alpha deshilachado |
| **Vara de sondeo** | 1,50 m. Madera gastada `dy_wood_old` pulida por el uso en la empuñadura, punta de acero con óxido, empuñadura envuelta en cinta y tela | Marcas de profundidad hechas a navaja cada 10 cm. **No es un bastón**: no se apoya en ella al cojear [PROPUESTA, pendiente GDD v2: si el GDD quiere que se apoye, se reabre] |

Siguen prohibidos: lámparas, linternas, gafas de cualquier tipo (anexo §7.7). Cualquier accesorio nuevo
lo aprueba el CEO en revisión in-game.

### B3.5 La pierna que arrastra
- **Pierna izquierda mala:** rodilla casi rígida (flexión máxima 15° al andar), pie girado 10° hacia
  dentro, la punta del pie apoyada.
- Se ve en la **forma** (rodillera, venda, calva con cicatriz, la pierna algo más delgada) y en el
  **movimiento** (§B3.6).

### B3.6 Animación (Yumiko, artista 3D)

| Clip | Duración del ciclo (30 fps) | Qué se exige |
|---|---|---|
| `idle` | 3,6 s (108 frames), cíclico | Respiración en pecho y barriga (0,6–1,0 cm). **≥ 70 % del peso en la pierna derecha.** La izquierda apoyada de punta. Cabeza que baja y sube con la respiración. Hocico que se arruga y olfatea una vez por ciclo. Palas que cuelgan con peso |
| `idle_var_1` / `idle_var_2` | 2–4 s cada una | Una: se frota la rodilla mala con la pala. Otra: olfatea el aire girando la cabeza a los lados. Se disparan cada 6–12 s |
| `walk_limp` | 1,2 s (36 frames) | Paso derecho largo (0,40 m) y paso izquierdo corto (0,22 m). Apoyo de la izquierda corto (≤ 35 % del ciclo). **La izquierda no se levanta: la punta arrastra por el suelo** en el balanceo (despeje ≤ 0,02 m). Cadera que sube en el lado malo (+0,03–0,05 m) y tronco que se inclina hacia la pierna buena en el apoyo malo (6–10°). Palas que compensan |
| `walk_limp_fast` | 0,8 s (24 frames) | La misma cojera con prisa: más inclinación, saltito en la pierna buena |
| `probe`, `flag`, `victory`, `defeat` | Los de la spec, rehechos con la cojera | En `probe` y `flag` el peso siempre en la pierna buena |
| `turn_in_place` | 0,8 s por 90° | Pivota sobre la pierna buena y arrastra la mala |

- Velocidades de autor: `walk_limp` **0,52 m/s** (0,62 m por ciclo de 1,2 s) y `walk_limp_fast`
  **0,9 m/s**. Esto choca con la velocidad de juego actual (`max_speed_mps` = 3,0): **→ diseño**
  (T-037.1) decide la velocidad. Si diseño mantiene más velocidad, el ritmo de ciclo se acelera con
  `TimeScale` hasta ×1,4 como mucho; más allá se rehace el clip.
- El arrastre deja una marca de polvo en el suelo (partícula/decal) **→ ingeniería** y un sonido de
  roce **→ audio**.
- Las capas de pelo y las tarjetas de guarda siguen a los huesos con inercia (lo da el shader con la
  velocidad del hueso; si no, un hueso de muelle en la nuca y la barriga).

### B3.7 Presupuesto de Tento
- Cuerpo 22.000 · cabeza y hocico (en el cuerpo) · ropa 8.000 · rodillera y cables 2.500 ·
  casco 2.500 · carcaj y banderas 3.000 · ojos 500 · vara 1.500. **Total ≤ 40.000** (§A5.1).
- Pelo: proxy ≤ 8.000 × 16–24 capas + ≤ 3.000 tarjetas.
- Texturas: cuerpo 4.096² (albedo, normal, ORM, grosor SSS, mapas de pelo); ropa y accesorios dos
  atlas de 2.048²; vara en el atlas de accesorios.
- Esculpido: ≥ 1 M de polígonos (cuerpo) y ≥ 300.000 (ropa y accesorios).
- LOD1 de 15.000 para cinemáticas lejanas.
- **Rig:** se reutiliza el esqueleto de Tento v2 (`mole_v2_rig.blend`, perfil humanoide de Godot)
  ajustado a las nuevas proporciones. Se añaden huesos de párpado, de nariz (2), de mejillas, de
  muelle en la nuca y la barriga, y del carcaj. Pesos nuevos sobre la malla nueva.

## B4. Losas

| Estado | Aspecto | Medidas |
|---|---|---|
| **Tapada** | **Trampilla de 4 tablones** de `dy_wood_old` con un marco de hierro `dy_iron`, 4 remaches y una argolla. Tablones desiguales (uno más hundido, uno agrietado), clavos oxidados, polvo en las juntas. Variación por instancia: tono, suciedad, orden de los tablones y rotación de 90° en 90° | Huella 1,9 × 1,9 m, tapa a y = 0,05 m (sin cambios de juego) con bisel real en los tablones |
| **Destapada 0** | **Baldosa hidráulica** clara `ms_tile_open` `#B8AE9C` con un dibujo geométrico apagado (cada 2 m un motivo de 4 baldosas de 0,95 m), grietas, cal en las juntas, suciedad en los bordes donde estaba el marco | Cara a y = 0,0 |
| **Destapada 1–8** | La misma baldosa + **número 3D flotante** (§B5) + charco de luz de su color en la baldosa | |
| **Objetivo** | Marco de luz `ms_target` `#C8FF2E` (`dy_neon_acid`) proyectado sobre la losa como un láser de obra: línea fina (0,03 m) en el borde y esquinas marcadas, pulso de 1,2 Hz | Lo hace el tech-artist como decal emisivo |
| **Objetivo con bandera / bloqueado** | El mismo marco en `ms_target_flag` `#FF3B2F`, sin pulso; bloqueado = destello de 0,15 s | |
| **Bandera** | Trampilla + bandera de trapo clavada en el centro | |
| **Mina revelada** | Baldosa + **artefacto improvisado**: lata de conserva o caja metálica oxidada con cables, cinta aislante y un **LED rojo** que parpadea (`dy_led_red`) [PROPUESTA, pendiente GDD v2] | ≤ 0,35 m de alto, 3.000 triángulos |
| **Mina detonada** | Baldosa partida y ennegrecida, trampilla astillada, humo gris y polvo (sin colores pastel), chispas | VFX de tech-artist/lookdev |
| **Bandera errónea** | Bandera + aspa pintada con spray de plantilla en la trampilla | Decal |

- **Presupuesto:** trampilla 1.200 triángulos en LOD0 y 300 en LOD1; baldosa 200; las dos con
  materiales compartidos (trim sheet de 2.048²) y variación por instancia.
- La diferencia tapada/abierta se apoya en **valor** (madera oscura frente a baldosa clara) y en
  **altura** (bisel y sombra de la trampilla), no en color.

## B5. Números 3D flotantes y giratorios

**Sustituye por completo al quad horizontal del anexo §4.1.**

### B5.1 Forma
- **Glifos 3D extruidos** a partir de una tipografía sans de trazo grueso con licencia OFL (la elige
  el artista 3D; trazo ≥ 18 % de la altura del glifo, contraformas abiertas, el 1 con pie y pico, el
  7 sin barra). Profundidad de extrusión 0,08 m, bisel redondeado de 0,012 m.
- **Leíbles por las dos caras:** cada número son **dos medios glifos espalda con espalda** (cada uno
  de 0,04 m), de modo que desde detrás también se lee el dígito del derecho y no en espejo.
- **Altura del glifo 0,70 m.** Su base flota a **0,45 m** sobre la baldosa (el centro, a 0,80 m:
  a la altura del pecho de Tento).
- ≤ 1.500 triángulos por glifo (las dos caras). Se exportan los 8 en un solo `.glb`.

### B5.2 Material (`dy_emissive_glyph`)
- **Núcleo emisivo HDR** del color del número (tabla §B5.4), energía de partida 3–5. Ligeramente más
  claro en el centro del trazo, más saturado hacia el borde, como un tubo de neón grueso o un LED
  difuso.
- Bisel y cantos menos emisivos (50 %) para que el volumen se lea al girar.
- **No recibe sombra** ni SSAO. Pasa por el glow, con un halo suave (no un halo crema pintado).
- Imperfección mínima permitida: polvo muy leve que apaga un 5 % el emisivo en manchas; **ningún
  parpadeo** (los números no fallan nunca: legibilidad).
- **Charco de luz:** bajo cada número, un decal aditivo de su color en la baldosa (radio 0,8 m,
  caída suave) en vez de una luz real. Así 30 números visibles cuestan casi nada. Opcional: las 4
  más cercanas a la cámara usan una `OmniLight3D` sin sombra (rango 1,5 m) para teñir también a
  Tento.

### B5.3 Movimiento
- Giro continuo sobre su eje vertical, **periodo de 6 s por vuelta**, siempre en el mismo sentido.
- **Velocidad modulada:** más lento cuando el número mira a la cámara y más rápido al pasar de canto.
  Objetivo: el glifo está a ±45° de cara a la cámara (por delante o por detrás) **≥ 75 % del
  tiempo**. Con las dos caras, eso da lectura casi continua.
- Flotación vertical de ±0,03 m, periodo de 3 s.
- **Desfase por losa** (fase aleatoria fija por celda) para que no giren todos a la vez.
- **Tento atraviesa los números** al pisar su losa: si su cuerpo está a menos de 0,9 m del eje del
  número, el número se desvanece (dissolve con ruido, 0,25 s) hasta el 15 % y vuelve al salir.
- Al destapar: el número sale de la baldosa (sube de 0 a 0,45 m en 0,35 s con un ligero rebote) y
  se enciende con un parpadeo único de encendido de neón (0,2 s).

### B5.4 Colores emisivos (v2.0)

Se conservan las **familias** de la v1 (el jugador aprende «el 1 es azul»). Cambian el 5 (el marrón
no puede emitir luz), el 6 (púrpura → magenta) y el 7 (el casi negro no se ve en la oscuridad: pasa a
blanco hueso).

| Nº | HEX emisivo | Familia | Nota |
|---|---|---|---|
| 1 | `#3D8BFF` | Azul | |
| 2 | `#1FD6A4` | Verde agua | |
| 3 | `#FF4632` | Rojo | |
| 4 | `#9A6BFF` | Violeta | |
| 5 | `#FF9F1C` | Ámbar | Antes marrón |
| 6 | `#FF4FC8` | Magenta | Distinto del neón `dy_neon_magenta` en valor y en forma: el neón de la sala es texto, nunca un dígito |
| 7 | `#EDE6D8` | Blanco hueso | Antes casi negro |
| 8 | `#8C95A3` | Gris azulado, energía al 60 % | El más apagado; se lee por forma |

**Prueba de daltonismo obligatoria** (anexo §4.2, mismo método de Machado 2009): ningún par por
debajo de ΔE 10 en protanopia, deuteranopia y tritanopia sobre la captura en Godot. Pares a vigilar:
3–5 (rojo/ámbar) y 1–4 (azul/violeta). Si fallan, se ajusta la **energía** de uno de los dos (valor),
no el tono de familia.

## B6. Criterios de aceptación medibles

### B6.1 Capturas oficiales (1920 × 1080, sin HUD salvo `C01h`)

| Captura | Encuadre |
|---|---|
| `C01_gameplay` | Cámara de juego por defecto, Tento en el centro del tablero con números alrededor, mirando al norte (CRT al fondo) |
| `C01h_gameplay_hud` | La misma con la UI |
| `C02_tento_portrait` | Cámara a 1,1 m de la cara de Tento, 3/4 frontal, a la altura de los ojos |
| `C03_tento_full` | Tento entero en 3/4, a 2,5 m, bajo una bombilla |
| `C04_room_wide` | Plano general de la sala desde una esquina alta (solo para revisar el decorado: no es cámara de juego) |
| `C05_numbers_turn` | Tira de 6 fotogramas de un 2 y un 6 girando a 2 m |
| `C06_limp_strip` | Tira de 8 fotogramas de `walk_limp` de perfil y de espaldas (cámara que sigue al cuerpo, ampliación T-021.A13r4 de lecciones) |
| `C07_defeat` | Mina detonada a cámara de juego |

### B6.2 Criterios

| # | Criterio | Cómo se mide | Pasa si | Bloquea |
|---|---|---|---|---|
| D1 | **Oscuridad** | `C01`, histograma de L\* sin HUD | Mediana de L\* ≤ **30**; ≥ **20 %** de píxeles con L\* < 12; percentil 99,5 ≥ 90 (hay altas luces) | Sí |
| D2 | **Negro con forma** | `C01`, `C04` | Ninguna zona de negro puro (≤ `0x06`) mayor que el 5 % de la pantalla dentro del radio de 6 m de Tento | Sí |
| D3 | **Fuentes motivadas** | `C01`, `C04` | Cada charco de luz visible tiene una fuente identificable. Se ven ≥ 2 temperaturas de color (cálida y fría) | Sí |
| D4 | **Volumétrico** | `C01`, `C04` | Se ven los conos de L1 y los haces de L4 en la niebla. Sin estelas al girar la cámara a 90°/s | No (juicio) |
| F1 | **Números legibles** | `C01` | a) Glifo frente a su fondo inmediato ≥ **4,5 : 1**. b) Prueba de vistazo de 2 s: el revisor dice bien todos los números a ≤ 10 m. c) Ninguno se lee en espejo. d) Prueba de daltonismo §B5.4. e) En 6 s de vídeo, ≥ 75 % del tiempo cada número a ≤ 6 m está a ±45° de la cámara | Sí |
| F2 | **Tapada y abierta se distinguen** | `C01`, también entre charcos de luz | Abierta frente a tapada: ΔL\* ≥ **15** en los charcos y ≥ **8** en la penumbra. Prueba de miniatura a 320 × 180 en gris: el revisor marca las tapadas sin errores | Sí |
| T1 | **Densidad de Tento** | `C02` | Se ven pelos sueltos en la silueta (sin escalones de capas visibles); poros o arrugas en el hocico; brillo húmedo en la nariz y en los dos ojos; ≥ **6** de las imperfecciones de §B3.3–B3.4 reconocibles (el revisor las cuenta) | Sí |
| T2 | **Pelo** | `C02`, `C03` | Raíz más oscura que la punta (ΔL\* ≥ 8 entre raíz y punta en un mechón iluminado); mechones apelmazados en patas y barriga; sheen en el borde iluminado | Sí |
| T3 | **Piel con SSS** | `C02` con la contra detrás | El borde de las palas y la punta del hocico se ven más cálidos y claros a contraluz que de frente (Δb\* ≥ 5) | No (juicio) |
| T4 | **Cojera** | `C06` | Despeje de la punta izquierda ≤ 0,02 m en todo el balanceo; relación de paso derecho/izquierdo entre **1,6 y 2,0**; subida de cadera en el lado malo 0,03–0,05 m; la pierna buena soporta ≥ 70 % en `idle` (medido en el rig) | Sí |
| T5 | **Idle vivo** | Vídeo de 15 s | Respiración visible a cámara de juego, ≥ 1 variación de idle en 15 s, ninguna parte del cuerpo totalmente quieta | Sí |
| M1 | **Materiales** | `C01`, `C03` | Ninguna superficie a < 5 m con rugosidad constante (la variación se ve en los reflejos); dos losas vecinas nunca idénticas; ≥ 3 capas de imperfección en todo lo de la banda H y M | Sí |
| P1 | **Rendimiento** | Monitor de Godot en `C01` y en el plano más cargado | ≥ 60 fps a 1080p, GPU ≤ **14 ms**, VRAM ≤ 1,5 GB | Sí |
| J | **Juicio DarkYneo** | Revisión in-game del CEO con `C01`, `C02` y las capturas de la v1.10 al lado | «Da miedo, es bello y ningún plano parece de juguete». Si alguien puede llamarlo infantil o sandbox, falla | Sí |

## B7. UI [PROPUESTA, pendiente GDD v2]
- El marcador de minas y el cronómetro viven en los **CRT de la pared norte** (diegético, con
  `dy_crt`).
- La UI en pantalla, si diseño la mantiene, pasa a ser sobria: texto blanco hueso `#EDE6D8` sobre
  negro al 60 %, sin placas ni contornos de juguete, tipografía monoespaciada o condensada con
  licencia OFL. Se deroga el anexo §8 (placas de madera crema).

## B8. Paleta del proyecto (tokens `ms_*`)

| Token | HEX | Uso |
|---|---|---|
| `ms_fur` | `#2B2528` | Pelo de Tento, base |
| `ms_fur_tip` | `#6A5F5C` | Puntas del pelo |
| `ms_fur_belly` | `#4A403C` | Barriga y barbilla |
| `ms_skin` | `#B87C7A` | Hocico, palas y plantas |
| `ms_claw` | `#B9A27E` | Garras |
| `ms_eye` | `#050505` | Ojos (rugosidad 0,03) |
| `ms_helmet` | `#A8541E` | Pintura del casco |
| `ms_reflect` | `#C9C4B5` | Cinta reflectante del casco y del chaleco |
| `ms_vest` | `#3B4652` | Lona del chaleco |
| `ms_flag` | `#8E2A22` | Trapo de las banderas |
| `ms_tile_open` | `#B8AE9C` | Baldosa hidráulica (base; el dibujo, `#8C7F6A` y `#5E6A66`) |
| `ms_target` | `#C8FF2E` | Marco de objetivo. **Reservado**: nada más en la escena usa este tono |
| `ms_target_flag` | `#FF3B2F` | Objetivo con bandera, bloqueado |
| Números 1–8 | §B5.4 | Solo para números |

El resto de materiales usa los tokens `dy_*` de §A4.

## B9. Convenciones técnicas
- Siguen vigentes las convenciones del anexo §10 (1 unidad = 1 m, frente a −Y en Blender, glb con
  +Y arriba, transformaciones aplicadas, `snake_case` en inglés).
- **Materiales:** se nombran por función (`ms_tento_body`, `dy_wood_old_planks`), no por color. Las
  texturas siguen `game/assets/textures/<nombre>_albedo.png`, `_normal`, `_orm`, más `_thickness`
  (SSS) y `_fur_density`, `_fur_length`, `_fur_flow` en el personaje.
- Exportación del personaje: glb con esqueleto, sin las capas de pelo (las genera el shader en
  Godot a partir del proxy, que va como malla aparte `tento_fur_proxy`).
- Ficheros nuevos de esta versión: `art/source/3d/characters/tento_v3*.blend`,
  `art/source/3d/props/trapdoor.blend`, `art/source/3d/props/number_glyphs.blend`,
  `art/source/3d/environment/cellar_room.blend`.

---

# Anexo H — Guía v1.10 (DEROGADA por la v2.0; solo para leer revisiones antiguas)

Nada de este anexo se aplica a trabajo nuevo, salvo §10 (convenciones técnicas) y §7.7
(restricciones de originalidad), que la v2.0 mantiene de forma explícita.

## Guía de estilo — minesweeper3d v1.10 (título recomendado «Toca Madera»)

Versión 1.10 · T-005b, T-021, T-007c, T-027 · Director de arte · Hito M2 (MVP)

**Cambios en la v1.8 (T-027 fase 5, decisión del CEO D-001: «A: prioridad al realismo»):** la luz
ya **puede variar los colores**, como en una foto de una maqueta real. La paleta define el albedo de
los materiales, no el color final en pantalla. Fuera las tolerancias CIELAB de paleta (antigua
A11), el contraste mínimo por valor entre losas (A12 y A17) y el ΔE ≤ 6 de los números. Solo quedan
**dos condiciones fijas** (F1: números legibles; F2: losa abierta y tapada distinguibles de un
vistazo), medidas en la vista de juego `02`, y criterios de realismo R1–R9 (§6.3.9). Vuelve Filmic
con la clave fuerte; se permite una gradación ligera. Brief de la tercera vuelta:
`art/briefs/T-027-luz-v3.md`.

**Cambios en la v1.7 (T-027 fase 3, revisión `art/reviews/minesweeper3d/T-027-review.md`):** la
vista de juego `02` salía lavada. Relleno y contra pasan a iluminar **solo la capa «hero»**
(personajes, banderas, minas), no el tablero. Tonemap oficial **Filmic** (ACES como plan B; AgX
descartado por color). Clave `#FFEFD9`. Ambiente controlado con `background_energy_multiplier`
(`ambient_light_energy` no hace nada con Sky en 4.8). Losa tapada y mesa más mates. Tolerancias de
A11 y A12 ajustadas, A6 sale de T-027, nuevo A17 y capturas `07_tento_34` y `08_stick_shadow`.

**Cambios en la v1.6 (T-027, orden del CEO: «iluminación mucho más realista»):** §6.3 reescrita
entera como «foto de maqueta»: clave lateral blanda con PCSS, relleno y contra que siguen a la
cámara, HDRI de interior, VoxelGI + SSIL + SSAO, AgX, DOF lejano y valores PBR por familia de
material. La comprobación de color pasa de «±10 % de valor» a tolerancias CIELAB (§6.3.5). Los
números siguen sin sombreado, con un `display_gain` calibrado para el tonemap. Nuevos criterios de
aceptación de las capturas en §6.3.9. No cambian ni la paleta, ni los modelos, ni los glifos.

**Cambios en la v1.5 (T-021.A2, segunda vuelta):** §7.2 mejilla del mismo valor que el pelaje y
dentro de la malla del cuerpo, y párpado fino. §7.3 alcance lateral de las banderitas ≤ 0,50 m.
Motivo: las mejillas oscuras y separadas se leían como ojeras.

**Cambios en la v1.4 (T-007c, segunda revisión de mina y diorama):** §3.1 `pal_table` pasa de
`#A8784E` a `#C49A6C` (la mesa se confundía con la tierra del corte: contraste 1,5 : 1, ahora
2,3 : 1). §6.1 la mina sube de 500 a 800 triángulos para tener 32 lados de contorno (con 16 se ven
las facetas a cámara de juego, unos 110 px de ancho). §6.2 regla de contorno mínimo para piezas
torneadas. §8 los iconos se importan con mipmaps y se comprueban también a 32 px.

**Cambios en la v1.3 (T-021.A2, revisión de la malla en bloque):** §7.2 ojos más grandes (Ø 0,085 m,
pupila 0,042 m), párpado en reposo y cuello; §7.3 casco con frente visible y banderitas más altas y de
cara a la cámara. Motivo: en la captura a cámara de juego el gesto salía ceñudo y las banderitas no se leían.

**Cambios en la v1.2 (T-021):** §7.1–§7.5 reescritas para Tento v2, dirección A «Capataz»
(ojos crema con pupila, hocico cónico, casco detrás de la frente, carcaj de banderas, T-pose y
cuenta de locomoción). Tabla §3.2 actualizada.
Fuentes: `design/gdd/minesweeper3d/gdd.md` v1.1, `design/narrative/minesweeper3d/narrative.md` v1.1,
`design/data/minesweeper3d/board.json` v1, `design/reviews/minesweeper3d/T-004-review.md`.

**Cambios en la v1.1:**
- Tento ya no lleva lámpara. El hocico rosa pasa a ser el rasgo principal y el casco gana una
  muesca y un nervio (§7).
- Nueva regla de anchura del personaje que sustituye al «≤ 0,70 m» (§7.2).
- Agarre de la vara (§7.6).
- Sin limón en los restos de humo (§3.4 y §5).
- Colores de los números definitivos: cambian el 2 y el 6 tras la prueba de daltonismo (§4.2).

Esta guía manda sobre cualquier color o medida provisional de `board.json`. Si algo no está aquí,
se pregunta al director de arte antes de inventarlo.

---

## 1. Estilo en una frase

**Diorama de juguete de madera pintada, low-poly de formas redondeadas, colores planos y luz
cálida de mesa.** Nada de facetado cristalino ni de texturas pintadas: la forma y el color plano
hacen todo el trabajo. Todo debe parecer una pieza de un juego de mesa de madera que alguien ha
pintado a mano con cuidado.

**Referencias de tono (no de copia):** juegos de mesa y juguetes de madera infantiles, dioramas y
maquetas de tren, figuras de juguete de cuerda, cortes transversales de terreno de los libros de
ciencias. Ningún asset imita el arte ni los personajes de un juego concreto.

**Ficción visual que ordena las decisiones:**
- Las losas son **tapas de madera pintada** (verde azulado). Al destaparlas aparece la **madera
  clara sin pintar** de debajo. Tapado = color; destapado = madera natural + número.
- El protagonista, **Tento, es un topo humanoide** de juguete. Siente lo que hay bajo tierra, por
  eso el diorama enseña su corte de tierra por los lados.
- Las minas son **minas de broma**: juguetes redondos, nunca armas realistas.

## 2. Reglas de legibilidad (pilar 1: «si algo no se lee, es un error»)

1. **Jerarquía de valor**, de más a menos llamativo:
   resaltado del objetivo (único elemento emisivo saturado) > números > personaje (oscuro, con casco
   naranja y hocico rosa) > banderas (rojas) > losas tapadas (valor medio) > losas abiertas (claras) > entorno
   (desaturado y fuera del tablero).
2. **Colores reservados.** `#FFD23F` y `#FF5A3C` son exclusivos del resaltado del objetivo y de sus
   avisos. Ningún modelo, textura ni elemento de entorno los usa. Tampoco hay ninguna otra emisión
   dentro del tablero.
3. **Los números no reciben luz ni sombra** (material sin sombreado) y llevan un halo crema, así que
   se leen igual bajo la sombra del topo que al sol. Con el tonemap fílmico se calibran con
   `display_gain` para que en pantalla cumplan la condición fija F1 (§6.3.5, v1.8).
4. **Nada tapa una losa más que el topo.** Banderas ≤ 1,1 m, minas ≤ 0,45 m de alto. Ningún prop de
   entorno dentro del bordillo.
5. **Silueta antes que detalle.** Cada asset se comprueba como silueta negra a 10 m con la cámara
   por defecto (45°, 10 m): tiene que reconocerse.
6. **Sin contorno en 3D.** No hay shader de línea en los modelos (ensucia el tablero de 100 losas).
   La separación se consigue con valor y con el bisel. El contorno solo existe en la UI (4 px) y en
   el halo de los glifos.

## 3. Paleta

Cada color tiene un **token**. En Blender, el material se llama exactamente como el token
(por ejemplo `pal_tile_lid`) para que el tech-artist los fusione en materiales compartidos de Godot.

### 3.1 Tablero y entorno

| Token | HEX | Uso |
|---|---|---|
| `pal_tile_lid` | `#4E8B8A` | Cara superior de la losa tapada (pintura verde azulada) |
| `pal_tile_lid_side` | `#3B6B6A` | Laterales y bisel inferior de la losa tapada |
| `pal_tile_open` | `#EBD9B4` | Cara superior de la losa destapada (madera clara) |
| `pal_tile_open_side` | `#CDB98C` | Laterales de la losa destapada |
| `pal_tile_boom` | `#F2A38C` | Cara superior de la losa donde explotó la mina (solo esa) |
| `pal_board_joint` | `#3B2C24` | Fondo del tablero que se ve por las juntas de 0,1 m |
| `pal_curb` | `#5C3B26` | Bordillo (nogal) |
| `pal_curb_cap` | `#7A5236` | Remate superior de bordillo y postes de esquina |
| `pal_platform` | `#EBD9B4` | Plataforma de salida (madera clara) |
| `pal_platform_stripe` | `#E8772E` | Franjas y flecha de la plataforma |
| `pal_ink` | `#2B2A33` | Franjas oscuras alternas de la plataforma, detalles oscuros |
| `pal_grass` | `#8AA761` | Césped del diorama (v1.10; antes `#8DB255`, lima de juguete) |
| `pal_grass_dark` | `#738C4F` | Matas de hierba, bordes (v1.10; antes `#6E9440`) |
| `pal_soil` | `#8A5A3B` | Tierra (montículos, capa superior del corte) |
| `pal_soil_dark` | `#5E3B27` | Capa media del corte de tierra |
| `pal_rock` | `#9A8F86` | Piedras y capa inferior del corte |
| `pal_table` | `#C49A6C` | Tablero de la mesa sobre la que está el diorama (v1.4, antes `#A8784E`: se confundía con `pal_soil`) |
| `pal_prop_blue` | `#5B7DB1` | Props gigantes de fondo (lápiz) |
| `pal_prop_cream` | `#F1E6CC` | Props gigantes de fondo (regla, dado) |

### 3.2 Personaje (Tento, topo humanoide)

| Token | HEX | Uso |
|---|---|---|
| `pal_mole_fur` | `#4A3F45` | Pelaje: cabeza, brazos, piernas, espalda |
| `pal_mole_fur_light` | `#6E5F66` | Barriga, barbilla del hocico (no el lomo, ver §7.4) y bigotes |
| `pal_mole_skin` | `#E8999A` | Últimos 0,10 m del hocico y nariz, palas (manos) y plantas de los pies |
| `pal_mole_claw` | `#F3E6D0` | v1. En Tento v2 se fusiona con `pal_cream` |
| `pal_mole_eye` | `#141014` | Pupila (v2). El blanco del ojo es `pal_cream_gloss` |
| `pal_cream_gloss` | `#FFF6DF` | T-021.A8: blanco del ojo. Mismo color que `pal_cream`, pero más brillante (§6.3.7) |
| ~~`pal_helmet`~~ | ~~`#E8772E`~~ | **Retirado (T-570):** Tento ya no lleva casco (GDD v4 §4.2). Sin uso vigente; no se renombra. El cuero del arnés es `ms_harness` y el tubo `ms_tin` (§B) |
| `pal_cream` | `#FFF6DF` | Franjas del casco y del chaleco; en v2 también garras (los ojos pasan a `pal_cream_gloss`) |
| `pal_curb` · `pal_flag_cloth` | `#5C3B26` · `#D93A2B` | v2: carcaj y banderitas de la espalda (mismos tokens que el bordillo y la bandera) |
| ~~`pal_vest`~~ | ~~`#355C7D`~~ | **Retirado (T-570):** Tento ya no lleva chaleco (GDD v4 §4.2). Sin uso vigente; no se renombra |
| `pal_stick_wood` | `#D9B37A` | Vara de sondeo, mástil de la bandera |
| `pal_stick_metal` | `#B8C2C8` | Punta metálica de la vara, abrazaderas |
| `pal_stick_grip` | `#9C3B2A` | Empuñadura de la vara |

### 3.3 Props de juego

| Token | HEX | Uso |
|---|---|---|
| `pal_mine_body` | `#2B2A33` | Cuerpo de la mina |
| `pal_mine_stud` | `#8C8C96` | Tacos y anillo de la mina |
| `pal_mine_button` | `#D93A2B` | Botón superior de la mina |
| `pal_flag_cloth` | `#D93A2B` | Tela de la bandera |
| `pal_cream` | `#FFF6DF` | Círculo de la tela de la bandera |
| `pal_flag_base` | `#5C3B26` | Peana de la bandera |

### 3.4 Reservados (solo resaltado, VFX y UI)

| Token | HEX | Uso |
|---|---|---|
| `fx_target` | `#FFD23F` | Resaltado de la losa objetivo (normal) |
| `fx_target_flag` | `#FF5A3C` | Resaltado cuando la objetivo tiene bandera y destello de «bloqueado» |
| `fx_smoke_pink` | `#F49AC1` | Humo de la explosión |
| `fx_smoke_mint` | `#8FD9B6` | Humo de la explosión |
| `fx_smoke_lilac` | `#B9A3E3` | Humo de la explosión |
| `fx_smoke_lemon` | `#FFE27A` | Humo de la explosión, **solo durante el estallido** (los 1,2 s del VFX). Nunca en los restos ni en nada que quede en el tablero |
| `fx_flash` | `#FFFFFF` | Destello inicial de la explosión (0,1 s) |
| `ui_cream` | `#FFF6DF` | Fondo de placas del HUD y halo de los glifos |
| `ui_ink` | `#3B2C24` | Texto y contorno del HUD |
| `ui_accent` | `#E8772E` | Barra de «mantén R», detalles del HUD |
| `ui_shadow` | `#3B2C24` al 35 % | Sombra de las placas |

## 4. Números 1–8

### 4.1 Decisión: textura sobre un quad, no geometría 3D ni decal proyectado

Los números van como **textura en un quad horizontal** de 1,25 × 1,25 m (62,5 % de la losa, como
pide el GDD) colocado a y = +0,005 sobre la cara de la losa destapada, con material **sin sombreado**.

**Por qué:**
- **Legibilidad constante.** Un material sin sombreado no se oscurece con la sombra del topo ni con
  el ángulo de la luz. Un número en relieve 3D tendría caras laterales y sombras propias que en
  escorzo a 30° ensucian la forma.
- **Giro del derecho en pasos de 90°** (GDD §7): con un quad basta rotarlo en Y. Es una operación
  trivial y sin coste.
- **Color por datos.** La textura es una máscara (relleno blanco + halo negro). El color sale de un
  parámetro del shader leído de `board.json`. Si hay que retocar un color, no se reexporta nada.
- **Coste mínimo.** 2 triángulos por losa y una sola textura para los 8 números, frente a 300–600
  triángulos por glifo extruido.
- **El plan B del GDD sale gratis.** Si en la prueba de los 8 m no se leen, la misma textura sirve en
  un billboard flotante sin rehacer arte.
- Un **decal proyectado** (Decal de Godot) no aporta nada sobre una superficie plana, cuesta más y
  sí recibe la luz.

### 4.2 Colores

El color es una **pista secundaria**: la forma del dígito es la información. Por eso todos los
glifos llevan el mismo halo crema y la misma silueta gruesa, y el color refuerza.

**Colores definitivos (v1.1).** Sustituyen a cualquier otro valor de `board.json` o de las specs.

| Nº | HEX | Nombre | Contraste sobre halo `#FFF6DF` | Contraste sobre losa abierta `#EBD9B4` |
|---|---|---|---|---|
| 1 | `#1F5FD0` | Azul | 5,4 : 1 | 4,2 : 1 |
| 2 | `#00695C` | Verde azulado oscuro (**cambia** en la v1.1, antes `#00796B`) | 6,1 : 1 | 4,8 : 1 |
| 3 | `#C93C20` | Bermellón | 4,7 : 1 | 3,6 : 1 |
| 4 | `#4B2A8A` | Violeta oscuro | 9,8 : 1 | 7,6 : 1 |
| 5 | `#6E3A00` | Marrón tostado | 8,6 : 1 | 6,7 : 1 |
| 6 | `#9C2F8F` | Púrpura (**cambia** en la v1.1, antes `#A3286E`) | 6,1 : 1 | 4,7 : 1 |
| 7 | `#1E1E1E` | Casi negro | 15,5 : 1 | 12,0 : 1 |
| 8 | `#7D7D7D` | Gris | 3,8 : 1 | 3,0 : 1 (lo compensa el halo) |

Halo de todos los glifos: `ui_cream` `#FFF6DF`. Todos superan 3 : 1 contra el halo, que es el fondo
real inmediato del trazo.

**Por qué cambian el 2 y el 6.** En la prueba de la v1.0, con deuteranopia, el 2 (`#00796B`) y el
6 (`#A3286E`) daban el mismo gris (ΔE 2,6, indistinguibles), y con protanopia el 2 y el 8 quedaban
a ΔE 6,2. El 2 es el segundo número más frecuente. Con el 2 más oscuro y el 6 desplazado hacia el
púrpura, el par más débil sube a ΔE 11,5 y el 2 gana contraste. El 8 no cambia.

**Cómo está construida la paleta para daltonismo.** Con deuteranopia y protanopia (las más
comunes) solo quedan dos ejes: azul ↔ amarillo y claro ↔ oscuro. Simulados, los 8 colores quedan
así: azules (1 medio, 4 oscuro, 6 azul pizarra medio), ocres (3 medio, 5 oscuro) y neutros (2 gris
oscuro, 7 negro, 8 gris claro). Los tres números más frecuentes con 15 minas (1, 2 y 3) caen en
zonas distintas: azul, gris y ocre.

**Distancias medidas** (simulación de Machado, Oliveira y Fernandes 2009, severidad 1,0; ΔE CIE76;
lámina: `art/reference/minesweeper3d/number_colors_cvd_machado.png`, filas: normal, protanopia,
deuteranopia y tritanopia). Por debajo de ΔE 20 hay que vigilar el par:

| Par | Tipo de daltonismo | ΔE | Mitigación |
|---|---|---|---|
| 3 – 5 | Protanopia | 11,5 | 5 mucho más oscuro que 3. Forma del dígito |
| 2 – 8 | Protanopia | 11,6 | 2 más oscuro que 8. El 8 casi no sale con 15 minas |
| 4 – 6 | Protanopia | 13,5 | 4 más oscuro. El 6 es raro |
| 2 – 8 | Deuteranopia | 14,8 | Igual que arriba |
| 1 – 2 | Tritanopia | 16,9 | Forma del dígito. La tritanopia es muy rara |
| Resto | Todos | ≥ 20 | — |

Sin daltonismo, el par más cercano es el 1 – 4 (ΔE 27). La forma del dígito es siempre la
información principal, y el color solo la refuerza.

Un modo daltónico con formas extra está fuera del MVP (GDD §9). **Prueba obligatoria en revisión:**
captura del tablero con los 8 números pasada por GIMP > Ver > Filtros de visualización > Visión
deficiente del color (protanopia, deuteranopia y tritanopia), o por la misma simulación de Machado.
Ningún par puede bajar de ΔE 10 ni confundirse cuando se ven los dígitos a 8 m.

> Nota para producción: `design/data/minesweeper3d/board.json`, `game/data/minesweeper3d/board.json`
> y la tabla de `design/specs/minesweeper3d/T-003-core.md` todavía tienen el 2 y el 6 antiguos. Hay
> que cambiarlos a `#00695C` y `#9C2F8F`. `highlight_colors` ya coincide con esta guía. La textura de
> los glifos es una máscara, así que no hay que volver a exportar nada de arte.

### 4.3 Forma de los glifos

- Sans redondeada **muy gruesa**: el trazo mide ≥ 18 % de la altura del glifo. Contraformas abiertas
  y grandes (el 6 y el 8 no pueden cerrarse a 8 m).
- El **1** lleva pie horizontal y pico, para no confundirse con el 7 ni con una raya. El **7** no
  lleva barra.
- **Halo** crema alrededor de todo el dígito, de un 8 % de la altura del glifo.
- El glifo ocupa el 80 % de alto de su celda; el resto es margen para el halo y los mipmaps.
- No es pixel art: filtro lineal con mipmaps.

## 5. Estados visuales de la losa

Medidas de `board.json`: paso de 2 m, junta de 0,1 m (huella de la losa 1,9 × 1,9 m), cara
tapada a y = 0,05, cara abierta a y = 0,0.

| Estado | Aspecto | Quién lo produce |
|---|---|---|
| **Tapada** | Tapa verde azulada `pal_tile_lid`, laterales `pal_tile_lid_side`, bisel redondeado de 0,04 m. Valor medio | artista-3d (`tile_covered.glb`) |
| **Objetivo (normal)** | Tapada o abierta + marco emisivo `fx_target` de 0,08 m de ancho pegado al borde de la losa, con pulso suave (1,2 Hz, energía de emisión entre 1,5 y 2,5) y un velo del mismo color al 12 % sobre la cara. El velo nunca tapa el número | tech-artist (shader) |
| **Objetivo con bandera** | Igual, pero en `fx_target_flag` y **sin pulso** (fijo). Lectura: «aquí no se puede sondear» | tech-artist |
| **Bloqueado** (sondear algo no sondeable) | Destello de `fx_target_flag` a energía 3, 0,15 s, y vuelve al estado anterior | tech-artist |
| **Destapada 0** | Cara `pal_tile_open`, más baja (y = 0,0), sin número | artista-3d (`tile_open.glb`) |
| **Destapada 1–8** | Destapada + quad de glifo con su color | artista-2d (textura) + tech-artist (shader) |
| **Bandera** | Tapada + bandera roja de pie en el centro de la tapa | artista-3d (`flag.glb`) |
| **Bandera errónea** (tras perder) | Bandera + cruz oscura con halo crema en un quad sobre la tapa (1,4 × 1,4 m, y = 0,055) | artista-2d (`tile_cross`) |
| **Mina revelada** (tras perder) | Destapada + mina en el centro | artista-3d (`mine.glb`) |
| **Mina detonada** | Como la mina revelada, pero la cara de la losa en `pal_tile_boom` y con 3–4 bolas pequeñas de humo que se disuelven en 2 s. Los restos usan **solo** `fx_smoke_pink`, `fx_smoke_mint` y `fx_smoke_lilac`, **nunca** `fx_smoke_lemon`: un amarillo quieto junto a `fx_target` se confundiría con el resaltado | tech-artist (material y VFX) |

La lectura de lejos de los dos estados básicos depende del **valor** (tapada media, abierta clara) y
de la **altura** (0,05 m con bisel en sombra), no solo del matiz.

## 6. Presupuestos

### 6.1 Polígonos (triángulos)

| Asset | Máximo |
|---|---|
| Topo con vara | 5.000 (vara ≤ 200) |
| Losa tapada | 80 |
| Losa destapada | 60 |
| Mina | 800 (v1.4, antes 500) |
| Bandera | 250 |
| Bordillo recto (2 m) | 60 |
| Poste de esquina de bordillo | 80 |
| Plataforma de salida | 300 |
| Diorama (entorno completo, props incluidos) | 12.000 |
| **Escena total visible** | ≤ 40.000 |

Cuenta: 100 losas × 80 = 8.000 en el peor caso. Hay margen para 60 fps en un PC modesto.

### 6.2 Materiales y texturas

- **Colores planos.** Cada material es un Principled BSDF con solo el color base de la paleta,
  `Roughness` 0,75, `Metallic` 0. Excepción: `pal_stick_metal` y `pal_mine_stud` con `Metallic` 0,6 y
  `Roughness` 0,4. **En Godot mandan los valores PBR por familia de §6.3.7 (v1.6)**: los aplica la
  tech-artist en los materiales compartidos y no hace falta reexportar.
- **Sin texturas de imagen en los modelos 3D.** Las únicas texturas del juego son los glifos, la cruz
  y la UI.
- Máximo de materiales por objeto: **4** (topo: 10, por su variedad de partes).
- Nombre del material = token de la paleta. Nunca `Material.001`.
- **Sombreado suave** con «Smooth by Angle» a 30° y bisel en las aristas duras. Los modelos parecen
  madera torneada y redondeada, no cristal facetado.
- **Contorno de las piezas torneadas (v1.4):** cualquier pieza redonda que a cámara de juego mida
  más de 60 px de ancho (≈ 0,6 m a 10 m) lleva **≥ 32 lados** en su contorno (hoy solo la mina);
  las piezas pequeñas (tacos, botones, peanas, nariz) llevan ≥ 12. El sombreado suave no arregla una silueta
  facetada: la silueta se ve siempre.
- UVs: no hacen falta salvo en el topo (se pide un desplegado limpio por si en el futuro lleva atlas).

### 6.3 Iluminación v2 «foto de maqueta» (T-027, la monta el tech-artist en Godot)

**Orden del CEO (T-027):** «mucho más realista». Esta sección sustituye entera a la v1 (sol 1,0 +
cielo procedural + ambiente 0,5 + tonemap lineal + SSAO 0,5, sin GI).

**Objetivo visual:** que cada captura parezca **una foto de una maqueta de madera real sobre una
mesa**, hecha con una luz clave blanda, un reflector de relleno y un contraluz. Los modelos, la
paleta y los números **no cambian de estilo**. Lo que cambia es cómo les llega la luz: rebote de
color, sombras blandas con contacto, brillos de barniz y de metal, y un fondo desenfocado.

**Qué manda (v1.8, decisión del CEO D-001):** **el realismo.** La luz puede variar los colores como
en una foto real: la losa abierta puede salir más cálida o más oscura que su HEX, la tapada puede
virar con la clave y las sombras pueden ser profundas. La paleta de §3 define el **albedo** de los
materiales (eso no se toca para compensar la luz), no el color final en pantalla. Por encima del
realismo solo hay **dos condiciones fijas**, medidas en la vista de juego `02`:

- **F1. Los números se leen bien desde la vista de juego.**
- **F2. Una losa abierta y una tapada se distinguen de un vistazo.**

Si un ajuste de luz mejora la foto y rompe F1 o F2, se queda fuera. Si cumple F1 y F2, el resto se
decide por cómo de real se ve (§6.3.9, R1–R9). En caso de duda manda la captura `02`, no las de
primer plano.

**Qué falla hoy (capturas `game/tests/captures/T-023/`):**
- La luz es plana: el ambiente uniforme a 0,5 y el tonemap lineal no tienen rebote ni rango.
- En `04b_tento_front.png`, la cara de Tento mirando a cámara es una mancha negra: no hay relleno y
  el sol le da por detrás.
- Fondo negro puro detrás de la mesa (`04b`): ninguna foto de maqueta tiene un agujero negro.
- Todos los materiales tienen roughness 0,75. La madera barnizada, el pelaje y el metal reflejan igual.

Renderer: **Forward+** (por defecto en el proyecto; VoxelGI y SSIL no existen en Mobile ni en
Compatibility). Orientación: el «norte» del tablero es −Z en Godot y el este es +X (§10). La cámara
por defecto mira hacia el norte.

#### 6.3.1 Luz clave: `KeyLight` (DirectionalLight3D, sustituye a `Sun`)

| Propiedad | Valor | Por qué |
|---|---|---|
| Dirección | Llega del **oeste-suroeste** (rumbo 240°) y la sombra cae hacia el este-noreste. Elevación **40°**. En Godot: `rotation_degrees = (-40, -60, 0)` | Clave lateral a unos 60° del eje de la cámara por defecto, desde su izquierda. Modela volúmenes (bisel, casco, hocico) en vez de aplanarlos de frente. A 40° la sombra es más larga que a 50°: más volumen y más escala de maqueta |
| `light_color` | `#FFEFD9` (v1.7; antes `#FFE6C7`, que viraba el teal de la losa tapada) | Calidez de lámpara de mesa o de ventana a media tarde. Contrasta con el relleno frío del cielo |
| `light_energy` | **1,9 de partida** (v1.8, la de la v1). Se sube o baja hasta que la losa abierta al sol en `02` quede clara y con textura, sin quemar (R7), y la sombra se vea profunda (R2). Ya no hay rango de L\* de paleta | |
| `light_angular_distance` | **3,0°** | Sombra tipo PCSS: dura en el contacto y más blanda cuanto más lejos está del objeto que la proyecta, como bajo una caja de luz |
| `shadow_enabled` | Sí | |
| `directional_shadow_mode` | PSSM 2 divisiones, `directional_shadow_split_1` = 0,3, `directional_shadow_blend_splits` = sí | La escena cabe en 45 m. Con 2 divisiones basta y no se ve el salto entre ellas |
| `directional_shadow_max_distance` | 45 m | Cubre el tablero, el diorama y los props de mesa desde cualquier giro de cámara |
| `shadow_bias` / `shadow_normal_bias` | 0,03 / 1,0 de partida | Se bajan hasta que no hay hueco entre el pie de Tento y su sombra (sin «peter panning»). Que no aparezca acné en las losas |
| `shadow_blur` | 1,0 | La blandura la da `angular_distance`, no el desenfoque |
| Ajustes de proyecto | `rendering/lights_and_shadows/directional_shadow/size` = 4096; `.../soft_shadow_filter_quality` = **High** | Con atlas pequeño, la penumbra PCSS sale a escalones |

#### 6.3.2 Relleno y contra: luces de fotógrafo que siguen a la cámara

La cámara gira alrededor del tablero (`camera_rig.tscn`, nodo `Yaw`). Una contra o un relleno
fijos en el mundo solo funcionarían desde un lado. Por eso estas dos luces son **hijas del nodo
`Yaw`** (no de `Pitch`): giran con la cámara en horizontal, pero no se inclinan con ella. Es lo
que hace un fotógrafo con un reflector: lo mueve con la cámara.

| Luz | Tipo | Dirección (relativa a la cámara) | Color | Energía | Sombras | `light_specular` |
|---|---|---|---|---|---|---|
| `FillLight` (reflector) | DirectionalLight3D | Desde la cámara hacia la escena, **25° a la derecha** del eje de la cámara (el lado contrario a la clave en la vista por defecto), elevación **8°** (v1.7) | `#DCE6F2` (frío, cielo y cartulina) | **1,1** (v1.7) | **No** | 0,3 (da el brillo vivo de los ojos y del casco) |
| `RimLight` (contra) | DirectionalLight3D | Desde detrás de la escena hacia la cámara, **30° a la derecha** del eje, elevación **22°** (v1.7) | `#FFF1E0` | **0,7** (v1.7) | **No** | **0,3** (v1.7) |

- **Solo sobre la capa «hero» (v1.7).** Capa de render 2 = `hero`. Tento (con la vara), banderas y
  minas van en las capas 1 + 2 (`layers = 3`). `FillLight` y `RimLight` llevan `light_cull_mask = 2`.
  Un reflector ilumina al modelo, no el suelo: en la v1.6 las dos luces sumaban un tercio de la
  clave en todas las losas, también en sombra, y aplanaban el tablero.

- Proporción clave : relleno sobre la cara de Tento, entre **3 : 1 y 4 : 1**. Es el contraste típico
  de foto de producto: hay volumen y nunca hay negros sin detalle.
- La contra dibuja un filo claro en los hombros, el casco y las orejas. Es lo que separa el pelaje
  oscuro (`#4A3F45`) de la losa tapada (`#4E8B8A`), que en valor solo dan 2,6 : 1 (§7.4).
- Las dos van **sin sombra**. Una segunda sombra en el tablero sería falsa y ensuciaría las losas.
- `sky_mode` = «Light Only» en ambas, para que no pinten un segundo sol en el cielo.

#### 6.3.3 Cielo, ambiente y reflejos: HDRI de interior

- **Fuente:** un HDRI **CC0** de interior con luz de ventana blanda (Poly Haven o similar), de 2K,
  en `game/assets/textures/hdri/`. Que no se reconozca ningún sitio concreto. Lo elige y documenta
  la tech-artist, con licencia y enlace. Debe ser neutro o cálido y sin colores saturados.
- `Environment`: `background_mode` = Sky con `PanoramaSkyMaterial` del HDRI, `sky_rotation` con
  la zona más brillante del HDRI hacia el rumbo de la clave (240°), y `ambient_light_source` =
  Sky.
- Energía: `ambient_light_sky_contribution` = 1,0. En Godot 4.8 `ambient_light_energy` **no hace
  nada** con ambiente = Sky: el ambiente y los reflejos se calibran con
  `background_energy_multiplier` (v1.7, partida 0,14).
- **v1.8, mezcla de ambiente:** con Sky puro la sombra salía al 5 % (negra) y con Color puro (v2)
  salía plana y sin dirección. Se mezclan: `ambient_light_source` = Sky, `ambient_light_color` =
  `#E6EBF2` (frío) y `ambient_light_sky_contribution` entre **0,3 y 0,6**. Así la sombra recibe el
  cielo frío del relleno (R5) y algo de variación del HDRI. Si en 4.8 la mezcla no responde, se
  vuelve a Color `#E6EBF2` y se documenta.
- **v1.9 (T-027 v3):** `ambient_light_color` = **`#CFE0F7`**. Con `#E6EBF2`, R5 daba 3,7 y con este da
  6,9. Es un color de luz, no de paleta.
- **v1.10 (T-027 v4):** `ambient_light_color` = **`#A8C5F4`** con energía **0,5**. Rellena la
  sombra con cielo frío (R5 = 5,7) sin ensuciar el teal ni los números (F1 pasa). Es un color de
  luz, no de paleta.
- Objetivo de sombra (v1.8, más profunda): la sombra de la clave sobre losa abierta, entre el
  **25 y el 40 %** de la luminancia de la losa abierta iluminada (antes 38–45 %).
- `reflected_light_source` = Sky. Los metales y el barniz reflejan la sala y no un vacío.
- El fondo visible es la sala del HDRI, **siempre desenfocada** por el DOF lejano (§6.3.6). Nunca
  hay negro puro detrás de la mesa. Si el HDRI desentona con la paleta, hay un plan B: se mantiene
  el `ProceduralSkyMaterial` cálido actual (`#CFE3F0` / `#F4E3C8`), con `sky_energy_multiplier`
  calibrado, y se pone una pared o un telón crema desenfocado detrás de la mesa.

#### 6.3.4 Iluminación global: VoxelGI + SSIL + SSAO

**Se usa VoxelGI**, y estas son las otras dos opciones y por qué no:
- **LightmapGI no:** las losas cambian de estado en cada partida, Tento se mueve y cada retoque
  obliga a hornear de nuevo. Además pide UV2 en todos los modelos.
- **SDFGI no:** está pensado para mundos grandes. En una escena de 40 m sus cascadas son gruesas,
  la luz se cuela bajo las losas y cuesta más de lo que aporta.
- **VoxelGI sí:** funciona en tiempo real, está hecho para escenas pequeñas y medianas, da el
  rebote cálido de la mesa y del césped y se hornea una vez.

| Ajuste | Valor |
|---|---|
| `VoxelGI` | Un nodo que cubra mesa + diorama: `size` ≈ 44 × 14 × 44 m, centrado en el tablero, `subdiv` = 128 |
| Qué contribuye (bake) | Estático: diorama, bordillo, plataforma, mesa y props de fondo (`gi_mode = Static`). Losas, Tento, banderas y minas, `gi_mode = Disabled`: **reciben** GI, pero no se hornean, porque cambian |
| `VoxelGIData` | `energy` 1,0, `propagation` 0,7, `bias` 1,5, `normal_bias` 0,0, `interior` = **no** (le llega el cielo), `use_two_bounces` = sí |
| **SSIL** | `ssil_enabled` = sí, `ssil_radius` = 3,0 m, `ssil_intensity` = 0,6, `ssil_sharpness` = 0,98, `ssil_normal_rejection` = 1,0. Hace el rebote pequeño y dinámico: el teal de la losa tapada en las piernas de Tento y el naranja del casco en el hocico |
| **SSAO** | `ssao_radius` = 0,8 m, `ssao_intensity` = 1,5, `ssao_power` = 1,5, `ssao_detail` = 0,5, `ssao_horizon` = 0,06, `ssao_sharpness` = 0,98, `ssao_light_affect` = 0,15, `ssao_ao_channel_affect` = 0,0 |

- `ssao_light_affect` = 0,15 no es físico, pero Godot no tiene sombras de contacto y sin él no hay
  contacto al sol bajo los pies, en las juntas ni al pie del bordillo. v1.8: puede subir hasta
  **0,30** si R1 lo pide, siempre que F1 se siga cumpliendo (los números son *unshaded* y no lo
  reciben, pero el borde exterior del halo sí se ve contra la losa).
- Los números son *unshaded* y no reciben ni SSAO ni SSIL (§2.3). Que siga así.

#### 6.3.5 Tonemap, exposición y comprobación de color

| Ajuste | Valor |
|---|---|
| `tonemap_mode` | **Filmic** (v1.8, vuelve; la v2 usó Linear para cumplir A12, que ya no existe). **AgX** se permite como alternativa si en `02` se ve más foto y cumple F1 y F2 (antes se descartó por color; ese motivo ya no manda). **Linear no**: sin roll-off obliga a una clave débil y plana |
| `tonemap_exposure` | 1,0 de partida; v1.8: se puede mover entre 0,8 y 1,3 como el diafragma de una cámara |
| `tonemap_white` | 6,0 de partida; se ajusta para que el barniz brille sin quemar (R7) |
| `tonemap_agx_contrast` / `tonemap_agx_white` | 1,0 / 6,0; solo cuentan si se usa AgX |
| Autoexposición | **No.** El valor de pantalla tiene que ser estable entre partidas y al girar la cámara |
| `adjustment_enabled` | v1.8: **permitido como gradación ligera de foto**: `contrast` 1,0–1,15, `saturation` 0,9–1,1, `brightness` 0,95–1,05. Sin LUT y sin viraje de color fuerte |
| Glow | Activado pero discreto: `glow_hdr_threshold` = 1,5, `glow_intensity` = 0,3, `glow_bloom` = 0. Solo pueden brillar los destellos del metal y el resaltado `fx_target`. Ninguna losa abierta al sol |

Por qué un tonemap fílmico: en el lineal todo lo que pasa de 1,0 se quema, y para no quemar había
que tener una luz débil y plana. Filmic comprime las altas luces como una película, así que la clave
puede ser fuerte, con sombras profundas, sin quemar la madera clara. Es lo que daba el aspecto de
foto a la v1 de T-027 (`after_04b`).

**v1.8: la comprobación de color de paleta queda derogada.** La tabla de tolerancias CIELAB de abajo
ya **no bloquea**: se conserva solo como diagnóstico (si un color se va muy lejos, por ejemplo la
losa tapada virando a gris o la abierta a naranja, ayuda a saber por qué). Lo que bloquea son F1 y
F2 (§6.3.9). La regla «no se tocan los HEX de la paleta para compensar la luz» **sigue en pie**: la
luz se ajusta con luces, tonemap y gradación, nunca cambiando el albedo.

**Comprobación de color v1.7 (solo diagnóstico desde la v1.8).** Con un tonemap fílmico ya no vale el «±10 % de valor» de la v1. Se
mide en **CIELAB** con cuentagotas (mediana de una muestra de 9 × 9 px), en la captura
`02_board_full` a 1280 × 720, sobre caras **horizontales iluminadas por la clave** y fuera de la
sombra de Tento:

| Tolerancia | Límite |
|---|---|
| Luminosidad L\* | Entre −8 y +5 respecto al L\* del HEX. Excepciones (v1.7): `pal_tile_lid` −8 / +8 (satinado) y `pal_table` −8 / +10 (barniz con reflejo) |
| Tono h° | ± 8°. Excepción (v1.7): `pal_tile_lid` ± 15° (la clave cálida empuja el teal) |
| Croma C\* | Al menos el **70 %** del croma del HEX (v1.7; antes 75 %) |

Valores de referencia de los HEX (L\*, C\*, h°): `pal_tile_open` (87,3; 20,5; 88,6) ·
`pal_tile_lid` (53,9; 20,8; 195,8) · `pal_grass` (≈65; ≈40; ≈124, v1.10, la tech-artist lo remide) · `pal_table` (66,5; 31,6;
72,1) · ~~`pal_helmet` (62,1; 69,2; 55,6, sobre la parte superior del casco)~~ (retirado, T-570: sin casco).
Calibración: si `pal_tile_open` sale fuera de su rango, se ajusta la **energía de la clave**, no el
color de los materiales. Los HEX de la paleta no se tocan para compensar la luz.

**Números y resaltado con tonemap fílmico.** Un material *unshaded* también pasa por el tonemap,
que oscurece y desatura los glifos. El shader de números recibe un uniform `display_gain` (y el halo
su `halo_gain`) que multiplica el color antes del tonemap. La tech-artist los calibra **una vez para
los 8 colores** hasta cumplir **F1** (§6.3.9). v1.8: ya no se pide ΔE00 ≤ 6 al HEX; se pide que se
lean y que cada número conserve su familia de color (el jugador aprende «el 1 es azul»).
Si una ganancia común no basta, se permite un `display_gain` por número en `board.json`, nunca
cambiar el HEX de diseño. Para `fx_target`, la energía de emisión del pulso se ajusta para que el
marco siga siendo el elemento más saturado de la pantalla, con un tono a ± 10° de `#FFD23F` y sin
quemarse a blanco.

#### 6.3.6 Cámara: profundidad de campo, antialiasing y niebla

- **DOF lejano** (`CameraAttributesPractical` en la `Camera3D`): `dof_blur_far_enabled` = sí,
  `dof_blur_far_distance` = distancia de la cámara al objetivo + 14 m (24 m con la cámara por
  defecto: deja nítido todo el tablero), `dof_blur_far_transition` = 10 m, `dof_blur_amount` = 0,08.
  Desenfoca los props gigantes, el fondo y el HDRI: es lo que más dice «maqueta fotografiada».
- **v1.8, DOF suave también en la vista de juego:** en `02` el plano de foco lejano se acerca hasta
  justo detrás del bordillo del fondo (en la cámara por defecto, unos 3 m más allá del borde lejano
  del tablero, `dof_blur_far_transition` 6–10 m, `dof_blur_amount` 0,08–0,12). El césped y la mesa
  del fondo de `02` se suavizan; **ninguna losa ni número del tablero**. Se puede calcular en el
  script de la cámara a partir del zoom.
- **Sin desenfoque cercano en juego.** El tilt-shift con desenfoque cercano se reserva para el menú
  o las pantallas de victoria y derrota, nunca con el tablero en juego: los números de abajo tienen
  que verse nítidos.
- **Sin niebla.** Una maqueta de 40 cm en una habitación no tiene perspectiva aérea: la niebla
  rompería la escala de juguete.
- **Antialiasing:** MSAA 3D 4×. Sin TAA, porque emborrona los glifos al mover la cámara. Si el ruido
  de SSAO o SSIL se nota en movimiento, se prueba TAA y se mira el 1 a 8 m: si el glifo se
  emborrona, TAA fuera.

#### 6.3.7 Materiales PBR para que la luz funcione

La luz realista solo se nota si los materiales reflejan distinto. **Se mantienen los colores planos
y no hay texturas de color** (§6.2). Lo que cambia por material es `roughness`, `metallic` y
`specular` (StandardMaterial3D de Godot). Los aplica la tech-artist en los materiales compartidos,
por token, y no hace falta reexportar nada de Blender.

| Familia | Tokens | `roughness` | `metallic` | `specular` | Notas |
|---|---|---|---|---|---|
| Losa tapada (v1.7) | `pal_tile_lid`, `pal_tile_lid_side` | **0,60** | 0 | **0,35** | El bisel de 0,04 m tiene que coger un filo de luz de la clave. Con 0,50 / 0,5 reflejaba la ventana del HDRI y subía +11,7 L\*: rompía la jerarquía abierta/tapada |
| Madera pintada satinada | `pal_platform_stripe`, `pal_ink`, `pal_tile_boom` | 0,50 | 0 | 0,5 | Ahí está el «es una pieza de madera» |
| Madera natural sin pintar | `pal_tile_open`, `pal_tile_open_side`, `pal_platform`, `pal_stick_wood` | 0,80 | 0 | 0,35 | Mate. Las losas abiertas no pueden brillar debajo de los números |
| Nogal barnizado | `pal_curb`, `pal_curb_cap`, `pal_flag_base` | 0,40 | 0 | 0,5 | Brillo de barniz suave |
| Mesa (v1.7) | `pal_table` | **0,55** | 0 | **0,4** | Reflejo borroso del HDRI, sin que la ventana la blanquee (con 0,40 salía +18 L\*) |
| Esmalte de juguete | ~~`pal_helmet`~~ (retirado, T-570), `pal_mine_body`, `pal_mine_button` | 0,35 | 0 | 0,5 | ~~El casco gana un brillo que lo hace aún más legible~~ |
| Pelaje (flocado) | `pal_mole_fur`, `pal_mole_fur_light` | 0,90 | 0 | 0,2 | `rim_enabled` = sí, `rim` = 0,3, `rim_tint` = 0,5: el borde aterciopelado del flocado. Nunca brilla como plástico |
| Piel del topo | `pal_mole_skin` | 0,55 | 0 | 0,4 | |
| Ojos | `pal_cream_gloss` (blanco del ojo, mismo HEX que `pal_cream`), `pal_mole_eye` (pupila) | 0,15 | 0 | 0,6 | Dan el **brillo de los ojos** con el relleno: la mirada cobra vida. T-021.A8: `pal_cream_gloss` aprobado como token propio de los ojos |
| Crema pintada (T-021.A8) | `pal_cream` (franjas del casco y del chaleco, garras, círculo de la bandera) | 0,45 | 0 | 0,5 | Más mate que el esmalte para que las franjas no se quemen bajo la clave (R7) y más brillante que la tela |
| Tela | ~~`pal_vest`~~ (retirado, T-570), `pal_flag_cloth`, `pal_stick_grip` | 0,85 | 0 | 0,3 | |
| Metal | `pal_stick_metal`, `pal_mine_stud` | 0,35 | **1,0** | 0,5 | Pasan de 0,6 a 1,0: ahora hay HDRI que reflejar. Antes, con 0,6, se veían grises sucios |
| Entorno | `pal_grass`, `pal_grass_dark` | 0,95 | 0 | 0,2 | Césped flocado de maqueta |
| Entorno | `pal_soil`, `pal_soil_dark`, `pal_rock` | 0,90 | 0 | 0,3 | |
| Props de mesa | `pal_prop_blue`, `pal_prop_cream` | 0,45 | 0 | 0,5 | Lápiz lacado y plástico |

- Esta tabla manda sobre el «Roughness 0,75 / Metallic 0,6» de §6.2 en Godot. En Blender da igual,
  porque el material final es el de Godot.
- **Opcional, fase 2:** un ruido procedural compartido (`NoiseTexture2D`, triplanar) **solo en
  roughness** de ± 0,06 sobre la madera, como la variación de una pintura a mano. Nunca en el color
  ni en los números. Se prueba y lo aprueba el director de arte antes de dejarlo.

#### 6.3.8 Rendimiento y niveles de calidad

- Objetivo: 60 fps a 1920 × 1080 en el PC del estudio. La tech-artist anota el tiempo de GPU por
  frame antes y después, con el monitor de Godot o `godot_shoot`.
- Presupuesto: **≤ +5 ms de GPU** sobre la v1. Si se pasa, se recorta en este orden: `ssil` a media
  resolución, `VoxelGI subdiv` a 64, `soft_shadow_filter_quality` a Medium y `angular_distance` a 2°.
- Nivel «Bajo» (para cuando haya ajustes gráficos): VoxelGI y SSIL apagados, `background_energy_multiplier`
  × 1,3 para compensar (v1.7), mismo tonemap. Tiene que seguir cumpliendo F1 y F2 (v1.8).

#### 6.3.9 Criterios de aceptación de las capturas (v1.8: realismo + dos condiciones fijas)

**Capturas:** los encuadres de siempre (`01_start`, `02_board_full`, `03_tento_close`,
`04b_tento_front`, `05_defeat`, `07_tento_34`, `08_stick_shadow`) más **`02b_board_yaw90`** (la
vista de juego girada 90° con `Yaw`, para ver moverse los brillos). Misma cámara, semilla y
resolución (1280 × 720). Se mide con cuentagotas (mediana de 9 × 9 px; 5 × 5 dentro de un trazo de
número), en CIELAB, ΔE00 y contraste WCAG. **Se juzga primero `02`**: si `02` falla, el resto no
salva la vuelta.

**Condiciones fijas (bloquean siempre):**

| # | Condición | Cómo se mide | Pasa si |
|---|---|---|---|
| F1 | **Los números se leen bien desde la vista de juego** | `02` (y `05` si faltan colores): cada número que salga, al sol y en sombra | a) Trazo contra halo ≥ **3 : 1** WCAG en todos. b) Cada número conserva su familia: tono a ± **20°** del HEX de §4.2 y C\* ≥ **50 %** del HEX (el 8 gris, C\* ≤ 10). c) El mismo número al sol y en la sombra de Tento: ΔL\* ≤ **3**. d) Entre números distintos, ΔE00 ≥ **15** (o el que den sus HEX si es menor). e) El 1 más lejano del tablero no tiene DOF, glow ni brillo especular encima. f) Prueba de vistazo: con `02` al 100 % durante 2 s, el revisor dice bien todos los números |
| F2 | **Losa abierta y tapada se distinguen de un vistazo** | `02`: losa abierta al sol, tapada al sol, y la abierta en sombra (de Tento o de una tapada vecina) | a) Abierta al sol frente a tapada al sol: ΔE00 ≥ **25** y ΔL\* ≥ **15** (que se separen también en gris). b) Abierta en sombra frente a tapada al sol: ΔE00 ≥ **15**. c) Prueba de miniatura: `02` reducida a 320 × 180, el revisor marca la zona tapada sin errores |

**Realismo (se miden y se anotan en la revisión; R7, R10 y R11 bloquean, el resto lo juzga el
director de arte en conjunto con J):**

| # | Criterio | Cómo se mide | Objetivo |
|---|---|---|---|
| R1 | **Sombras de contacto** | `03` y `02`: franja de 0,1 m bajo los pies de Tento, juntas entre losas, pie del bordillo, base de banderas | Al pie, ≤ **50 %** del valor de la losa abierta iluminada y sin hueco claro entre pie y sombra. Juntas y pie del bordillo oscuros y continuos, también en `02` |
| R2 | **Profundidad en la vista de juego** | `02` | Las losas tapadas (más altas) proyectan una franja de sombra visible sobre la abierta vecina del lado contrario a la clave. La sombra de Tento se ve. Sombra de la clave sobre losa abierta entre el **25 y el 40 %** de la losa iluminada |
| R3 | Rango tonal de foto | `02`, histograma de la escena 3D sin HUD | Percentil 2 de L\* ≤ **25** y percentil 98 ≥ **85**. Si el rango es más estrecho, la foto sale plana (el fallo de la v1 de T-023) |
| R4 | **Brillo especular en el barniz** | `02` frente a `02b`; `03` | El bordillo de nogal y el bisel de las tapadas muestran un filo o un degradado de brillo que **cambia de sitio** entre `02` y `02b`. Las losas tapadas varían ≥ 5 L\* de cerca a lejos (reflejo). El casco tiene un brillo pequeño y definido. Las losas abiertas, mates: nada brilla bajo un número |
| R5 | **Luz cálida y fría** | `03` u `08`: la misma losa abierta al sol y en sombra | Sol más cálido que sombra: b\* (sol) − b\* (sombra) ≥ **5**. La sombra tira a azul o neutra, nunca a marrón sucio |
| R6 | Sombra blanda | `08_stick_shadow`: sombra de la vara | Penumbra en la punta lejana ≥ 2 veces la del arranque (PCSS) |
| R7 | **Sin quemados ni agujeros negros** (bloquea) | Todas, sin HUD ni `fx_target` | < 0,5 % de píxeles con los tres canales ≥ 250 (un destello pequeño de metal o barniz sí). Ninguna zona de negro puro (≤ `0x08`) mayor que una junta, y sin fondo negro |
| R8 | **DOF suave** | `01`, `04b` y `02` | Fondo y props de mesa desenfocados en `01` y `04b`. En `02`, césped y mesa más allá del bordillo lejano algo suaves y **todo el tablero nítido** |
| R9 | Tento se lee | `04b`, `07_tento_34`, `03` | Pelaje frontal L\* ≥ **18**. Brillo del ojo y punta del hocico visibles contra el pelaje (se anota el contraste). Volumen: lado de la clave frente al del relleno, ΔL\* entre 10 y 30. Filo de contraluz continuo en hombros y casco |
| R10 | Resaltado (bloquea) | `02` y `03`: marco `fx_target` | El elemento más saturado de la pantalla, tono a ± 10° de `#FFD23F`, sin quemarse a blanco |
| R11 | Rendimiento (bloquea) | Monitor de Godot | ≥ 60 fps a 1080p y ≤ +5 ms de GPU sobre la v1 |
| J | **Juicio de foto** | El director de arte, con `02` de `before`, v1 (`after_02`), `v2` y v3 lado a lado, y después el resto | «Parece una foto de una maqueta de madera sobre una mesa». `02` v3 tiene que verse **más foto que la v1** (`after_02`) y no menos legible que la v2. Sin estilo nuevo en los modelos |

**Derogados en la v1.8:** A11 (tolerancias de paleta), A12 y A17 (contraste mínimo por valor entre
losas: los sustituye F2), el ΔE00 ≤ 6 de A5 (lo sustituye F1) y el rango L\* 84–88 de la losa
abierta. A6 (daltonismo) sigue fuera de T-027, en tarea aparte.

**Histórico — tabla A1–A17 de la v1.7. Ya no se aplica; se deja solo para leer las revisiones
antiguas.** Equivalencias: A1–A4 → R9, A5 → F1, A7 → R1, A8 → R6, A9 y A10 → R7, A13 → R10,
A14 → R8, A15 → R11, A16 → J, A12 y A17 → F2.

| # (v1.7, histórico) | Criterio | Cómo se mide | Pasaba si |
|---|---|---|---|
| A1 | **Cara de Tento legible de frente** | `04b`: mediana del pelaje frontal de la cara | L\* ≥ 22 (el HEX es 28,0) y ningún canal por debajo de `0x20` |
| A2 | Rasgos de la cara | `03` y `04b`: brillo del ojo y punta del hocico contra el pelaje vecino | ≥ 3 : 1 los dos (§7.4). Del ojo cuenta el brillo especular, no la pupila (v1.7). El valor medido se anota en la revisión |
| A3 | Volumen en Tento | `07_tento_34` (v1.7: Tento girado 45° hacia la cámara, clave por la izquierda de la imagen, cámara a 4 m y pitch 20°, losas tapadas detrás): lado de la clave frente al lado del relleno en el pelaje del cuerpo | Diferencia de L\* entre 10 y 25. Menos es plano y más es negro |
| A4 | Contraluz | `07_tento_34` y `04b`: filo de hombros y casco | Se ve un filo más claro de forma continua en la silueta contra las losas tapadas |
| A5 | **Números legibles** | `02` y `03`: los 8 colores (con `05` si salen pocos) | ΔE00 ≤ 6 respecto a §4.2, trazo y halo ≥ 3 : 1, el mismo número al sol y en la sombra de Tento con ΔL\* ≤ 2 |
| A6 | Daltonismo | Prueba de §4.2 sobre la captura nueva | Ningún par por debajo de ΔE 10. **v1.7: no bloquea T-027**; el fallo (1–6 y 4–6) viene de la paleta de §4.2 y se trata en tarea aparte |
| A7 | **Sombras de contacto** | `03`: franja de 0,1 m alrededor de los pies de Tento y junta entre losas | Al pie, el valor es ≤ 60 % del de la losa abierta iluminada. No hay hueco claro entre el pie y su sombra. Las juntas y el pie del bordillo se ven oscuros |
| A8 | Sombra blanda | `08_stick_shadow` (v1.7: primer plano cenital, pitch ≥ 70°, 2,5 m): sombra de la vara sobre losa abierta | La penumbra en la punta lejana mide ≥ 2 veces la del arranque (efecto PCSS) |
| A9 | **Sin quemados** | Histograma de la escena 3D, sin el HUD ni el marco `fx_target` | Menos del 0,5 % de píxeles con los tres canales ≥ 250. Losa abierta al sol con L\* ≤ 92 |
| A10 | Sin negros vacíos | Todas las capturas | Las sombras con L\* ≥ 12, sin zonas de negro puro (≤ `0x08`) y sin fondo negro (el fallo de `04b`) |
| A11 | Paleta | `02`: caras horizontales al sol | Tolerancias de §6.3.5 en `pal_tile_open`, `pal_tile_lid`, `pal_grass` y `pal_table` (~~`pal_helmet`~~ retirado, T-570) |
| A12 | Jerarquía de valor (§2.1) | `02`: losa abierta frente a tapada | ≥ 2,2 : 1 al sol y ≥ 2,0 : 1 en sombra (v1.7; el HEX da 2,8 : 1) |
| A13 | Resaltado | `02` y `03`: marco `fx_target` | Es el elemento más saturado de la pantalla, con tono a ± 10° de `#FFD23F` y sin quemarse a blanco |
| A14 | Fondo de maqueta | `01` y `02` | Props de mesa y fondo desenfocados y el tablero entero nítido (el 1 más lejano se lee a 8 m) |
| A15 | Rendimiento | Monitor de Godot | ≥ 60 fps a 1080p y ≤ +5 ms de GPU sobre la v1 |
| A16 | Juicio de foto | Revisión del director de arte con el antes y el después lado a lado, **empezando por `02`** (la vista de juego) | «Parece una foto de una maqueta de madera». Sin estilo nuevo en los modelos. Si `02` se ve más plana o más lavada que antes, falla aunque `04b` pase |
| A17 | Contraste de la vista de juego (v1.7) | `02`: losa abierta al sol frente a tapada al sol; sombra de Tento | ΔL\* ≥ 30 y la sombra de Tento sobre losa abierta se ve a simple vista |

Desde la v1.8 bloquean F1, F2, R7, R10 y R11. R1–R6, R8, R9 y J los mide la tech-artist y los firma
el director de arte en `art/reviews/minesweeper3d/T-027-review.md`.

## 7. Tento, el topo humanoide — v2, dirección A «Capataz» (T-021)

> **La v2 sustituye a §7.1–§7.5 de la v1.1** (Tento v1 se descartó: ver L-001 y L-005). Siguen
> vigentes §7.6 (vara) y §7.7 (originalidad).
>
> **Imagen objetivo (R1):** columna A de `art/concepts/tento_v2/lineup.png` y
> `art/concepts/tento_v2/lineup_gamecam.png`. Cuando el director de arte apruebe el turnaround en
> color de la malla en bloque (T-021.2), esa lámina pasa a ser la imagen objetivo. **Las medidas de
> esta sección son tolerancias (±5 %) alrededor de la imagen, no el diseño.** Si una medida y la
> imagen chocan, manda la imagen y se avisa al director de arte.

### 7.1 Concepto

Topo robusto y bonachón, jefe de una cuadrilla de artificieros: seguro, con peso y un punto de
orgullo. Lleva a la espalda un carcaj con las banderas que va a plantar. Juguete de madera pintada
que camina erguido. No tiene rasgos de género marcados. Diseño original.

### 7.2 Proporciones (altura total 1,40 m sin la vara, unas 2,3 cabezas)

| Parte | Medida (±5 %) | Nota |
|---|---|---|
| Cabeza con casco | 0,60 m | La cabeza **es un cono** que apunta hacia delante y termina en el hocico |
| Torso | 0,55 m de alto, 0,62 m de ancho en la barriga | Pera: estrecho arriba, cintura marcada, pelvis que une las dos piernas (nada de dos cilindros colgando) |
| Piernas | Cadera a 0,32 m del suelo; pierna de 0,31 m | Gruesas; pies de 0,20 m de largo × 0,12 m de ancho, planta `pal_mole_skin` |
| Brazos | 0,42 m del hombro a la punta de la pala | Antebrazo Ø ≥ 0,10 m |
| Palas (manos) | 0,18 m de ancho × 0,16 m de largo × 0,05 m de grueso | **Enormes, rosas y giradas hacia fuera** 30–45° en reposo. 4 garras romas `pal_cream` de 0,04 m. **T-026:** la derecha va cerrada en puño sobre la vara (4 dedos en C + pulgar, `tento_fingers.R`) siempre que la lleve; la izquierda sigue abierta y es la que enseña el rasgo |
| Hocico | Cono de **0,30 m** desde la cara hasta la punta, inclinado 5–10° hacia arriba | Nace de la cabeza sin cuello ni junta. **Mitad superior del cono en `pal_mole_fur`** (oscuro) y barbilla en `pal_mole_fur_light`; los últimos 0,10 m y la nariz en `pal_mole_skin`. **La nariz remata el cono y nunca es más gruesa que él** (prohibida la «bola pegada») |
| Ojos | Ø **0,085 m**, crema `pal_cream`, pupila `pal_mole_eye` de Ø **0,042 m** (v1.3) | Malla aparte dentro de una cuenca, con **párpado de pelaje** (hueso `lid.L/R`). A los lados de la base del hocico, **debajo y por delante del casco**: visibles desde la cámara de juego. **Gesto en reposo (v1.3):** párpado superior tapa 10–15 % del ojo con el borde horizontal o con la esquina exterior hasta 8° más baja (nunca la interior: se lee enfado); mejilla que empuja el párpado inferior y tapa el 10 % de abajo (ojo «sonriente», bonachón). **v1.5:** la mejilla está en la malla del cuerpo, con el mismo valor que el pelaje y sin borde oscuro (una bola oscura bajo el ojo se lee como ojera), y el borde inferior del blanco queda cóncavo hacia arriba; párpado de ≤ 0,012 m de grosor visible. Pupilas giradas 10–15° hacia delante: miran por el hocico, no divergen |
| Cráneo y cuello (v1.3) | Ancho del cráneo a la altura de los ojos ≥ 0,40 m (≥ 87 % del casco) | El casco se apoya en una cabeza, no en un palo. Garganta corta: de la barbilla al pecho ≤ 0,12 m de altura visible de perfil; la nuca baja en curva hasta los hombros, sin collar ni anillo |
| Bigotes | 2 por lado, Ø 0,015 m × 0,09 m, `pal_mole_fur_light` | Rígidos al hueso `snout` (la narrativa usa «bigotes tiznados») |
| Orejas / cola | Ninguna / muñón de 0,05 m como mucho | — |
| Vara | 1,50 m, Ø 0,04 m | §7.6 |

**Pose de rig (cambia respecto a la v1): T-pose.** Brazos en horizontal, piernas rectas y algo
abiertas, mirando a −Y en Blender y con el origen entre los pies. Es la pose de referencia del perfil
humanoide de Godot que usa el retarget (T-019, paso 1). Sin límite de anchura en esta pose.

**Regla de anchura en pose de juego** (`idle`, `walk` y `run`, la mide el artista-3d): cuerpo con
brazos **≤ 0,85 m** de ancho, y cuerpo, brazos, palas y vara caben, vistos desde arriba, en un
**círculo de radio 0,55 m**. Solo `probe`, `flag`, `victory` y `defeat` pueden salir de él.
El radio se mide desde el eje de `root`, sin las banderitas (ver T-021.A4). Tolerancia: +5 %.
**Excepción en `run` (T-026r):** la vara, inclinada hacia delante, puede llegar a 0,60 m, porque lo
que sale es el tapón, por encima de la cabeza, y el borde de la losa vecina está a 0,95 m.

### 7.3 Vestuario y accesorios (piezas rígidas, cada una al 100 % a un hueso)

- **[Historial v2, retirado en T-562/T-570: Tento ya no lleva casco ni chaleco; manda §B y GDD v4 §4.2.]**
- ~~**Casco** `pal_helmet`~~: cuenco pequeño **detrás de la frente**, inclinado **18° hacia atrás**,
  ancho ≤ 0,46 m, ala ≤ 0,02 m o sin ala. Franja `pal_cream` horizontal de 0,04 m y nervio central de
  delante atrás (lectura de casco de espaldas). Sin lámpara, sin soporte, sin nada en la frente (§7.7).
  **Desde la cámara de juego se ven frente, ojos y hocico; si el casco tapa los ojos, se rechaza.**
  v1.3: entre el borde delantero del casco y lo alto del ojo queda una franja de frente de pelaje
  de **≥ 0,035 m** vista de frente.
- ~~**Chaleco** `pal_vest`~~, corto (acaba sobre la barriga, que asoma en `pal_mole_fur_light`), con una
  franja `pal_cream` horizontal. Sin bolsillos: a 10 m no se leen.
- **Carcaj** `pal_curb` cruzado a la espalda con correa diagonal, inclinado unos 20°. **3 banderitas**
  (tela `pal_flag_cloth`, mástil `pal_stick_wood`) que asoman **≥ 0,15 m por encima de la línea del
  hombro**, también desde la cámara alta. v1.3: la tela de cada banderita (0,14 × 0,10 m) queda
  **≥ 0,25 m por encima del hombro**, con el plano de la tela de cara a la espalda (se ve entera
  desde detrás) y las tres en abanico de ±12° sin cruzarse. v1.5: la punta exterior queda a ≤ 0,50 m del eje del cuerpo, vista de espaldas. Huesos: `quiver` (rebota con retraso) y `flag_1..3`
  (salen volando en `defeat`). Que el carcaj se vacíe con las banderas restantes es opcional y lo
  decide diseño.
- **Vara**: la estándar de §7.6.

**Materiales del personaje (≤ 10 por objeto):** cuerpo y accesorios usan `pal_mole_fur`,
`pal_mole_fur_light`, `pal_mole_skin`, `pal_cream_gloss` (blanco de los ojos, T-021.A8),
`pal_cream` (garras y franjas; `pal_mole_claw` se
fusiona aquí), `pal_mole_eye` (pupila), ~~`pal_helmet`, `pal_vest`~~ (retirados, T-570), `pal_curb` y `pal_flag_cloth`
(~~10~~ 8, historial v2). La vara es un objeto aparte con sus 3 materiales.

**Presupuesto (≤ 4.500 triángulos con vara):** cuerpo 2.900 (hocico y palas en la misma malla),
casco 300, chaleco 400, carcaj y banderas 300, ojos y párpados 100, vara 200, bigotes ≤ 100 (del
margen hasta 5.000).

### 7.4 Silueta, rasgos y contraste en color (R2)

**Rasgos que se leen a 10 m, por orden:** (1) casco naranja inclinado con franja crema, (2) hocico
cónico con punta rosa, (3) banderas rojas a la espalda, (4) palas rosas, (5) ojos crema. Silueta: una
pera ancha con una cabeza-cono que apunta hacia delante. De espaldas: banderas y nervio del casco.

**Contraste calculado (WCAG, luminancia relativa sRGB).** El mínimo para rasgos de la cara es 3:1
contra lo que los rodea **en la captura en color a cámara de juego**:

| Par | Contraste | Resultado |
|---|---|---|
| Ojo `#FFF6DF` / pelaje `#4A3F45` | 9,3 : 1 | Cumple |
| Pupila `#141014` / ojo `#FFF6DF` | 17 : 1 | Cumple (la mirada se lee) |
| Punta del hocico `#E8999A` / pelaje `#4A3F45` | 4,5 : 1 | Cumple |
| Punta del hocico `#E8999A` / pelaje claro `#6E5F66` | 2,7 : 1 | **No cumple**: por eso el lomo del hocico va en pelaje oscuro y el claro solo en la barbilla |
| Pelaje / losa destapada `#EBD9B4` | 7,2 : 1 | Cumple |
| Pelaje / losa tapada `#4E8B8A` | 2,6 : 1 | Bajo por valor: el cuerpo se localiza por el casco, el chaleco y la sombra de contacto (SSAO) |
| Casco `#E8772E` / losa tapada | 1,3 : 1 de valor | Lo salva el tono (naranja contra verde azulado, casi complementarios). Se verifica en Godot con la luz real |

La comprobación final se hace con un cuentagotas sobre la captura en Godot (no en Blender): ojos y
punta del hocico ≥ 3:1 contra los píxeles vecinos. El número medido se anota en la revisión.

### 7.5 Locomoción (R3 y L-004)

Pierna de 0,31 m. Regla: paso ≈ 1,2–1,5 × pierna (hasta 1,6 × solo con fase de vuelo), velocidad =
paso × pasos por segundo, y nunca más de 6 pasos por segundo.

| Clip | Paso | Pasos/s | Ciclo (2 pasos) a 30 fps | Velocidad de autor | Carácter |
|---|---|---|---|---|---|
| `walk` | 0,40 m (1,3 ×) | 3 | 0,667 s = 20 frames | **1,2 m/s** | Paso firme de capataz, balanceo de pera |
| `run` | 0,50 m (1,6 ×, con vuelo corto) | 6 | 0,333 s = 10 frames | **3,0 m/s** | Trote con mucho rebote de cadera (0,03–0,05 m), hombros a la contra (8–12°), carcaj con 2–3 frames de retraso |

- **La velocidad máxima de juego debe bajar a 3,0 m/s** (hoy `max_speed_mps` = 4,0 en
  `board.json`). Con 4 m/s, este personaje daría 8 pasos/s: no se puede animar bien. Lo decide
  diseño; si mantiene 4 m/s, se reabre la dirección. El mínimo de mando (0,4 × 3,0 = 1,2 m/s)
  coincide con `walk`.
- Entre 1,2 y 3,0 m/s se mezclan `walk` y `run` por velocidad, y el `TimeScale` iguala la velocidad
  real con la de autor para que los pies no patinen (lo monta ingeniería, T-019 §3).
- Poses de cada paso: contact → down (cadera en lo más bajo) → passing → up (lo más alto) → contact.
  `walk`: contact f0, down f2–3, passing f5, up f7–8, contact f10. `run`: contact f0, down f1,
  passing f2, vuelo f3–4, contact f5.

### 7.6 La vara y cómo se agarra

- **Despiece desde la punta (medido a lo largo de la vara):** de 0 a 0,12 m, punta cónica
  `pal_stick_metal`; de 0,12 a 0,15 m, abrazadera `pal_stick_metal`; de 0,15 a 1,22 m, madera
  `pal_stick_wood`; de 1,22 a 1,47 m, **empuñadura** `pal_stick_grip` (Ø 0,05 m); de 1,47 a 1,50 m,
  tapón redondeado `pal_stick_metal`.
- **Por qué la empuñadura va atrás:** para que, al sondear con la mano trasera en la empuñadura, la
  punta llegue dentro de la losa de delante, a unos 1,4 m del centro del topo.
- **Se sondea a una mano** (enmienda A11r/C5, igual que el brief y la spec §14): la mano derecha en la
  empuñadura y la pala izquierda abierta y adelantada como contrapeso, ≥ 0,30 m por delante del
  hombro y con la palma hacia la vara, sin agarrarla. Con hombros a ±0,255 m y brazos de ~0,26–0,30 m,
  Tento no llega a poner la izquierda sobre la madera. Al clavar (`flag`) la vara va empinada, a
  40–50° de la vertical, con la derecha por encima del hombro.
- **No es un bastón** (restricción del GDD): nunca blanca, sin franjas rojas y blancas, y en `walk`
  no barre el suelo de lado a lado por delante del topo.

### 7.7 Restricciones de originalidad (GDD v1.1 §4, vinculantes)

Sin lámpara ni linterna, sin gafas (ni oscuras ni de ningún tipo, tampoco subidas al casco) y sin
bastón. No puede recordar a ningún topo conocido de videojuegos ni de animación. Cualquier
accesorio nuevo lo aprueba el director de arte antes de modelarlo.

## 8. HUD y UI

- **Concepto:** fichas y placas de madera pintada en crema sobre la escena, como piezas del mismo
  juego de mesa.
- **Placa:** fondo `ui_cream`, esquinas redondeadas de 16 px, contorno `ui_ink` de 4 px y sombra
  `ui_shadow` desplazada 0, 6 px. Imagen 9-slice.
- **Texto:** `ui_ink`. Fuente sans redondeada y gruesa con licencia OFL (por ejemplo Fredoka, Baloo 2
  o Nunito Black; la elige el artista-2d). Tiene que incluir `¡ ¿ ñ á é í ó ú` y, si es posible, `−`
  (U+2212). Si no tiene `−`, se usa `-`.
- **Tamaños a 1920 × 1080** (escalan con la ventana): valores del contador y del cronómetro 48 px;
  etiquetas 24 px; títulos de victoria y derrota 72 px; pistas de controles 26 px.
- **Iconos:** dibujados a 128 × 128, mostrados a 48–64 px. Formas sencillas con el contorno `ui_ink`
  de 6 px a 128 px. Mismos colores que su versión 3D.
  v1.4: el HUD los pinta a 48 px a 1080p, así que a 1280 × 720 quedan a **32 px**. Se importan con
  **mipmaps** y el `TextureRect` usa filtro lineal con mipmaps; sin mipmaps, reducir 128 → 32
  (factor 4) muestrea solo 2 × 2 píxeles y el contorno sale punteado. Cada icono se aprueba también
  a 32 px.
- **Acento:** `ui_accent` para la barra de «mantén R» y pequeños detalles. Nunca `fx_target`.
- **Colocación** según el GDD: contador arriba a la izquierda, cronómetro arriba a la derecha y
  pistas abajo en el centro. Márgenes de 32 px.
- **No es pixel art:** filtro lineal, sin `Nearest`.

## 9. Entorno

**Un diorama sobre una mesa.** El tablero está en la cara superior de un bloque de tierra con
césped. Los laterales del bloque enseñan el **corte de tierra en capas** (`pal_soil`,
`pal_soil_dark`, `pal_rock`), un guiño al mundo subterráneo del topo. Alrededor del tablero hay
algunos montículos de topera y matas de hierba. Debajo, la mesa de madera, y al fondo, desenfocados,
dos o tres objetos de escritorio gigantes (un lápiz, una regla, un dado) que dan la escala de
juguete. El entorno es más desaturado y de menos contraste que el tablero.

## 10. Convenciones técnicas comunes

- 1 unidad = 1 m. Origen de cada asset en el centro de su base (y = 0 en el punto de apoyo), salvo
  que el brief diga otra cosa.
- **Orientación:** el frente de los modelos mira a −Y en Blender, que en Godot es +Z
  (`Vector3.MODEL_FRONT`). El «norte» del tablero es +Y en Blender (−Z en Godot).
- Transformaciones aplicadas (escala 1, rotación 0) antes de exportar.
- Exportación glTF binario (`.glb`), con «+Y Up», materiales incluidos, sin cámaras ni luces.
- Nombres de fichero en `snake_case` e inglés. Fuentes en `art/source/…`, exportados en
  `game/assets/…`, como dice CLAUDE.md.
- **Coordenadas del tablero (convención de arte):** el centro del tablero 10 × 10 está en el origen.
  Ocupa x, y ∈ [−10, 10] en Blender. El borde sur está en y = −10. La celda de salida (fila −1,
  columna 4) tiene su centro en (x = −1, y = −11). Si la spec de programación fija otro origen, el
  diorama se mueve entero, porque es un solo objeto.
