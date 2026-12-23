# Guía de estilo — mobiliario_steampunk · v1.0

Versión 1.0 · T-625.1 · Director creativo (Johannes) · 2026-12-22
Manda sobre esta guía: `studio/IDENTIDAD.md` y la **Parte A** de `art/style-guide/minesweeper3d/style-guide.md`
(identidad DarkYneo, válida para todo proyecto: §A3 materiales, §A3.5 mate y aristas, §A4 paleta `dy_*`).
Esta guía solo **añade** reglas; no rebaja ninguna. La Parte B de Minesweeper (escala ×6,67) **no aplica**.
Referencias: `art/reference/mobiliario_steampunk/T-625.1-referencias.md`. Piezas: `art/plans/T-625-lista-piezas.md`.
Aspecto de la casa aprobado por el CEO (luz, cámara, ritmo y sonido): `art/style-guide/casa_steampunk/estilo_aprobado_v1.md`. En escena manda ese documento; la niebla de § 8 es solo para las hojas de presentación de muebles.

---

## 1. El estilo en una frase

**La casa de un ingeniero que lleva treinta años sin abrir las persianas.** Muebles domésticos victorianos de
roble, nogal y caoba ennegrecida, **remendados con tecnología de vapor que funciona de verdad**: tuberías que
calientan, manómetros que miden, engranajes que cierran. Nada es disfraz. Todo está usado, aceitado, quemado y
reparado con lo que había a mano.

### 1.1 Pilares

| # | Pilar | Qué significa en una pieza | Se rechaza |
|---|---|---|---|
| P1 | **Mueble primero, máquina después** | La silueta es la de un mueble real de 1880–1910 (Arts & Crafts, oficina victoriana, mobiliario de campaña). La tecnología ocupa **≤ 20 % de la superficie vista** | Un mueble que parece una caldera; engranajes cubriendo la madera |
| P2 | **Tecnología honesta** | Cada engranaje, tubo, válvula o manómetro tiene una función que se puede explicar en una frase (cierra, calienta, mide, eleva, avisa) y una conexión visible (eje, tubería, cable) | Engranajes pegados de adorno, tubos que no van a ningún sitio, relojes por todas partes |
| P3 | **El tiempo se ve** | Cada pieza cuenta su uso: dónde se apoyaban los codos, por dónde goteó la válvula, qué cajón se abre a diario | Muebles de catálogo, desgaste uniforme |
| P4 | **Planos, aristas y peso** | Patas cuadradas achaflanadas, cuarterones, molduras en escalón. Pesan: apoyan en el suelo con zócalo o patas gruesas | Formas hinchadas o redonditas (§A3.5), patas de alambre |
| P5 | **Mate y lúgubre** | Barniz cansado, metal oscuro que brilla solo donde se toca, cero colores de juguete | Latón dorado nuevo, cobre rosa, barniz de piano |

### 1.2 Período y vocabulario de formas
- **Base:** oficina y casa burguesa industrial, 1880–1910. Mesa de doble pedestal, bureau, vitrina de cuarterones,
  sillón orejero, ropero de dos puertas, baúl de campaña.
- **Línea:** recta. Patas **cuadradas con chaflán** (no torneadas); si hay torneado, perfil **en escalones**, sin
  bulbos. Paneles con cuarterón rebajado. Molduras con perfil de 2–4 escalones planos.
- **Esquinas de campaña:** cantoneras de latón empotradas y tiradores enrasados: lo más auténtico del período y lo que
  mejor encaja con P4.
- **Lo que pone el vapor:** tubería de cobre con racores, manómetros, válvulas de volante, cerraduras de rueda,
  husillos de elevación, cable de tela trenzada y bombillas de filamento.
- **Puente cyberpunk (DarkYneo):** la tecnología está **remendada**. Una correa de cuero en un tubo roto, alambre
  retorcido en una válvula, una funda de cable pelada, una pieza nueva que no casa con la vieja. Como mucho un
  acento emisivo frío o de tubo Nixie por estancia (§3.4).

---

## 2. Escala y medidas

- **1 unidad = 1 metro.** Escala humana normal (persona de referencia: 1,75 m, ojos a 1,62 m).
- Medidas ergonómicas de partida (la lista de piezas fija las de cada una, ±1 cm):

| Medida | Valor |
|---|---|
| Altura de tablero de escritorio y de mesa de comedor | 0,76–0,78 m |
| Altura de asiento de silla | 0,45–0,47 m; sillón 0,40–0,43 m |
| Hueco de rodillas de escritorio | ≥ 0,60 m de ancho y ≥ 0,60 m de alto libre |
| Encimera de cocina | 0,86–0,90 m |
| Altura de cama (al colchón) | 0,55–0,60 m |
| Profundidad de armario ropero | 0,58–0,62 m |
| Grosor de tablero macizo | 0,025–0,040 m |
| Lado de pata de mesa | 0,055–0,080 m (chaflán de 0,006–0,010 m) |
| Paso de puerta de la casa (para no hacer muebles imposibles) | 0,80 × 2,00 m: ninguna pieza de una sola malla tiene sus dos lados menores > 0,80 m y > 2,00 m a la vez |

---

## 3. Paleta de materiales

Albedos (el color final lo pone la luz). Se reutilizan los tokens del estudio y se añaden los `sp_*` justos.
Reglas de §A3.1: ningún no metal < sRGB 30 ni > 240; metales con `metallic` 1,0; sin metales intermedios fuera de
las transiciones de máscara. **Saturación HSV ≤ 35 % en todo albedo** salvo verdín (≤ 40 %) y emisivos.

### 3.1 Maderas

| Token | HEX | Uso | Rugosidad |
|---|---|---|---|
| `dy_wood_old` | `#4A3A2C` | **Roble ahumado**, la madera por defecto (masa de la pieza) | Barniz: 0,55–0,65 · madera desnuda: 0,75–0,88 |
| `dy_wood_rot` | `#2F2820` | Madera quemada, empapada o podrida; parte baja de patas en cocina y dormitorio | 0,80–0,92 |
| `sp_walnut` | `#3B2A1F` | Nogal: sillas, tableros de comedor, marcos | 0,55–0,85 |
| `sp_mahogany_black` | `#36201A` | Caoba ennegrecida: piezas de salón «de respeto» (vitrina, cama, sillón) | 0,55–0,80 |
| `sp_wood_worn` | `#7A6248` | Madera pulida por el uso en aristas, tiradores, brazos y canto delantero del tablero. **Nunca como masa**: solo por máscara de desgaste, ≤ 8 % de la superficie | 0,60–0,70 (pulida, no brillante) |
| `sp_wood_raw` | `#8C6E50` | Madera viva a la vista en astillas y golpes recientes (el claro de la madera). ≤ 2 % | 0,85–0,95 |

### 3.2 Metales (`metallic` 1,0)

| Token | HEX | Uso | Rugosidad |
|---|---|---|---|
| `sp_brass_aged` | `#8A7448` | **Latón envejecido**: masa de herrajes, remaches, esferas de manómetro, tubo neumático | 0,45–0,60 |
| `sp_brass_rubbed` | `#B39A5E` | Latón frotado por la mano: solo en aristas y zonas de contacto, por máscara | 0,30–0,40 |
| `dy_copper_old` | `#7A5B44` | **Cobre** de tuberías y calderines | 0,45–0,65 |
| `sp_copper_rubbed` | `#A8705A` | Cobre frotado en racores y codos, por máscara | 0,30–0,40 |
| `dy_iron` | `#8C8F93` | Hierro y acero: husillos, tornillos, flejes, bisagras | 0,40–0,65 |
| `sp_iron_blued` | `#3A3D42` | Hierro pavonado o pintado de negro: el hierro por defecto de la casa | 0,45–0,70 |

### 3.3 Capas no metálicas sobre metal (`metallic` 0, por máscara)

| Token | HEX | Dónde |
|---|---|---|
| Pátina de `dy_copper_old` | `#4F6B5E` | Verdín en cavidades, juntas de racores y bajo las gotas. ≤ 15 % de la superficie del metal |
| `sp_brass_tarnish` | `#3A3126` | Latón ennegrecido en huecos y alrededor de remaches (rugosidad 0,70–0,85) |
| `dy_rust` / `dy_rust_light` | `#6B3A1F` / `#9A5A2E` | Óxido del hierro, en tornillos, flejes y la parte baja; regueros hacia abajo |
| `dy_soot` | `#1C1D21` | Hollín encima de toda fuente de llama (lámparas de gas, fogón) |

### 3.4 Cuero, tela, vidrio y luz

| Token | HEX | Uso | Rugosidad / nota |
|---|---|---|---|
| `sp_leather_oxblood` | `#4A231C` | Cuero de sillones, tapetes de escritorio, correas | 0,60–0,80 |
| `sp_leather_black` | `#2A211C` | Cuero negro de sillas y baúles | 0,62–0,80 |
| `sp_leather_crack` | `#6E5440` | Fondo de las grietas y rozaduras del cuero (la flor perdida) | 0,85–0,95 |
| `dy_cloth_faded` | `#4C5560` | Tela de cama, cortinas, funda de cable trenzado | 0,75–0,95 |
| `dy_bone` | `#C9BFAE` | Esferas de manómetro, porcelana de tiradores, papel | 0,55–0,70 |
| Vidrio | transmisión, tinte `#C9BFAE` al 10 % | Esferas, vitrinas, ampollas | 0,05–0,15 + suciedad por máscara a 0,6 |
| `sp_light_filament` | `#FF9A45` | **Bombilla de filamento de carbono** (≈ 2.200 K). La clave cálida de la casa | Emisivo + luz |
| `sp_light_gas` | `#FFC27A` | Llama de gas con camisa (más blanca que el filamento): la segunda cálida, nunca enfrentada a la primera (§A2.1.2) | Emisivo + luz |
| `dy_light_moon` | `#7E9CC8` | El frío: rendija de persiana, claraboya | Solo luz |
| `sp_nixie` | `#FF6A1F` | Tubo Nixie o válvula de vacío encendida: **el acento tecnológico**, ≤ 1 por estancia, ≤ 2 % del encuadre | Solo emisivo, nunca albedo |

**Regla de acentos (§A4.3):** no hay neón magenta ni cian en esta línea. El acento de color saturado es el Nixie
naranja o una válvula; el frío lo pone la luz de luna.

---

## 4. Reglas de madera

### 4.1 Veta
1. **La veta sigue al tablón:** dirección de la veta = lado mayor de cada pieza de madera (patas en vertical, travesaños
   en horizontal, tablero a lo largo). Una veta cruzada en una pata es un error.
2. **Tablones reales:** tableros y paneles grandes se dividen en tablas de **0,10–0,22 m** de ancho, con veta y tono
   distintos (±6 % de valor) y junta visible.
3. **Roble con radios:** el roble lleva el brillo de radios medulares (manchas alargadas un 5–10 % más claras) en
   tableros y frentes. El nogal y la caoba no.
4. **UV con offset aleatorio por tabla** para que no se repita la misma mancha (rotación 0° o 180°, desplazamiento
   libre). Ninguna mancha reconocible se repite a menos de 1 m.
5. Cantos de testa (fibra cortada) con su propio tratamiento: anillos, más oscuros (−10 % de valor) y más rugosos (+0,1).

### 4.2 Juntas y construcción (se ven, porque cuentan que es real)
- **Cajones con cola de milano** visibles en el lateral al abrirse (en el piloto, normal horneada basta).
- Juntas entre tablas: ranura de **1–2 mm** (geometría en la silueta, normal en el resto), con suciedad dentro.
- Cuarterones: panel rebajado **6–10 mm** respecto al bastidor.
- Clavijas de madera (Ø 8–10 mm) en las uniones de caja y espiga de sillas y mesas.
- **Bisel real:** aristas principales con chaflán o bisel de **2–6 mm** (2 segmentos) en todo lo que se vea a < 3 m;
  normales ponderadas (`Weighted Normal`). Respeta §A3.5: el bisel suaviza el brillo, nunca la forma.

### 4.3 Desgaste de la madera (mínimo **cuatro** capas en cada pieza, por máscara)
| Capa | Dónde | Cifra |
|---|---|---|
| D1 Aristas pulidas | Canto delantero del tablero, brazos, tiradores, esquinas por donde se pasa | `sp_wood_worn`, banda de 5–25 mm en el 30–60 % de las aristas de contacto |
| D2 Barniz levantado | Superficies horizontales y zonas de calor (junto a tubos y lámparas) | Craquelado en placas de 3–15 mm; donde salta, madera desnuda con rugosidad +0,2 |
| D3 Astillas y golpes | Esquinas inferiores, cantos de puertas, patas a 0–0,20 m del suelo (escoba y botas) | ≥ 3 astillas por pieza (geometría si > 10 mm, si no normal), con `sp_wood_raw` dentro |
| D4 Suciedad por altura | Desde el suelo hasta 0,25 m y en todas las cavidades | `dy_grime` multiplicado, 30–60 % en la base |
| D5 Hollín | Partes altas sobre fuentes de llama | `dy_soot`, gradiente de 0,3–0,6 m |
| D6 Manchas de historia | Cercos de vaso, tinta, quemadura de cigarro, gotas de aceite bajo la tecnología | ≥ 2 por pieza con superficie horizontal |
| D7 Asimetría | Un tirador cambiado, una tabla más hundida, una pata calzada, un remache que falta | ≥ 1 por pieza, **obligatoria** |

---

## 5. Metales, cuero y motivos

### 5.1 Metales
- El metal **por defecto es oscuro** (`sp_brass_aged`, `sp_iron_blued`). El claro (`*_rubbed`) aparece **solo** donde
  una mano, un pie o una llave lo ha frotado.
- Tubería de cobre: **Ø 15, 22 o 28 mm** (calibres reales). Codos con racor de latón cada cambio de dirección;
  abrazadera atornillada a la madera cada **0,35–0,50 m**. Todo tubo entra y sale de algún sitio (suelo, pared, aparato).
- Manómetros: **Ø 50, 63 o 100 mm**; esfera `dy_bone` con escala dibujada (números inventados, sin marcas reales),
  aguja `dy_soot`, vidrio sucio. Uno de cada tres con el vidrio rajado o la aguja caída en cero.
- Fugas: bajo cada racor, una mancha (verdín o cal) que gotea hacia la madera y la oscurece.

### 5.2 Cuero
- Clavos de tapicero de latón (cabeza Ø 10–12 mm) cada **25–35 mm** en los bordes; faltan 1–3 en cada fila larga.
- Grietas en las zonas de apoyo (asiento, brazos, borde frontal del tapete) con `sp_leather_crack`; costuras con
  hilo abierto en algún punto. Pliegues de cuña (§A3.5.11), nunca almohadones hinchados.

### 5.3 Remaches, engranajes y tornillos (el motivo de la línea)
- **Remaches:** cabeza Ø 6, 9 o 12 mm, paso **40–80 mm** en hileras rectas. Cada 4–6 remaches, uno distinto
  (de otro tamaño, sustituido por un tornillo o que falta con el agujero oxidado).
- **Regla del engranaje honesto:** un engranaje solo aparece si engrana con otro o con una cremallera y mueve algo
  visible (pestillo, husillo, péndulo, contador). **Máximo un tren de engranajes por pieza**, siempre detrás de vidrio
  o en un hueco que lo justifique. Dientes reales (módulo 1–2 mm), nunca estrellas decorativas.
- Tornillos de cabeza ranurada con las ranuras **sin alinear**.

### 5.4 Prohibido en la línea
Engranajes pegados de adorno, gafas de aviador, sombreros de copa, relojes sin función, latón dorado o cobre rosa
nuevo, saturación > 35 %, neones magenta/cian, logotipos, marcas o textos reales (los rótulos son inventados y los
escribe narrativa), cualquier forma copiada de una obra existente.

---

## 6. Presupuestos técnicos (Godot 4.8 Forward+)

### 6.1 Clases de tamaño y triángulos

| Clase | Lado mayor | LOD0 (máx.) | LOD1 (≤) | LOD2 (≤) | Ejemplos |
|---|---|---|---|---|---|
| **XS** | < 0,25 m | 600 | 250 | — | Manómetro suelto, tirador, quinqué pequeño |
| **S** | 0,25–0,60 m | 3.000 | 1.200 | 400 | Mesita, lámpara de sobremesa, taburete |
| **M** | 0,60–1,30 m | 7.000 | 3.000 | 900 | Silla, sillón, cómoda, baúl, radiador |
| **L** | 1,30–2,30 m | 12.000 | 5.000 | 1.500 | Escritorio, mesa de comedor, cama, ropero, vitrina |
| **Héroe** (marcada en la lista) | cualquiera | +30 % sobre su clase | igual | igual | El piloto y una pieza por estancia |
| **Repetida** (≥ 4 en una sala) | — | −30 % sobre su clase | — | — | Silla de comedor |

- Presupuesto de una estancia amueblada: **≤ 120.000 triángulos** de mobiliario en LOD0 (dentro de los 300.000 del
  espacio cerrado de §A5.1).
- Los LOD los genera el importador de Godot; si la silueta se rompe (tubos, patas), se hacen a mano con sufijo `_lod1`.
- Contar triángulos **antes** de la fase de detalle (L-055).

### 6.2 Texturas y densidad de texel

Dos capas, para producir en serie con coherencia:

| Capa | Qué es | Resolución | Densidad |
|---|---|---|---|
| **Materiales compartidos** (§7) | Tileables PBR de madera, metal, cuero (albedo, normal, ORM) | 2.048² | **1.024 px/m** (la UV de un material compartido se escala a 2 m por tile) |
| **Mapa propio de la pieza** | Horneado de normal (de un alto con astillas, juntas y biseles), AO, curvatura y una máscara RGBA de desgaste (R aristas pulidas, G suciedad, B barniz levantado, A manchas) | XS/S 1.024² · M 1.024–2.048² · L 2.048² | ≥ **512 px/m** medidos sobre la pieza (comprobar con la herramienta de densidad de texel) |
| **Detalle de héroe** | Zonas que se miran a < 1 m (tapete, cerradura, esfera) | Isla propia en el mapa de la pieza o mapa de detalle tileable | ≥ **2.048 px/m** |

- Formato: PNG de 8 bits; normal en OpenGL (Y+), Non-Color; ORM empaquetado (R oclusión, G rugosidad, B metal).
- Fuentes editables guardadas (`.blend`, `.xcf`). Texturas externas solo **CC0** (Poly Haven, ambientCG), con su
  línea en la tabla de licencias del informe (enlace + licencia) y sin logos ni texto.

### 6.3 Nombres, carpetas, pivote, ejes y colisión

| Qué | Regla |
|---|---|
| Fuente | `art/source/3d/furniture_steampunk/<estancia>/<nombre>.blend` (`study`, `dining`, `kitchen`, `bedroom`, `misc`) |
| Exportado | `game/assets/models/furniture_steampunk/<nombre>.glb` |
| Texturas propias | `game/assets/textures/furniture_steampunk/<nombre>_{normal,orm,wear}.png` |
| Nombre | `snake_case` inglés: `<tipo>_<variante>_<madera>`, p. ej. `desk_pedestal_oak`, `chair_dining_walnut` |
| Objetos dentro del .blend | `<nombre>` (malla principal), `<nombre>_<parte>` si hay piezas móviles (`desk_pedestal_oak_drawer_c`), `<nombre>_lod1`, colisión `<nombre>-convcolonly` (sufijo de importación de Godot; ingeniería puede cambiarlo) |
| Unidades y ejes | Métrico, escala 1,0, transformaciones aplicadas. Z arriba en Blender (→ Y en Godot). **Frente hacia −Y de Blender** (= +Z en glTF/Godot) |
| **Pivote** | En el suelo (Z = 0). Piezas exentas: centro de la base. **Piezas de pared** (ropero, vitrina, aparador, estante, cama): centro del borde **trasero** de la base, con la cara trasera en Y = 0, para encajarlas contra la pared sin medir |
| Piezas móviles | Cajones, puertas y tapas como objetos aparte con su pivote en la bisagra o en el centro trasero del cajón, a 0° en reposo cerrado |
| Colisión | Convexa sencilla: **1–6 cajas** de ≤ 12 triángulos cada una que siguen el volumen general (hueco de rodillas, patas de silla como una caja). Nunca la malla visual |
| Materiales por pieza | ≤ **6** ranuras, todas de §7 |

---

## 7. Biblioteca de materiales compartidos (coherencia entre piezas)

Todas las piezas usan **los mismos materiales**, guardados en
`art/source/3d/furniture_steampunk/_library/sp_materials.blend` y, en Godot, como variantes de `dy_layered_grime`
(→ tech-artist). La pieza aporta solo su normal horneada, su AO y su máscara de desgaste; el material compartido
pone la madera, el metal y el cuero. Así 20 muebles parecen de la misma casa.

| Material | Base | Capas por máscara (canal de `_wear`) |
|---|---|---|
| `sp_oak` | `dy_wood_old` + radios | R → `sp_wood_worn` · B → barniz levantado · G → `dy_grime` · A → manchas |
| `sp_walnut` | `sp_walnut` | igual que `sp_oak` |
| `sp_mahogany` | `sp_mahogany_black` | igual que `sp_oak` |
| `sp_wood_burnt` | `dy_wood_rot` | G → hollín `dy_soot` |
| `sp_brass` | `sp_brass_aged` | R → `sp_brass_rubbed` · G → `sp_brass_tarnish` · A → verdín |
| `sp_copper` | `dy_copper_old` | R → `sp_copper_rubbed` · G → verdín · A → cal/gotas |
| `sp_iron` | `sp_iron_blued` | R → `dy_iron` · G → `dy_rust` · A → `dy_rust_light` en regueros |
| `sp_leather` | `sp_leather_oxblood` o `_black` (parámetro) | R → brillo de uso (rugosidad −0,1) · B → `sp_leather_crack` |
| `sp_glass` | Vidrio §3.4 | G → suciedad (rugosidad 0,6) |
| `sp_enamel` | `dy_bone` | G → `dy_grime`; esfera y números en decal |

Variación por instancia (§A3.2.6): en Godot, tono ±5 % y cantidad de suciedad ±20 % por `instance_shader_parameter`,
para que dos sillas iguales nunca se vean iguales.

---

## 8. Luz de presentación (hojas de contacto de Blender)

Hasta que exista el juego, las piezas se presentan en Blender sin interfaz con un **estudio fijo** igual para todas
(lo monta el piloto T-625.2 como `_library/sp_lightrig.blend` y se reutiliza):
- Fondo `dy_void`, suelo de tablas oscuro `dy_wood_rot`.
- Clave: una bombilla `sp_light_filament` desnuda a 1,9 m de alto y 1,2 m al frente-izquierda de la pieza.
- Contra: rendija fría `dy_light_moon` desde atrás-derecha, al 20–30 % de la clave.
- Niebla volumétrica ligera (densidad 0,02) para que se lea el cono. AgX, contraste alto.
- Prueba del negro (§A1): ≥ 25 % del panel de ambiente con L* < 12.

---

## 9. Checklist de autocomprobación del autor (antes de entregar)

Se marca en el informe, línea a línea, con la cifra medida.

1. [ ] **Medidas** dentro de ±0,01 m de la lista de piezas (caja envolvente con `prop_check.py`).
2. [ ] **Triángulos** de LOD0 por debajo del tope de su clase (§6.1); LOD1 y LOD2 existen o se justifica que los hace Godot.
3. [ ] **Pivote** en Z = 0 y en el centro de la base (o centro trasero si es de pared); transformaciones aplicadas; frente a −Y.
4. [ ] **Materiales** solo de la biblioteca §7, ≤ 6 ranuras; ningún albedo fuera de los rangos de §3; ningún no metal con rugosidad < 0,55 salvo el vidrio.
5. [ ] **Veta** en la dirección del lado mayor de cada tabla; tablas de 0,10–0,22 m en tableros.
6. [ ] **Biseles** de 2–6 mm en las aristas vistas; ninguna arista de 90° perfecta a < 3 m.
7. [ ] **Desgaste:** ≥ 4 de las capas D1–D7, incluida **D7 asimetría**; ≥ 3 astillas; ≥ 2 manchas si hay superficie horizontal.
8. [ ] **Tecnología honesta:** cada pieza técnica tiene función explicada en una frase en el informe; ≤ 20 % de la superficie; ≤ 1 tren de engranajes.
9. [ ] **Metal oscuro por defecto**; claro solo en zonas de contacto (≤ 25 % del metal).
10. [ ] **Densidad de texel** ≥ 512 px/m en el mapa propio y 1.024 px/m en los compartidos; héroe ≥ 2.048 px/m en sus zonas.
11. [ ] **Colisión** de 1–6 cajas convexas con el sufijo correcto.
12. [ ] **Nombres** en `snake_case` inglés; glb en `game/assets/models/furniture_steampunk/` más nuevo que su `.blend` (L-023).
13. [ ] **Hoja de contacto** con las vistas que pida el brief, con el estudio de §8.
14. [ ] **Prueba de la miniatura:** la pieza en gris a 320 × 180 se reconoce como lo que es (escritorio, silla…) y tiene un plan de 3 valores (§A3.5.8).
15. [ ] **Prueba de la esfera (§A3.5.12):** ningún contorno es un arco constante de > 40°.
