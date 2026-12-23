# GDD — El Cuarto de Abajo / The Downstairs Room (proyecto interno: minesweeper3d)

Versión 4.0 · Director creativo (Johannes) · Estudio DarkYneo · 2026-12-18 · Tarea T-546.2

## Cambios (changelog)

| Versión | Tarea | Qué cambia |
|---|---|---|
| **4.0** | T-546.2 (cierra M1) | **Tento es el protagonista en todo el cuerpo.** La Parte T de la spec (T-381, T-393; D-052 a, D-053 a, D-054 a, D-055 a, D-060 a) pasa al GDD: vara para sondear, caída en la derrota, lata vacía en la primera victoria, deuda que nunca baja, bandera lanzada, 1,25 m/s. El protagonista anterior y todo lo suyo pasan al **anexo A «Aparcado»**. El §9 se marca con las tareas que demuestran cada casilla. Se quitan las tachaduras: el historial vive en esta tabla y en el anexo |
| 3.0–3.3 | T-145.2, T-145.6, T-255, T-278 | Protagonista sustituido (ahora en el anexo A); el buscaminas pasa a ser el primer puzzle de un juego más grande |
| 3.3 → aviso | T-365 (CEO, 2026-12-17) | Vuelve Tento; el cuerpo seguía con el texto antiguo hasta esta versión |
| 2.0–2.0.1 | T-037.1, T-037.8 | Rehecho sobre `studio/IDENTIDAD.md`: sótano de apuestas, luz de cine, cámara al hombro, glifos 3D, Tento realista y cojo |
| 1.x | T-001, T-001b | Diorama de juguete (superado) |

No hay copia aparte del v3.3: la costumbre del repo es el historial dentro del fichero. El texto completo del v3.3 se puede recuperar de la conversación de T-546.2 o del respaldo que guarde el Productor.

**Fuentes que mandan:**
- Identidad: `studio/IDENTIDAD.md` (orden del CEO del 2026-12-14).
- Detalle de reglas, tiempos y claves: `design/specs/minesweeper3d/T-003-core.md` (v2.11). **Donde este GDD y la Parte T de la spec choquen, manda la Parte T**, y se corrige este documento.
- Texto de juego: `design/narrative/minesweeper3d/ui_text.json` (v2.7).
- Referencias de tono: `design/reference/minesweeper3d/T-037.1-referencias.md`.
- Estado de hitos: `design/plans/T-546-estado-hitos.md`.

## 1. Concepto

**Eres Tento, un topo cojo, el lote 0417 de *Empeños El Regreso*, que paga su deuda despejando a golpe de vara de hierro, losa a losa, el suelo minado del sótano de una casa de apuestas mientras arriba apuestan a si vuelve a salir.**

Es un buscaminas en 3D y en tercera persona. Las reglas lógicas son las del género. Lo nuevo es estar **dentro** del tablero, a ras de suelo y casi a oscuras.

**Premisa (guía de tono; en el juego solo se insinúa con lo que se ve y se oye):** bajo una tienda de empeños de una ciudad de neón hay un cuarto de azulejos con el suelo de baldosa hidráulica. Cada noche la casa entierra quince cargas de percusión bajo las losas y baja a Tento por la compuerta, con una deuda de **3.112 fichas**. Las pantallas de la pared muestran las cuotas. Tento ya ha bajado otras veces: la primera vez una carga le destrozó la pierna izquierda, y desde entonces la arrastra. Sigue bajando porque cada ronda ganada le **acerca** a pagar, aunque los intereses se encargan de que nunca llegue (§6.4), y porque nadie lee el suelo como él.

Cuando la vara da un «toc» seco en una losa segura, Tento siente un temblor que le dice **cuántas** cargas hay alrededor, pero no dónde. La casa tiene sensores bajo el suelo y, para que el espectáculo se entienda, proyecta esa cifra en el aire: es el número que ve el jugador. El público ve lo mismo que tú.

En este documento, «mina» es el término de reglas para la carga.

## 2. Pilares

1. **Se lee en la oscuridad.** Todo lo que el jugador necesita para deducir (números, banderas, losa objetivo, minas al perder) emite luz propia o recibe una luz puesta a propósito. Nunca se resuelve iluminando la sala de forma plana. Si algo no se lee, es un error; si la sala se ve plana, también.
2. **Un cuerpo que pesa.** Moverte, orientarte y mirar alrededor forma parte de jugar. La cojera, la vara, el tamaño de Tento frente a la sala y la cámara pegada al hombro hacen que cada losa cueste un esfuerzo físico. **El peso está en la animación, nunca en el control:** la respuesta a la entrada es inmediata.
3. **Lógica justa.** Después de generar el tablero no interviene el azar. El primer sondeo siempre abre zona. Las reglas no tienen excepciones ocultas.
4. **Ronda corta, corte seco.** Una ronda dura pocos minutos. La derrota es un montaje de cine de 1,35 s, no una escena, y reiniciar tarda menos de 1 s en cualquier momento.
5. **Cada plano aguanta una captura.** A cámara de juego, cualquier fotograma tiene que poder ir a una tienda: material creíble, luz con intención y un personaje que actúa.

**Por qué en 3D:** los pilares 2 y 5 no existen en 2D. El 3D es un plató pequeño y cerrado (una sala, un personaje y cinco props principales) donde todo el presupuesto de detalle va a lo que la cámara cercana ve.

## 3. La sala

### 3.1 Qué lugar es

**«El Cuarto de Abajo»:** el sótano de una tienda de empeños, convertido en foso de apuestas. Es pequeño, cerrado y húmedo. Planta y medidas reales: `plano-sala` (T-381).

- **Suelo (el tablero):** 10×10 **baldosas hidráulicas** antiguas, de cemento prensado con dibujo geométrico de dos o tres pigmentos gastados. Hay grietas, esquinas saltadas, manchas de humedad y polvo de carbón. El dibujo es original del estudio y sirve para orientarse: las cuatro losas centrales forman una roseta y el resto repite un motivo que cambia de orientación por cuadrante.
- **Borde:** entre el tablero y las paredes corre una **canaleta de desagüe** de 1 m de ancho con rejilla de hierro. Es infranqueable (escalón de 0,3 m y tope invisible) y nunca se pisa.
- **Paredes:** azulejo blanco de baño hasta media altura, amarillento y con juntas negras; por encima, ladrillo con salitre. Cables grapados, una tubería que gotea, carteles de apuestas despegados.
- **Techo:** forjado con vigas, a **16 m de juego** (≈ 2,4 m en la ficción). Lo que hay por encima de la bombilla queda casi negro. De esa oscuridad baja el gancho de la primera victoria (§6.4).
- **Pared sur, la entrada:** una **compuerta de rejilla** a ras de suelo, en la celda (fila −1, columna 4). Tento entra por ella en cada ronda.
- **Pared norte, las pantallas:** cuatro o cinco **monitores CRT** apilados en una estantería, con cuotas, el libro de la deuda, el plano de la cámara de vigilancia y nieve. Arriba, en una esquina, la **cámara de vigilancia** con su piloto rojo.
- **Pared este, la rendija:** un **respiradero a ras de calle** con lamas. Por él entra el neón rosa sucio de un cartel, el sonido de la lluvia y, a veces, el barrido de los faros de un coche.

### 3.2 Escala

1 u = 1 m de juego; losa de 2 m; Tento ocupa **1,4 m de juego**. Una baldosa hidráulica real mide 20–30 cm, así que **el mundo se construye a escala ×6,67**: Tento equivale a ≈ 21 cm, un topo grande en un cuarto hecho para personas. Todos los props de la sala (bombilla, monitores, tuberías, tornillos de la rejilla, la lata 0417) se modelan a su tamaño real multiplicado por 6,67. Es la sensación de Little Nightmares que pide el CEO.

### 3.3 De dónde sale la luz

La sala tiene **seis fuentes, todas visibles o justificadas**. Nada más ilumina la sala (el contraluz de personaje permitido no la toca: «Decisiones T-037.8», D1).

| # | Fuente | Color y carácter | Función de juego |
|---|---|---|---|
| L1 | **Bombilla desnuda** colgada del centro del techo | Cálida (≈ 2700 K), sombras duras. Oscila ±0,5° con un periodo de unos 4 s: las sombras respiran | Luz principal; da el volumen |
| L2 | **Foco de seguimiento de la casa**, en un riel junto a la cámara de vigilancia | Frío, blanco azulado, cono estrecho. Proyecta el gobo de la losa objetivo | Ilumina a Tento desde arriba y detrás, y **marca la losa objetivo** (§6.2) |
| L3 | **Monitores CRT** de la pared norte | Verde y azul, parpadeo de barrido | Relleno frío y débil; cuentan la apuesta y la deuda |
| L4 | **Respiradero** de la pared este | Neón rosa magenta en rayos, a través de la niebla | Contraluz de color y profundidad |
| L5 | **Números** de las losas abiertas | Cubos 5×7 emisivos, color propio por número (§6.6) | Lectura; iluminan un poco la losa de debajo |
| L6 | **Banderas** | Hilo de neón roto que late | Lectura de banderas (§6.3) |

- **Niebla volumétrica** baja en toda la sala, más densa junto al suelo y en los rayos del respiradero.
- **Zonas negras de verdad:** esquinas, techo y parte baja de las paredes lejos de L1. Las losas tapadas lejos de la bombilla se ven por su borde y por el reflejo del polvo.
- **Postproceso de cine:** grano, aberración cromática ligera en los bordes, viñeteado, bloom solo en neón y pilotos, y filtro CRT en la vista «Mirar» y en las pantallas (T-037.13).
- **Oscuro sí, ilegible no.** La zona jugable no puede bajar de la luminancia que fija la guía de estilo; hoy hay zonas con L* ≈ 1 (T-388, abierto para M3).
- Valores exactos: guía de estilo (`art/style-guide/minesweeper3d/`) y look-dev (T-037.11).

## 4. Tono y personaje

### 4.1 Tono

Lúgubre, silencioso y tenso, con **humor negro seco** a lo Tarantino: el público de arriba se ríe, las pantallas cambian las cuotas cuando Tento duda, la casa le cobra hasta cuando gana, y en la ronda siguiente Tento vuelve a entrar por la compuerta como si nada. **Sin gore ni muerte en pantalla:** la derrota es una caída, un fogonazo y un corte a negro; al volver la imagen Tento está tumbado, vivo y tiznado. Público **+12**.

**Referencias de tono (no de copia):** la iluminación y la escala de los platós de Little Nightmares; los sótanos táctiles de Jan Švankmajer; los rótulos de capítulo, los cortes secos y el humor negro de Tarantino; el neón sucio y los CRT del cyberpunk.

### 4.2 Tento

Nombre en código: `mole` (`mole.gd`, `MoleController`; L-011, spec T.1). Modelo: `tento_v31.glb` (T-376).

- **Especie y lectura:** **topo europeo realista**, erguido sobre las patas traseras, **encorvado**, sin cuello visible y con los hombros muy anchos. Mide **1,4 m de juego** (≈ 21 cm en la ficción). No es una mascota: se mueve como un animal viejo y cansado que ha aprendido a andar a dos patas.
- **Pelaje:** negro grisáceo, corto y aterciopelado, que cambia de tono según hacia dónde va el pelo. **Pelo de verdad en el motor** (64 capas en juego, 128 en cine; T-037.7). Imperfecciones obligatorias: calvas por roce del arnés, una cicatriz sin pelo en el muslo izquierdo, pelo apelmazado en la barriga y polvo de carbón en el lomo.
- **Hocico:** rosado y desnudo, piel arrugada, punta húmeda y **vibrisas** largas, una rota. Es el rasgo más expresivo: olfatea, tiembla y apunta hacia la losa objetivo.
- **Ojos:** diminutos, casi escondidos en el pelo, con un brillo húmedo que les da L1 o L2. No emiten luz. El tema es el tacto: **ningún chiste sobre la vista.**
- **Manos de pala:** enormes, rosadas, piel cuarteada, garras largas y gastadas, una partida, tierra bajo las uñas. Sujetan la vara.
- **La cojera (rasgo de historia):** la **pierna izquierda** quedó rígida tras la carga de su primera ronda. La rodilla casi no se dobla y el pie va girado hacia dentro. Al andar **la arrastra**. Cuenta la historia sin un solo texto. La **férula** de alambre y trapo sigue en diseño pero **sin modelo**: reservada para M3.
- **La vara:** varilla de hierro oxidada, punta afilada, mango envuelto en cinta. **La usa de muleta en la mano derecha** (la contraria a la pierna mala) y con ella **sondea** (§6.3). Cada sondeo le deja un instante apoyado solo en la pierna buena: es el pilar 2 hecho gesto.
- **Lo que lleva:** un arnés de cuero viejo cruzado al pecho, un **carcaj de lata a la espalda con 3 banderas** (decorativo, nunca se vacía) y una **etiqueta de la casa** al cuello con un cordel (precinto de plomo y cartón con el código 0417). Nada de casco de obra, chaleco ni colores de juguete.
- **Siempre actúa** (regla 3 de la identidad): reposo con olfateo (§10), nunca quieto del todo.
- **Restricciones de originalidad (vinculantes):** sin lámpara ni linterna en la cabeza, sin gafas oscuras, sin bastón blanco. No puede recordar a ningún topo conocido de videojuegos o animación ni a ningún personaje de Little Nightmares (nada de chubasquero, sombrero ni máscara).

### 4.3 Por qué está ahí

Por deuda y por oficio. La casa no le encierra: le paga poco y le cobra mucho. Es la clave del humor negro: Tento es un profesional cansado en un trabajo absurdo, no una víctima llorosa. Se cuenta solo con lo que se ve y se oye: la etiqueta al cuello, la cojera, las cuotas, el libro de la deuda que vuelve a subir y el murmullo de arriba.

## 5. Bucle principal

```
Entrar por la compuerta → andar cojeando a ras de suelo → encarar una losa → leer los números cercanos
   (si hace falta, mantener «Mirar» para ver la sala desde la cámara de vigilancia)
   → sondear con la vara o lanzar una bandera → ¿mina? caída, fogonazo y negro : ¿todas las seguras abiertas? la casa paga (y cobra intereses) : repetir
Victoria / derrota → R → ronda nueva (< 1 s)
```

## 6. Reglas

### 6.1 Tablero
- 10×10 losas de **2 m × 2 m**, con junta visual de 0,1 m. Campo de 20 × 20 m con **15 minas**: 85 losas seguras.
- La canaleta infranqueable rodea el tablero (§3.1). Tento no puede salir ni caerse.
- **Entrada:** la compuerta de la celda (fila −1, columna 4). Tento empieza en ella mirando al norte. Al reiniciar, la ronda arranca con Tento ya dentro y de pie en `idle`; nunca hay que esperar a que entre.

### 6.2 Casilla de Tento y losa objetivo
- La casilla de Tento es la celda que contiene su centro. Puede ser la entrada.
- La **losa objetivo** es siempre **una de las 8 vecinas**, elegida por la orientación de Tento redondeada a 8 direcciones (sectores de 45°). **La losa que pisas nunca es la objetivo.** Rango de la punta: 1,05–3,05 m del centro de la casilla.
- Si la vecina cae fuera del tablero, no hay objetivo: no se marca nada y las acciones no hacen nada.
- **Cómo se marca (T-079k, T-079t):** el foco L2 proyecta sobre la losa un **gobo frío #BFD8E6** de bordes blandos que respira ±8 % a 0,5 Hz, con **4 esquinas en L** de cian apagado y derrame suave sobre la baldosa, la niebla y el borde de Tento cuando está encima (luz proyectada, no línea). Al sondear parpadea 2 ticks como un neón defectuoso. Regla: **frío = mirar, cálido = marcado**. El gobo pasa de losa en losa en 0,08 s. **Con bandera:** pasa a ámbar y avisa de que no se puede sondear.
- Tento gira hacia donde se mueve y conserva la orientación al soltar. Un toque corto de dirección gira casi sin desplazar. El giro del cuerpo es rápido: ni el peso ni la animación retrasan la orientación (pilar 2).

### 6.3 Acciones

**Sondear con la vara (D-053 a; spec T.3).** Tento alza la vara y golpea la losa objetivo con la punta; después acerca el hocico para escuchar. Clip `probe` de 12 f (0,40 s); **la losa se resuelve en el impacto, f3 = 0,10 s**; la vara entra a 43° de la vertical y la punta llega a **0,95 m** (lo que falta al clip lo cubre un empuje de raíz de 0,15–0,45 m). La losa se captura al pulsar. Resultado:
- **Número 1–8:** aparece flotando (§6.6).
- **0:** se abre en **cascada**: abre sus 8 vecinas y sigue por cada losa nueva con 0. La cascada **también abre las losas con bandera que encuentre** (por fuerza son seguras) y les quita la bandera. El contador se actualiza.
- **Mina:** derrota (§6.4).
- Sondear una losa con bandera o ya abierta no hace nada: suena un «bloqueado», golpe seco y corto de la vara contra el bordillo.

**Poner bandera: se lanza (T-392, D-060 a; spec T.8).** Tento saca una bandera del carcaj con la mano derecha, la **lanza en arco por encima del hombro derecho** y se clava en la losa con un golpe seco; vibra y se queda torcida 2° (imperfección). Un gesto de oficio, sucio y sin cortesía.
- Clip `flag_throw` de 16 f: agarra en f3, **suelta en f7 (0,233 s)**. Vuelo de 0,45–0,60 s según la distancia.
- **La losa pasa a bandera en el impacto, no antes** (0,68–0,83 s; típico 0,73 s), con un parón de impacto de 0,05 s y una vibración de 8 Hz (ζ 0,20) que se corta a 0,4 s.
- Durante el vuelo Tento puede andar, pero no sondear ni lanzar otra. El carcaj vuelve a 3 banderas a los 0,60 s de pulsar.
- **Quitar bandera no cambia:** clip `flag`, la vara la arranca de la junta.
- El número de banderas no tiene límite. La bandera es una varilla con un trapo rojo y un estarcido de pintura gastada en la losa, con un **hilo de neón roto que late** (un ciclo cada 2 s). Sobre una losa abierta no hace nada.

**Pisar no destapa nada.** Se puede caminar por cualquier losa. Las cargas son de percusión y solo saltan con un golpe seco en punta, como el de la vara. Las patas anchas de Tento y su pie arrastrado reparten el peso.

### 6.4 Primer sondeo, losa que se abre, victoria y derrota

- **Primer sondeo:** las minas se colocan al hacerlo, al azar y de forma uniforme, entre las losas que no son la objetivo ni sus 8 vecinas. El primer sondeo siempre es un 0 y abre zona. Poner banderas antes está permitido y no afecta a la colocación.
- **Tento sobre una losa que se abre:** solo pasa por cascada, que nunca abre minas. La tapa baja 0,05 m y la superficie sigue caminable a la misma altura. Tento no se mueve ni cae.

**Victoria (D-054 a; spec T.5).** Se gana con las **85 losas seguras abiertas**. El cronómetro se para, las minas que falten reciben bandera sola (0,45 s), el contador pasa a 0 y aparece el panel con el tiempo (0,8 s). Suena un timbre arriba y la compuerta se entreabre con una franja de luz blanca.
- **Tento no celebra:** clip `victory` (36 f, 1,2 s) con **dos golpes de vara** contra el suelo en f9 y f18, cada uno con sonido y polvo; después se apoya en la vara (`victory_loop`).
- **La deuda nunca baja:** en el libro de la pantalla sale **PAGA +40 → DEBE 3.072** y, a los 1,4 s, **INTERESES +52 → DEBE 3.124**. Ninguna ronda cierra con menos deuda que al empezar (T-384). Es el chiste del juego, y se cuenta sin una palabra.
- **Primera victoria: la casa cobra (T-383, T-509).** Solo la primera vez: a 1,2 s baja del techo un **gancho oxidado con la lata 0417 abierta y vacía**, se para delante de Tento a 2,6 s con un golpe metálico, Tento levanta el hocico hacia ella **sin tocarla**, y a 3,1 s sube vacía y se pierde en la oscuridad. **Tento no recibe nada: solo debe menos.** Nada se monta en su cuerpo. La segunda victoria no baja gancho.
- R durante la bajada borra gancho y lata en ese frame.

**Derrota: cae y queda tumbado (D-052 a, D-036 a; spec T.4).** Se pierde al sondear una mina. El montaje es de cine, en este orden (t = 0 en el impacto de la vara):

| t (s) | Qué pasa |
|---|---|
| 0,00 | Tento empieza a **caer** hacia delante (clip `defeat`, 15 f); la vara se le escapa de la mano. Cronómetro parado; control bloqueado salvo R |
| 0,35 | **Fogonazo** blanco de 0,1 s en la losa y golpe sordo. Pilla a Tento en el contacto con el suelo, boca abajo (~~a media caída~~ T-577: ver T-003 v2.13 T.4.1 — boca abajo, contacto f10) |
| 0,45 | **Corte seco a negro**, con pitido de oído. La caída se termina dentro del negro (montaje, no animación) |
| 0,65 | Dentro del negro se revelan las minas y las banderas mal puestas |
| 0,85 | **Vuelve la imagen** con un fundido de 0,25 s: humo y polvo, la bombilla balanceándose fuerte, cargas en rojo apagado, banderas erróneas con una cruz y Tento **tumbado boca abajo**, tiznado e inmóvil, la vara a un palmo de la mano |
| 1,35 | Mensaje de derrota (`defeat_01..03`, sin repetir el anterior). Las pantallas cambian las cuotas. Se queda hasta R |

- **Sin tos, sin respiración audible, sin gesto (D-055 a).** La tos solo existe como texto en el rótulo de las pantallas (`crt_ticker_17`, «CUOTAS SUJETAS A TOS»).
- Plano fijo de derrota (T-132).
- **Minas a la vista:** al revelarse, la tapa se levanta y se ve la carga: una lata de conserva oxidada con un fulminante encima. Se lee como «explosivo» de un vistazo, sin detalle anatómico ni restos.

### 6.5 Reinicio, HUD y pausa

- **Tras ganar o perder:** R reinicia al instante, aunque la secuencia no haya terminado (también dentro del negro).
- **Durante la ronda:** hay que **mantener R 0,6 s**. Una barra circular muestra el progreso.
- Al reiniciar: tablero nuevo, todo tapado, Tento de pie en `idle` en la compuerta, cronómetro a 0:00, contador a 15, carcaj en 3, sin bandera en vuelo, sin gancho ni lata, sin restos de negro ni fogonazo. **Reentrada:** el ciclo ganar → R → perder → R → ganar da siempre la misma secuencia (D-058 a).
- **HUD:** arriba a la izquierda, minas restantes (15 − banderas; **puede ser negativo**, «−2»); arriba a la derecha, cronómetro mm:ss que arranca con el primer sondeo, se para al ganar o perder y tiene tope en 99:59; abajo en el centro, pista de controles hasta el primer sondeo de la sesión. Estilo de sobreimpresión de cámara de vigilancia: tipografía de código de tiempo, blanco roto, sin paneles, pequeño y en las esquinas.
- **Pausa:** Esc para el cronómetro y libera el ratón. Texto «Pausa · Esc: seguir · Q: salir», más el interruptor del temblor de cámara. No hay más menús.
- **Deseable, no bloquea:** al empezar cada ronda, un rótulo de capítulo a lo Tarantino («Ronda 3», con un subtítulo seco) aparece 1,2 s. **Nunca bloquea el control** ni retrasa el reinicio.

### 6.6 Números flotantes

Los números flotan en vertical sobre cada losa, son 3D y giran sobre sí mismos como las monedas de un plataformas, sin romper el pilar 1:

- **Forma (T-114, T-122, T-123):** **glifos de cubos 5×7**, estilo rótulo de LEDs, de **0,9 m de alto**. La **tapa delantera de cada cubo emite con el color del número** y los laterales son de chapa oscura. Entre cubos hay un hueco y cada cubo sobresale un poco distinto (imperfección). Un color único por número, fijado en la guía de estilo. Medidas en la spec V.7.
- **Posición:** de pie, centrado sobre la losa, con la base a **0,5 m** del suelo. Sube y baja ±0,04 m con periodo de 3 s, desfasado por losa.
- **Dos caras:** dos glifos espalda con espalda, nunca uno en espejo. Media vuelta también se lee.
- **Giro frenado:** ω(φ) = 45°/s + 255°/s · |sen φ|, con φ = ángulo entre la cara del glifo y la dirección horizontal a la cámara. Una vuelta cada ≈ 2,2 s y ≈ 70 % del tiempo a menos de 45° de la cámara. Aceptación: ≥ 65 % del tiempo legible y ninguna pausa completa.
- **Luz:** emite su color, con bloom, e ilumina un poco la losa de debajo (L5).
- **Losa con 0:** sin glifo; abierta y oscura.
- **Al aparecer:** sube desde la losa en 0,15 s con un parpadeo de encendido. En cascada se encienden en cadena siguiendo la onda.
- **No tapan la vista:** a menos de 1,5 m de la cámara se vuelven transparentes al 30 %.
- **Cuando Tento lo cruza:** se disuelve con ruido hasta el 15 % y el color sigue en el suelo («Decisiones T-037.8», D2).
- **En «Mirar» (§7.3)** dejan de girar y miran a la cámara.

## 7. Cámara

### 7.1 Cámara de juego: sobre el hombro, muy cerca
- **Tercera persona por encima del hombro derecho** de Tento. Pivote a **1,05 m** (`plano-sala`, T-381), desplazado 0,45 m a la derecha para que Tento no tape la losa objetivo.
- **Distancia:** 2,4–4,5 m con la rueda. **Inicial: 3,2 m.**
- **Inclinación:** 10°–50°. **Inicial: 25°.**
- **Campo de visión vertical:** 50° (lente de cine «normal»).
- **Colisión:** brazo con muelle contra paredes, techo y estantería; se acerca a Tento antes de cortar a través de nada.
- **Realismo sin mareo:** la cámara sigue la pelvis filtrada, **no** la cabeza, para que el balanceo de la cojera no la sacuda. Temblor de cámara al hombro muy leve (±0,3°), desactivable en la pausa.
- El ratón la gira con el cursor capturado. El movimiento es relativo a la cámara.

### 7.2 Por qué se sigue pudiendo deducir con la cámara cerca
Con la cámara a 3,2 m y 25° se leen las losas abiertas de unas **4–5 filas por delante y 2 a cada lado**: el 5×5 alrededor de Tento, que es lo que pide casi cualquier deducción. Un glifo de 0,9 m a 10 m ocupa unos 110 px de alto a 1080p. Lo que falta lo cubren tres recursos:
1. **Los números emiten luz** (§6.6).
2. **La rueda** aleja hasta 4,5 m y sube hasta 50°.
3. **La vista «Mirar»** (§7.3).

**Sin linterna:** rompería la restricción de originalidad (§4.2) y convertiría la oscuridad en fondo plano. Los números y el foco ya iluminan lo que importa.

### 7.3 Vista «Mirar» (cámara de vigilancia)
- **Mientras se mantiene** Tab (o la rueda pulsada, o el gatillo izquierdo), la imagen **corta en seco** al plano de la cámara de vigilancia de la esquina norte: picado de unos 60°, tablero entero, filtro CRT (barrido, grano, aberración y piloto «REC»).
- Los glifos dejan de girar y miran a la cámara. Se ven Tento, el gobo y las banderas.
- **Mientras se mira, Tento no se mueve ni actúa** y **el cronómetro sigue corriendo**: es una ayuda con coste.
- Al soltar, corte seco de vuelta, en la misma posición. Cortes, no transiciones: montaje de Tarantino.

## 8. Controles

| Acción | Teclado y ratón | Mando (deseable) |
|---|---|---|
| Moverse | WASD | Stick izquierdo |
| Girar cámara | Ratón | Stick derecho |
| Zoom | Rueda | LB / RB |
| Mirar (mantener) | Tab o rueda pulsada | Gatillo izquierdo |
| Sondear | Clic izquierdo o Espacio | Botón sur (A / ✕) |
| Bandera (lanzar / quitar) | Clic derecho o F | Botón oeste (X / □) |
| Reiniciar | R (mantener en ronda) | Botón norte (Y / △) |
| Pausa | Esc | Start |

**Velocidad (spec T.2, medida en T-037.18):** techo de **1,25 m/s**, siempre andando con cojera, sin trote, carrera ni salto. Dos marchas: **0,65 m/s** lenta y **1,25 m/s** rápida (umbral 0,91 m/s); con el mando, el stick cuantizado elige la marcha (T-037.A6h). Cruzar el tablero de sur a norte (20 m) lleva **~16 s**: es la cojera, no un fallo (pilar 2). Al parar, Tento clava la vara (`stick_plant`).

**El peso no está en el control:** la entrada responde en el mismo fotograma, el giro es rápido y la vara se alza al instante. El carácter de Tento vive en la animación y en el techo de velocidad, nunca en un retraso de la entrada.

**Las reglas de la §6 no se tocan sin pasar por dirección creativa.** Los valores de cámara y velocidad los ajusta el game-designer en `board.json` (L-011: datos y código en la misma tarea).

## 9. Alcance del MVP (lista comprobable)

Cada casilla marcada cita las tareas que la demuestran (`production/backlog.md`). Lo que no está marcado sigue abierto. La verificación de punta a punta del bucle es T-546.3 (M2).

- [x] Sala cerrada completa: baldosa hidráulica, canaleta, cuatro paredes, techo, compuerta, pantallas y respiradero, sin vacío ni horizonte desde ninguna posición de cámara. **T-037.4** (`dark_room.tscn`), **T-037.11** (look-dev), **T-037.A2** (texturas), **T-381** (`plano-sala`, nicho); la sala vive en Godot (D-008).
- [x] Las seis fuentes de §3.3, con niebla volumétrica, zonas negras y postproceso de grano, aberración y viñeteado. **T-037.4**, **T-037.11**, **T-037.7** (niebla), **T-037.13** (CRT).
- [ ] Legibilidad de la zona jugable a oscuras (pilar 1): hoy hay zonas con L* ≈ 1. Abierto en **T-388** (M3).
- [x] Tablero de 10×10 con 15 minas, colocadas en el primer sondeo y excluyendo la losa objetivo y sus 8 vecinas. **T-013** (39/39 tests), **T-014**.
- [x] Tento realista con pelo, imperfecciones, cojera de la pierna izquierda que arrastra, vara de muleta, carcaj y etiqueta. Controlable, con colisión contra la canaleta, empieza en la compuerta. **T-037.A9**, **T-037.A10d**, **T-037.A11**, **T-376** (`tento_v31`), **T-381**.
- [ ] Férula de la pierna izquierda: sin modelo, reservada para M3.
- [x] Clips: reposo con olfateo (`idle_sniff_add`), andar cojeando lento y rápido con arrastre, `stick_plant`, sondear, lanzar y quitar bandera, victoria y derrota con sus bucles. **T-376**, **T-381**, **T-392.3** (`flag_throw`).
- [x] Primera victoria: baja el gancho con la lata 0417 vacía, se para, sube; nada en el cuerpo de Tento. **T-383**, **T-385** (golpe de lata), **T-509** (lata v2).
- [x] Deuda que nunca baja: PAGA +40 → DEBE 3.072 → INTERESES +52 → DEBE 3.124. **T-384**.
- [x] Losa objetivo marcada con el gobo frío y las esquinas en L, ámbar con bandera, sin objetivo fuera del tablero. **T-079k**, **T-079t**.
- [x] Sondear con la vara: número, cascada de 0 (que también abre las banderas que encuentre) o mina. **T-013**, **T-155d**, **T-381** (vara, D-053 a).
- [x] Lanzar y quitar banderas; las losas con bandera no se pueden sondear. **T-392**, **T-413**, **T-415** (D-060 a).
- [x] Números 3D flotantes de cubos 5×7, de dos caras y con giro frenado, con color propio por número. **T-114**, **T-122**, **T-123**.
- [x] Cámara sobre el hombro con zoom, límites de inclinación y colisión contra la sala. **T-037.4**, **T-381** (pivote 1,05 m).
- [x] Vista «Mirar» mantenida con el tablero entero, que bloquea la acción y no para el cronómetro. **T-037.4**.
- [x] Victoria con autobanderas, pago en pantallas, mensaje y tiempo. **T-383**.
- [x] Derrota con caída, fogonazo, corte a negro de 0,4 s, minas visibles, banderas erróneas marcadas y Tento tumbado, sin tos. **T-132** (plano fijo), **T-383**.
- [x] Reinicio con R (instantáneo al terminar, mantenido en ronda) en menos de 1 s, con reentrada limpia. **T-383** (D-058 a), **T-415**.
- [x] HUD con contador de minas (admite negativos) y cronómetro mm:ss, en estilo de vigilancia. **T-037.10**, **T-049e** (fuentes), **T-049b** (temas).
- [x] Pausa mínima con Esc. **T-013**, **T-380** (tweens de la pausa).
- [ ] Interruptor del temblor de cámara en la pausa: sin verificar (T-546.3).
- [x] Sonido en todas las acciones de §10 y ambiente de sala en bucle. **T-010**, **T-045**, **T-373**, **T-385**, **T-392.2**, **T-409**. Falta la escucha del CEO (T-049y-e, M3).
- [x] Funciona con teclado y ratón, sin errores en el log. **T-013**, **T-473** (411 tests, 0 fallos, 300 frames sin errores).
- [ ] Mando: deseable; sin verificar (punto 12 de T-546.3).

**Fuera del MVP:** menús completos (título, opciones), niveles de dificultad, otros tamaños de tablero, guardado y récords, sondeo múltiple sobre un número (chord), marcas «?», accesibilidad avanzada (remapeo, modo daltónico), más salas, historia con diálogos y cinemáticas más allá de las de victoria y derrota y del rótulo de ronda, localización a otros idiomas, y todo lo del anexo A.

## 10. Qué pide esto a cada departamento

**Arte (director creativo; artistas 2D y 3D).** Guía de estilo sobre la identidad DarkYneo: paleta de sala (cálido de bombilla contra frío casi negro, con neón rosa y verde CRT como únicos acentos saturados), colores de los ocho números con contraste medido contra la losa oscura y presupuestos por pieza (L-066). El 3D tiene ya a **Tento v31** (pelo, hocico, garras, vara, arnés, carcaj, etiqueta); falta la **férula** (M3). La sala está completa a escala ×6,67, con baldosa tapada y abierta, canaleta, compuerta, pantallas, bombilla, respiradero, cámara de vigilancia, bandera, carga de lata y la lata 0417 con su gancho. El 2D cubre desgaste, contenido de los CRT (cuotas y libro de la deuda), cruz de bandera errónea, tipografía de vigilancia del HUD y barra de «mantén R». **El CEO lo revisa todo en el juego** (T-195).

**Look-dev (tech-artist).** Pelo en capas con dispersión subsuperficial en hocico y manos; contraluz T1 ámbar de bombilla atado a L1 o L2 (D1); materiales de baldosa con máscaras de desgaste; neón con bloom; niebla volumétrica; gobo proyectado con su derrame cian; postproceso de cine. Pendiente de M3: legibilidad de la zona jugable (T-388).

**Animación (artista 3D).** Clips en `tento_v31` (spec T.6, T.7, T.8.3): `idle` con `idle_sniff_add` (30 f, cada 4–8 s); andar cojeando lento y rápido (un paso malo, uno bueno y un arrastre por ciclo; `stick_plant` al parar); `probe` (12 f, impacto f3); `flag_throw` (16 f, suelta f7) y `flag` para quitar; `victory` (36 f, golpes de vara en f9 y f18) y `victory_loop` apoyado en la vara; `defeat` (15 f, cae boca abajo) y `defeat_loop` tumbado e inmóvil. Sin clip de giro en el sitio. **Sin respiración visible exagerada, sin saltos, sin bailes.**

**Ingeniería (gameplay-programmer).** Reglas y `board.json` como en la spec; nombres de código `mole_*` (L-011). Lo vivo: cámara con brazo de muelle y pivote a 1,05 m; «Mirar» con bloqueo de acciones y filtro CRT; glifos de dos caras con giro frenado y disolución al cruzar; gobo con deslizamiento de 0,08 s; lanzamiento de bandera con el estado al impacto; montaje de la derrota sin bloquear R; gancho de la primera victoria; libro de la deuda en dos golpes; reentrada limpia (D-058 a). El código del anexo A está apagado por interruptor y no se lee.

**Audio (sound-designer).** El silencio es la base. Ambiente de sala en bucle: zumbido de la bombilla, pitido de los CRT, goteo, lluvia y tráfico por el respiradero y el murmullo amortiguado del público, que sube cuando Tento duda mucho. Pasos de cojera: uno malo, uno bueno, el arrastre y la vara. Sondeo: golpe metálico seco de la vara en la losa. Bandera: sacar del carcaj, silbido y golpe de clavado, con variantes en rotación (T-392.2). Losa que se abre, cascada encadenada, encendido de cada número, «bloqueado». Derrota: explosión, golpe sordo y pitido de oído; **ni tos, ni respiración, ni jadeo** (D-055 a). Victoria: timbre de la casa, dos golpes de vara y, la primera vez, el golpe metálico de la lata. Música casi ausente: un dron grave y tenso. Sin voz con palabras.

**Narrativa (director creativo).** Premisa del §1. Título **«El Cuarto de Abajo» (*The Downstairs Room*), D-003**. Textos en `ui_text.json`: victoria y derrota con humor negro seco y frases de la casa (nunca burla de la vista, del cuerpo ni de la herida), pantallas (cuotas, libro de la deuda, rótulo con la tos), rótulos de ronda (deseable) y HUD, pausa y pista de controles en estilo de vigilancia. **Falta la ficha de personaje de Tento** en `design/narrative/minesweeper3d/characters/tento.md`. Cada gesto descrito se contrasta con animación (L-009).

## 11. Riesgos de diseño

| Riesgo | Mitigación |
|---|---|
| Con la cámara cerca no se leen bastantes losas para deducir | §7.2: el 5×5 cercano se lee siempre; números con luz propia; zoom hasta 4,5 m y 50°; «Mirar» con el tablero entero. **Prueba:** desde la cámara por defecto, a oscuras, se leen sin error los números de las 4 filas delanteras y 2 columnas a cada lado |
| El giro de los números los hace ilegibles en el momento justo | Glifo de dos caras y giro frenado (≥ 65 % legible). En «Mirar» no giran. Si aún molesta: primero bajar ω máxima; como último recurso, frenar los de las 8 vecinas. Lo decide dirección creativa |
| La oscuridad esconde el estado de las losas o la sala se vuelve ilegible | Tapadas por borde y polvo; abiertas por su glifo; banderas por su neón; objetivo por el gobo. Nada sube la luz general. **Hoy L* ≈ 1 en zonas jugables (T-388): se corrige en M3** |
| Tento, pelo oscuro sobre fondo negro, desaparece | Contraluz T1 ámbar atado a L1 o L2 (D1) y derrame cian del gobo cuando está encima. Lejos de la luz se hunde en la oscuridad a propósito: es tensión, no fallo |
| La cojera se siente como un control lento | El peso está en la animación, no en la entrada (§8). Giro rápido. 1,25 m/s medidos (~16 s de lado a lado). Si en las pruebas aburre, primero se revisa la marcha rápida; nunca se añade correr, porque rompería la cojera |
| El lanzamiento de bandera rompe el ritmo | Suelta en 0,23 s e impacto en 0,68–0,83 s; durante el vuelo se puede andar. Si el CEO pide más peso, se aplican las palancas de reserva de la spec T.8 de una en una |
| El balanceo del andar marea con la cámara tan cerca | La cámara sigue la pelvis filtrada; temblor desactivable |
| El pelo, la niebla y las luces no caben en el rendimiento | 64 capas de pelo en juego (T-037.7). El gameplay-programmer fija el presupuesto; si hay que recortar, se avisa antes a dirección creativa |
| Tento tapa la losa objetivo | Cámara desplazada 0,45 m al hombro derecho; esquinas en L del gobo |
| Humor negro que se pasa a crueldad o gore | Tento nunca muere en pantalla; sin sangre ni restos; la derrota es caída, fogonazo, negro y Tento tumbado e inmóvil, sin tos. Narrativa revisa que los textos no se burlen de la herida |
| Tento o la sala recuerdan a obras existentes | Restricciones de §4.2 y dibujo de baldosa propio |
| Una mina pegada al personaje parece injusta | Se podía deducir por los números; reinicio inmediato (pilar 4) |

## Decisiones T-037.8 (2026-12-14, dirección creativa; vigentes con Tento)

Cierran dos dudas de la guía de estilo v2.1 (§B1.3 y §B5.3). Donde la guía diga otra cosa, manda esto.

### D1. Trucos de luz de personaje

**Decisión:** se permite **un contraluz de capa «hero»** (T1) sobre Tento. La **luz de ojos (T2, capa «eyes») no se usa con Tento**: sus ojos no emiten y su brillo húmedo sale de L1 o L2 (spec T.6). T1 no cuenta como fuente de la §3.3 porque **no ilumina la sala**: «nada más ilumina» se refiere a la sala, la niebla y el tablero.

**Valores vigentes de T1 (revisión T-079d, 2026-12-15):**
- **A quién afecta:** solo la capa «hero» (Tento y lo que lleva encima). Nunca suelo, losas, glifos, banderas ni niebla.
- **De dónde viene:** del lado de la **bombilla (L1) o el foco (L2)**, una fuente real del plano. Nunca de una dirección donde no haya nada.
- **Color:** **ámbar de bombilla, ~2.600 K**. Nunca magenta.
- **Energía:** `rim_energy = min(0.25 * key, RIM_CAP)`, con `RIM_CAP` = 12,5 % de la clave a 2 m de la bombilla. Sin suelo mínimo: **T1 = 0 si no hay luz de la bombilla o del foco** (L-085). Techo: +25 % de luminancia sobre el suelo contiguo.
- **Fresnel:** banda de borde de ≤ 6 px a 1080p, solo en el lado de su fuente.
- **Sombra y niebla:** sin sombra; energía volumétrica de niebla = 0.
- **Cuándo:** se apaga cuando deja de ser contraluz, en los planos de cine, en el fogonazo y en el corte a negro.
- **Distinto del derrame cian del gobo** (§6.2): ese es luz del objetivo, no del personaje, y solo aparece cuando Tento está sobre la losa marcada.

**Prueba de aceptación (look-dev):** se apagan L1–L6 y en la captura de juego no queda **ningún píxel** iluminado en Tento, suelo, losas, paredes ni niebla (T1 = 0 sin su fuente). Con L1 encendida, el borde no pasa del techo de +25 %. Si el contraluz llega de un lado donde el plano no muestra ni sugiere fuente, se rechaza.

**Por qué:** pilar 1 y regla 5 de `IDENTIDAD.md`. El contorno magenta se repetía en 8 de 9 capturas (T-079) y rompía la identidad; un borde cálido de bombilla se lee como luz real. Lejos de la luz Tento vuelve a hundirse en la oscuridad, y eso es tensión, no fallo.

### D2. El glifo cuando Tento lo cruza: se disuelve

**Decisión:** el glifo **se disuelve con ruido**. Ni se aparta ni se deja atravesar a la vista.
- **Disparo:** distancia horizontal del centro de Tento al eje del glifo **< 0,9 m**. Vuelve cuando supera **1,1 m** (histéresis).
- **Hasta dónde:** opacidad **0,15** en **0,25 s**; la vuelta, igual y sin saltos. Mientras dura no gira más rápido ni parpadea.
- **El color no desaparece:** el charco de luz y el decal de su color en la losa (L5) siguen al 100 %.
- **Con el desvanecido por cámara (§6.6, `near_fade_*`):** manda el más transparente (el mínimo, no el producto).
- **En «Mirar»:** el glifo bajo Tento vuelve a opacidad 1.
- **Datos:** `board.json` › `glyph_3d`: `tento_fade_radius_m` 0,9 · `tento_fade_exit_m` 1,1 · `tento_fade_opacity` 0,15 · `tento_fade_s` 0,25.

**Por qué:** apartarlo mueve el número de su losa, que es el ancla de la deducción (pilares 1 y 3), y un objeto que esquiva al personaje es un gesto de dibujo animado. Dejar que el glifo corte el pelo de Tento se ve como un fallo (regla 4). Disolverlo con ruido parece un rótulo de LEDs que pierde píxeles, encaja con los cubos 5×7 y deja el color en el suelo.

---

## Anexo A — Aparcado: Orox (T-365, orden del CEO 2026-12-17)

**Estado:** aparcado. No se borra, no se implementa y solo vale si el CEO lo recupera. En código lo apaga el interruptor `use_orox = false` (`mole.gd`); ninguna clave que lea el código de Tento depende de él, salvo las de tiempo de `orox.json` › `defeat_eyes`, que la derrota de Tento reutiliza (spec T.1 y T.4; el nombre del fichero se queda por L-011).

**Qué era (v3.0–v3.3, T-145.2 a T-278):** Orox, un pequeñajo chibi vestido entero de negro con la cabeza cubierta, del que solo se veían unos ojos azules enteros y brillantes. Ocupaba el mismo hueco de juego que Tento (1,4 m) y el mismo lote 0417 con la misma deuda.
- **Sondeo:** apoyaba la palma plana en la losa (D-018 A).
- **Defecto:** el ojo izquierdo parpadeaba ≈ 2 f tarde y brillaba menos.
- **Luz:** ojos emisivos con la capa «eyes» (T2).
- **Progresión:** cada puzzle ganado le daba un chip, módulo 3D montado en su cuerpo. El buscaminas era el primer puzzle de una cadena.
- **Derrota (T-278):** no caía; crepitar de ojos, fogonazo, negro y vuelta de pie con los ojos apagados.
- **Velocidad:** suelo de 1,8 m/s, pendiente de su rig.

**Dónde vive todo:**
- GDD paraguas del juego con Orox: `design/gdd/orox/gdd.md`.
- Spec: `design/specs/minesweeper3d/T-003-core.md`, **Parte O** (O.1–O.5, chip incluido).
- Ficha de personaje: `design/narrative/minesweeper3d/characters/orox.md`.
- Inventario del paso de Orox a Tento: `design/plans/T-371-orox-a-tento.md`.
- Sonidos aparcados (crepitar, zumbido de ojos, palma, ropa, parpadeo): D-055 a; se guardan y no suenan.
- Texto completo del GDD v3.3: historial de T-546.2 (ver «Cambios»).

**Si vuelve:** el CEO decide en qué puzzle o juego, y dirección creativa reescribe este GDD o el paraguas. No se reactiva nada de este anexo sin una orden nueva.
