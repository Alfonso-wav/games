# Narrativa — El Cuarto de Abajo / The Downstairs Room (proyecto interno: minesweeper3d)

Versión 2.1 · T-145.5 (sobre la 2.0 de T-037.6) · Narrativa (Julia Jiménez) · Estilo DarkYneo

> **[T-365, orden del CEO 2026-12-17] OROX APARCADO; vuelve Tento (el topo) como protagonista.** La premisa D-016 A «El lote» **se mantiene sin cambios de canon**: Tento es el lote 0417 (era suyo en origen) y paga la deuda sondeando. §3 (Orox) queda aparcada como historial y §3b (Tento) pasa a vigente: ignorar sus marcas «[reservado]». Texto visible: `ui_text.json` v2.7 (`character_name` = Tento; «EL TOPO DUDA», «EL TOPO NO ES SOCIO», «CUOTAS SUJETAS A TOS» recuperados). Cambios mínimos: el resto del documento se conserva.
**v2.1 (2026-12-15, T-145.5):** el protagonista es **Orox** y la premisa es **A. El lote** (decisión del CEO D-016). Orox es el lote 0417 de *Empeños El Regreso* y paga la deuda resolviendo puzzles. La sala, las pantallas y la deuda no cambian. **Tento queda reservado** para más adelante: su ficha sigue en §3b, marcada como reservada, y no aparece en ningún texto del prototipo. Ficha de Orox: `design/narrative/minesweeper3d/characters/orox.md`.
Fuentes que mandan: `studio/IDENTIDAD.md`, `design/gdd/orox/gdd.md` y `design/gdd/minesweeper3d/gdd.md` v3 (§3, §4, §6.4–6.5, §10), `design/specs/minesweeper3d/T-003-core.md` parte V (V.1 nombres, V.8) y `art/style-guide/minesweeper3d/style-guide.md` v2.1 parte B (B1, B3.4, B7).
Sustituye entera a la v1.3 (topo de juguete, petardos de feria, «Toca Madera»).

## 0. Qué cambia frente a la v1.3

| Antes (v1.3) | Ahora (v2.0) |
|---|---|
| Diorama de madera y topera | **El Cuarto de Abajo**: sótano de una tienda de empeños convertido en foso de apuestas |
| Petardos de feria, «¡pof!» y humo de colores | **Cargas** de percusión en latas oxidadas. Fogonazo, corte a negro y chisporroteo de ojos (antes, tos) |
| Tento capataz de una colonia, casco y chaleco | ~~Tento empeñado~~ **[reservado, T-145.5]** → **Orox empeñado** (v2.1): trabaja para saldar su deuda. Tela negra, ojos azules, cinturón con balizas, palma sobre la losa |
| Banderas, bordillo y plataforma | **Balizas**, **canaleta** y **compuerta** (spec V.1) |
| Humor blanco de juguete | **Humor negro seco**, +12, sin gore y sin muerte |
| Título «Toca Madera» | **«El Cuarto de Abajo» / *The Downstairs Room*** (definitivo, D-003) |

~~El nombre **Tento** se conserva (GDD §10): *tentar* es tocar para conocer…~~ **[reservado, T-145.5]** El juego de palabras con *tentar* era de Tento y se queda con él. Orox sigue «tentando» la losa, pero ahora con la palma: tocar para conocer es su oficio igual, y el título no cambia.

## 1. Título del juego

| # | Español | Inglés | Por qué encaja con DarkYneo | Riesgo |
|---|---|---|---|---|
| 1 | **El Cuarto de Abajo** | *The Downstairs Room* | Es lúgubre y concreto: un lugar cerrado, a ras de suelo, del que se habla en voz baja. Nombra la sala como la nombra la casa, así que título y ficción son lo mismo. No promete suerte ni chiste: promete un sitio, como los títulos de lugar del terror. Se traduce literal | Es poco «vendedor» si no hay imagen al lado. Existe *The House Below* (terror en Steam, 2025): título parecido, juego distinto |
| 2 | **Tentar a la Suerte** | *Tempting Fate* | Juego de palabras con Tento, apuestas en una frase. La ironía es la del pilar 3: arriba apuestan a la suerte, abajo Tento solo usa la lógica. Humor negro sin decirlo | Frase hecha muy común. Hay un juego de rol de mesa de terror llamado *Tempting Fate* en itch.io. El chiste con Tento se pierde en inglés |
| 3 | **La Casa Siempre Cobra** | *The House Always Collects* | Es la tesis del juego: aunque ganes, la deuda sube (§6.3). Seco, con ironía de cartel de garito | Cerca de «The House Always Wins», un título muy repetido en itch.io. Es largo para un logo |

**Decisión del CEO (D-003, 2026-12-14): título definitivo «El Cuarto de Abajo» (*The Downstairs Room*).** Las otras dos propuestas quedan descartadas. Motivo de la recomendación: es el que más suena a DarkYneo: oscuro, cerrado y con una pizca de cuento de miedo infantil vuelto del revés («no bajes al cuarto de abajo»). Funciona como rótulo de apertura a lo Tarantino y como nombre de la sala sin cambiar nada del GDD. Si el CEO quiere más humor en la portada, la alternativa es «Tentar a la Suerte».

**Comprobación de originalidad** (búsqueda web del 14-12-2026): no hay ningún videojuego con el título exacto «El Cuarto de Abajo» / *The Downstairs Room* ni «La Casa Siempre Cobra» / *The House Always Collects*. *Tempting Fate* existe como juego de rol de mesa. La búsqueda no sustituye una revisión de marcas registradas.

**Descartadas:** «Toca Madera» (ya no hay madera), «Sondeo» (nombre interno, plano), títulos con «Topo» o *Mole* (saturados), «The House Always Wins» (repetido), «Bajo Cero» y «A Cuota Fija» (no se entienden sin explicar).

## 2. Premisa

**[v2.1, D-016, A. El lote]** **Alguien dejó a Orox en el mostrador de *Empeños El Regreso* y nunca volvió a por él.** La casa lo apuntó como el lote 0417, le puso una deuda y lo baja cada noche al Cuarto de Abajo a sondear quince cargas mientras arriba apuestan si vuelve a salir. Cada puzzle que resuelve paga un poco de la deuda y le monta un módulo de segunda mano en el cuerpo (§3).

~~**Tento empeñó lo último que le quedaba: a sí mismo.**~~ **[reservado, T-145.5]** Premisa original de Tento, intacta en §3b.

Lo que no se dice (y no lo dice nadie): si Orox es un niño, un muñeco o una pieza más del almacén. La casa tampoco lo sabe. Para la casa es un artículo usado.

### 2.1 El mundo, en tres líneas
- Una ciudad de lluvia y neón sucio donde el subsuelo ya lo «escuchan» sensores baratos. Los sensores saben **cuántas** cosas hay enterradas, pero no **dónde**. Para eso sigue haciendo falta alguien que toque.
- Hace falta alguien **pequeño**, que quepa entre las losas y no pese lo bastante para disparar una carga con el paso. Las casas de apuestas lo han resuelto como resuelven todo: con lo que otros dejaron empeñado.
- Nadie habla de esto en voz alta. Se cuenta con lo que se ve.

### 2.2 Lugares y facciones

**El Cuarto de Abajo** (nombre que usa la casa; se mantiene). El sótano de *Empeños El Regreso*. Azulejo de baño amarillento, ladrillo con salitre, una bombilla desnuda, una canaleta de agua negra alrededor del suelo y quince latas enterradas bajo las baldosas hidráulicas. Huele a óxido y a moneda vieja. Para la casa es un escenario; para Orox, el sitio donde se paga la deuda.

**Empeños El Regreso** (la tienda de arriba). Compraventa de relojes, oro, dentaduras y deudas. El nombre es un chiste que nadie explica: aquí todo vuelve, los objetos empeñados, los clientes y Orox, cada ronda, por la compuerta. (Salvo quien lo empeñó.) Su cartel de neón rosa es la luz que entra por el respiradero (L4).

**La Casa** (la banca de apuestas). Nunca se ve ni habla. Existe en lo que escribe: las cuotas de los CRT, los carteles, la etiqueta del cuello y el libro de deudas. Es educada, contable y cruel sin levantar la voz. Su regla de oro está pintada en la pared: *La casa no fía. La casa cobra.*

**Arriba** (el público). Gente que no baja nunca. Se oye: murmullo, risas, sillas, el polvo que cae del techo cuando ríen (guía B1.1). Apuestan a «SALE» o «NO SALE». Cuando Orox duda, se ponen nerviosos y las cuotas se mueven. Para ellos es «el bicho»: nadie le ha preguntado cómo se llama.

**El Contable.** Lo único que hay de él son números y la letra a mano del reverso de la etiqueta. Sirve de firma de la casa en los textos («— el Contable»). Sin voz ni modelo.

### 2.3 Por qué no muere nadie (regla de tono, +12)
Las cargas son de percusión y van **flojas a propósito**: ciegan, tiznan y dejan sordo un rato ([historial, T-278] ~~tumban~~). La casa lo dice sin rodeos: *Un sondeador muerto no paga.* (frase de la casa; no está en ningún cartel real, ver C4). Ese es el humor negro del juego: Orox sobrevive porque es rentable. **[T-278, orden del CEO]** La derrota es un cortocircuito, no una caída: los ojos de Orox crepitan, fallan y queman de más durante un tercio de segundo, con la palma todavía en la losa; luego el fogonazo y el corte a negro. Cuando vuelve la imagen, Orox sigue **de pie donde estaba**, tiznado y con los ojos apagados, como una máquina tragaperras a la que han tirado del enchufe en mitad de la partida. Nadie se lo lleva. Es mobiliario de la casa. Sin tos ni respiración: Orox no hace ruidos de garganta (spec T-003 O.4, GDD §6.4, ficha §4). [historial] ~~La derrota es fogonazo, negro, y la imagen que vuelve con Orox tumbado y los ojos encendiéndose con un chisporroteo, como un tubo de neón viejo (GDD §6.4, ficha §4). Ya no hay tos: Orox no tose.~~

## 3. Orox — ficha de personaje (resumen; la completa está en `characters/orox.md`)

- **Nombre:** Orox. En el papeleo de la casa: **Lote 0417**. La casa no sabe qué es y lo apunta como «sondeador, usado».
- **Rol:** el lote que paga la deuda. No es mascota ni víctima: es un artículo pequeño, callado y útil en un trabajo absurdo. Ternura y amenaza a la vez: un crío vestido de negro con los ojos azules y sin blanco.
- **Motivación (visible):** saldar la deuda y salir por la compuerta. La deuda nunca cierra una ronda más baja de lo que la abrió (regla: `board.json` › `house._debt_rule`, T-384) y la casa nunca le deja llegar. **Motivación (debajo, sin decir):** completarse. Cada módulo le acerca a algo.
- **Forma de hablar:** no habla. Su voz es lo mecánico y lo textil: el clic de un módulo al encajar, el roce de la tela y, al concentrarse, un zumbido muy bajo (lista de foley T-148). **No tose y no jadea.**
- **Voz de la casa:** los mensajes de victoria, derrota, CRT y carteles son de la casa y del Contable, nunca de Orox.

### 3.1 La deuda (historia de fondo, nunca en pantalla como texto largo)
1. Alguien empeñó a Orox. Nadie recuerda quién. La papeleta se perdió y la casa se quedó el lote.
2. Una casa de empeños no regala nada: le puso valor, intereses y alquiler de lo que lleva puesto. Desde entonces es el lote 0417 y debe 3.112 fichas (cifra vigente, GDD y `board.json`).
3. Cuando la casa vio que cabía entre las losas y no pesaba lo bastante para dispararlas, lo bajó al Cuarto de Abajo.
4. Cada ronda le paga poco y le cobra intereses y, si salta una carga, la reposición de la lata. Gane o pierda, la cifra sube.
5. Cada módulo que se monta (los trae la casa, de segunda mano, de clientes que no volvieron) le da una capacidad y le quita un poco de torpeza. La casa lo anota como «mejora» y se lo cobra.

### 3.2 Su defecto (sustituye a la cojera)
- Ojo izquierdo con 2 fotogramas de retraso en cada parpadeo y un punto que brilla menos, como un píxel quemado (ficha §4). Es lo que sugiere que no todo es orgánico. **Regla de texto:** nadie se ríe del ojo. Ningún mensaje, cartel ni cuota lo menciona como chiste. La casa lo apunta como un gasto, que es peor y más seco.

### 3.3 Lenguaje corporal (contrastado con GDD v3, el brief T-145.1 y el lote de foley T-148; L-009)
Estado a 2026-12-15: **el modelo y los clips de Orox aún no existen** (T-145.4 pendiente). Del brief, los clips previstos son `idle`, `walk`, `probe` y `flag`. `victory` y `defeat` los propone la ficha §4 y los decide Yumiko. Por tanto describo gestos, no pido clips cerrados, y solo con estas condiciones:
- **Sondear (D-018):** se agacha y apoya la **palma plana** sobre la losa para sentir la cifra. El contacto es el momento del sondeo: la respuesta del juego es inmediata. Cualquier gesto de «escuchar» (inclinar la cabeza, los ojos que se estrechan) va **después** del contacto o durante el agacharse, nunca antes ni retrasando el golpe (es el error de L-009 con el hocico de Tento).
- **Baliza:** la saca del cinturón y la deja sobre la losa. Sin vara.
- **Andar:** pasos cortos y rápidos, con frenadas en seco; la tela le va detrás (ficha §4). Pasos simétricos (no hay cojera).
- **Idle:** respira con los hombros; parpadeo lento de abajo arriba cada 4–7 s.
- **Victoria:** se sienta en el suelo de golpe, como un niño cansado. Alivio, no alegría. Sin saltos ni bailes. **[propuesta, sin clip]**
- **Derrota [T-278]:** se queda de pie, clavado en la pose `impact` del sondeo; los ojos crepitan, viene el fogonazo y luego el negro. Al volver, sigue de pie, con los ojos apagados y sin moverse hasta R. No necesita clip propio: es el último frame de `probe` congelado (spec O.4). [historial] ~~fogonazo, negro, y la imagen vuelve con Orox tumbado y los ojos encendiéndose con un chisporroteo. [propuesta, sin clip] Mientras no haya clip propio, el cine usa el respaldo `cine_lying` → `defeat_loop` → `idle` (cine_director.gd, T-049v), que es el de Tento: lo cubre ingeniería y puede verse un cuerpo que no es de Orox hasta T-145.4.~~
- **No existe:** olfatear, toser, apoyarse en una vara.

### 3.4 Brief visual
Manda `characters/orox.md` §5 y el brief de Carla (T-145.1). No se repite aquí.

## 3b. Tento — ficha de personaje [RESERVADA, T-145.5]

> **Tento queda reservado para más adelante (orden del CEO, T-145).** Esta ficha se conserva íntegra y **no aplica al prototipo**: nada de lo que sigue (topo, vara, cojera, tos, hocico, «TOPO · SONDEADOR») aparece en pantalla. Se toca solo cuando el CEO lo recupere.

- **Nombre:** Tento. En el papeleo de la casa: **Lote 0417** (con Orox, ese número pasa a Orox).
- **Especie y rol:** topo europeo, erguido y encorvado, viejo y cansado (GDD §4.2). Sondeador de oficio, el último de su cuadrilla. No es mascota ni víctima: es un **profesional cansado en un trabajo absurdo**.
- **Motivación:** saldar la deuda y salir por la puerta de arriba, la del norte, que solo se entreabre cuando gana (GDD §6.4). Nunca la cruza. Cada victoria le enseña la deuda bajando un segundo y los intereses se la devuelven delante (regla: `board.json` › `house._debt_rule`, T-384), y él lo sabe. Baja igual, porque el oficio es lo único que le queda y lo hace bien.

### 3b.1 La deuda de Tento [reservado]
1. Cuando los sensores llegaron a la ciudad, el gremio de sondeadores se deshizo. Tento empeñó primero sus herramientas y después su vara de madera buena.
2. Pidió dinero para pagar el alquiler del taller. Luego para pagar los intereses de ese dinero. Es la historia más vieja del mundo y no tiene nada de especial: por eso es triste.
3. Cuando ya no le quedaba nada que empeñar, el dueño de *El Regreso* le ofreció un trato: **empeñarse él**. Le colgaron una etiqueta al cuello y le dieron una varilla de hierro corrugado en lugar de su vara.
4. Cada ronda le paga poco. Cada ronda le cobra intereses, alquiler del arnés y, si salta una carga, la reposición de la lata. Gane o pierda, la cifra sube.

### 3b.2 La cojera de Tento [reservado]
- Fue su **primera ronda**. Todavía sondeaba como en las alcantarillas, deprisa y fiándose de la costumbre. Una carga saltó bajo la vara y la pierna izquierda quedó rígida (GDD §4.2).
- La casa no pagó médico. Tento se apañó una **férula** con dos varillas de alambre, tiras de trapo y, donde no llegaba el trapo, **un trozo de cable eléctrico con la funda rota**, arrancado de la propia pared del cuarto. La casa se lo cobró: figura en el libro como «material».
- Desde entonces usa la varilla de **muleta en la mano derecha** y sondea más despacio. La cojera es la memoria del cuarto: el jugador entiende que el juego puede salir mal sin leer una línea.
- **Regla de texto:** nadie se ríe de la pierna. Ningún mensaje, cartel ni cuota la menciona como chiste. La casa la apunta como un gasto, que es peor y más seco.

### 3b.3 Forma de hablar de Tento [reservado]
- **No habla.** Respira, olfatea y tose (GDD §10, audio). Su voz es el «toc» de la vara.
- Si algún día tiene frases (fuera del MVP), serán de oficio, cortas y sin queja: «Toc. Dos. Sigue.» Nunca pide ayuda ni se lamenta. Antes de hablar, olfatea.

### 3b.4 Lenguaje corporal de Tento [reservado] (contrastado con GDD §10 y guía B3.6, L-009)
Solo describo gestos que ya están en el GDD. No pido clips nuevos.
- **Idle:** respira con los flancos, carga el peso en la pierna buena (la derecha) y apoya apenas la izquierda. Olfatea cada 3–6 s. Su tic es rascarse la férula o mirar al foco, como quien comprueba si el jefe sigue ahí.
- **Andar:** cojea arrastrando la pierna izquierda con el pie girado hacia dentro. La vara apoya en la mano derecha.
- **Sondear:** levanta la vara de muleta y la clava al frente, apoyado solo en la pierna buena. **Después** del toc, y nunca antes, acerca el hocico a la vara como si escuchara.
- **Baliza:** la clava con la vara.
- **Victoria:** se apoya en la vara y recupera el aliento. Sin saltos ni bailes. Es alivio, no alegría.
- **Derrota:** [historial, reservado a Tento; no aplica a Orox, T-278] ~~cae boca abajo y tose, vivo y tiznado.~~

### 3b.5 Brief visual de Tento [reservado] (guía v2.1 §B3)
- **Silueta, por orden de lectura:** cabeza-cono con hocico rosa húmedo, vara vertical en la mano derecha, tubo de lata en diagonal a la espalda con trapos rojos, pierna izquierda tiesa con férula, palas enormes giradas hacia fuera.
- **Cuerpo:** 1,40 m de juego (≈ 21 cm en la ficción), columna en C, hombros muy anchos, sin cuello visible. Pelo negro grisáceo aterciopelado. Ojos diminutos y húmedos. Vibrisas largas, una rota. Una garra partida.
- **Imperfecciones que cuentan historia:** calvas del roce del arnés (llevarlo cada noche), cicatriz sin pelo en el muslo izquierdo (la primera ronda), polvo de carbón en el lomo (el cuarto), pelo apelmazado en la barriga (la humedad).
- **Arnés:** bandolera de cuero viejo del hombro izquierdo a la cadera derecha, más una correa al pecho. Es de la casa: se lo alquilan.
- **Tubo de balizas:** bote de lata galvanizada colgado del arnés a la espalda, con cuatro balizas asomando (trapos rojos, pilotos apagados). No se vacía. Texto de su etiqueta de papel: §4.4.
- **Férula:** alambre, trapo y un trozo de cable eléctrico con la funda rota.
- **Vara:** varilla de hierro corrugado oxidada de 1,15 m, con la punta pulida por los golpes y el mango envuelto en cinta aislante y trapo. Muleta y sonda a la vez.
- **Etiqueta de la casa** al cuello: §4.1.
- **Prohibido:** casco, chaleco, uniforme, lámparas, linternas, gafas y bastón blanco. No puede parecerse a ningún topo conocido ni a ningún personaje de Little Nightmares.

## 4. Textos del escenario (para Carla y el artista 2D)

Todo es inventado. Tipografías: estarcido y sello de tampón para la casa; rotulación a mano para el Contable; fósforo de CRT para las pantallas. **Mayúsculas** salvo donde se indica. Lo que tiene que leerse a cámara de juego va marcado con **[lee]**. Lo demás es detalle de captura cercana.

### 4.1 Etiqueta de la casa (cartón con ojal y precinto de plomo, 0,10 × 0,06 m)
**[T-145.5]** La etiqueta pasa a Orox: cordel al cuello (plano `Shot08_Tag`), por fuera de la tela. Se hizo mirando la textura real `tento_tag_label.png`, que **no lleva ninguna palabra de Tento**: se lee `LOTE 0417`, una fecha tachada, `DEBE 3 112` a lápiz y un sello `CASA EMPEÑO`. Por eso no hay que repintar nada. (El nombre del fichero es lo único que dice «tento».)
Anverso, sello de tampón (lo que ya está pintado):
```
LOTE 0417               <- [lee] el «0417» grande, estarcido
12.03.19                <- fecha tachada
DEBE 3 112              <- a lápiz
[sello: CASA EMPEÑO]
```
~~`TOPO · SONDEADOR`~~ **[reservado, T-145.5]** Esa línea era del texto original y nunca llegó a la textura. No se añade. Si algún día se quiere una línea de oficio para Orox, propongo `SONDEADOR · USADO` (así lo apunta la casa), pero es opcional y la decide arte.
Reverso, a lápiz y en minúsculas, letra del Contable (propuesta, no está pintado):
```
debe 3.112 — no fiar
```
- El «0417» es lo único que tiene que leerse en un plano cercano. El resto puede quedar medio borrado por la mancha de humedad.
- El precinto de plomo lleva grabada una **R** (de *El Regreso*).

### 4.2 Carteles de la pared (papel despegado, azulejo, mitad baja)
Ordenados por importancia. Con 5–6 basta; el resto es reserva.

| # | Texto | Formato | Dónde |
|---|---|---|---|
| C1 | ~~**LA CASA NO FÍA.** / **LA CASA COBRA.**~~ **IDEA SIN SOPORTE EN PARED** (T-049af): ningún cartel real lo lleva. Vive solo como rótulo CRT `crt_ticker_02` («LA CASA NO FÍA», `ui_text.json`). Eco parcial: norma 3 de NORMAS. | Pintado a brocha en el azulejo, no es papel. Dos líneas. [lee] | Pared sur, encima de la compuerta: lo ve la cámara de vigilancia |
| C2 | ~~**SILENCIO DURANTE EL TOC**~~ **IDEA SIN SOPORTE EN PARED** (T-049af): ningún cartel real. Vive solo como rótulo CRT `crt_ticker_01`. Eco: norma 4 de NORMAS («SI OYES UN CLIC, NO TE MUEVAS»). | Cartel impreso, rojo sobre crema, esquina rota | Pared oeste |
| C3 | ~~**ESTE CUARTO LLEVA [ 0 ] DÍAS SIN INCIDENTES**~~ — **IDEA SIN SOPORTE, NO ESTÁ EN LA SALA** (T-049ae). No existe en ningún cartel real (`design/level/minesweeper3d/plano-sala.md`: NORMAS, CUOTAS y NEON). No usar en cámara ni en textos. Su humor lo cubre la norma 5 de NORMAS («LA DEUDA NO CADUCA. TÚ, SÍ.»). Solo volvería si arte pinta un cartel nuevo. | (antes: cartel de seguridad laboral con placa «0» en un clavo, pared este) | — |
| C4 | ~~**UN SONDEADOR MUERTO NO PAGA** / *— la dirección*~~ **IDEA SIN SOPORTE** (T-049af): no está en NORMAS, CUOTAS ni NEON. Eco: norma 5 de NORMAS, firmada «- el contable». | Folio mecanografiado, con chincheta | Junto a la compuerta, a la altura de Orox |
| C5 | ~~**ESTA NOCHE / LOTE 0417 / CONTRA EL SUELO**~~ **IDEA SIN SOPORTE** (T-049af): no es NEON (ese es «ÁMBAR Nº 9»). «LOTE 0417» sí vive en UI/CRT (`ui_text.json`). | Cartel de velada de boxeo, tres líneas, tipografía de madera. La cara del luchador está arrancada | Pared oeste, despegado por una esquina |
| (nota T-145.5) | Los carteles C4 y C5 no existen en la sala; al ser ideas tachadas, no cambian. «Un sondeador muerto no paga» y «Lote 0417» siguen valiendo con Orox. | — | — |
| C6 | ~~**COMPRAMOS ORO, RELOJES, DIENTES Y DEUDAS**~~ **IDEA SIN SOPORTE** (T-049af): ningún cartel real; NEON (muro este) es otro anuncio. | Cartel de la tienda bajado al sótano, papel amarillo | Pared este |
| C7 | ~~**APUESTA MÍNIMA: UNA MONEDA** / **MÁXIMA: LO QUE TRAIGAS**~~ **IDEA SIN SOPORTE** (T-049af): lo más cercano es CUOTAS («APUESTAS ABIERTAS», muro norte), pero su texto real es otro. | Impreso, dos líneas | Pared norte, junto a la estantería de CRT |
| C8 | **NO SE ADMITEN DEVOLUCIONES** | Rótulo de mostrador, pegado con cinta | Reserva |
| C9 | **PROHIBIDO HABLAR CON EL SONDEADOR** | Impreso | Reserva |

- Todos con suciedad, humedad, chinchetas oxidadas y un trozo que falta. Ninguno nombra marcas reales.
- Ninguno menciona el cuerpo de Orox ni su ojo izquierdo.
- **Carteles ya pintados (T-145.5, revisados en `game/assets/textures/`):** NORMAS (`poster_house_rules`), CUOTAS (`poster_odds_board`, con «CASA DEL SOTANO – LOTE 0417») y NEON. **Ninguno nombra a Tento ni al topo**, así que no hay nada que repintar. «NO SE CORRE» (norma 1) hasta gana sentido: Orox va con pasos sigilosos.

### 4.3 Pantallas CRT de la pared norte (4–5 monitores)

| Monitor | Qué muestra | Texto |
|---|---|---|
| M1 **Cuotas** | El marcador de apuestas, el que más se lee | `¿SALE?` arriba; debajo `SALE  1 A 4` y `NO SALE  3 A 1`. Cambia según el estado (tabla siguiente) |
| M2 **Vigilancia** | El plano de la cámara de la esquina | Imagen en directo con `CAM 2 · REC` y el código de tiempo |
| M3 **Libro** | La deuda | `LOTE 0417` / `DEBE 3.112` y, debajo, la línea del último movimiento |
| M4 **Nieve** | Nieve | `SIN SEÑAL`, que parpadea cada pocos segundos entre la nieve |
| M5 **Avisos** (opcional) | Texto corrido | Frases de la casa en rotación (claves `crt_ticker_*`) |

**Estados de las pantallas** (textos en `ui_text.json`, claves `crt_*`):

| Estado del juego | M1 Cuotas | M3 Libro | M5 Avisos |
|---|---|---|---|
| Ronda en curso | `¿SALE?` · `SALE 1 A 4` · `NO SALE 3 A 1` | `LOTE 0417` · `DEBE {n}` | Rotación de avisos |
| Orox duda (sugerencia: más de 8 s sin sondear) | Parpadea `EL BICHO DUDA` (T-150; antes `EL TOPO DUDA`) y las cuotas se mueven (`LA CUOTA BAJA`) | Igual | `SILENCIO DURANTE EL TOC` |
| Victoria | `SALE` grande, luego `PAGA {n} FICHAS` | `PAGA +{n}` · `INTERESES +{m}` · `DEBE {n}` (la deuda sube igual) | `LA CASA PAGA` |
| Derrota (al volver la imagen) | `NO SALE` y después `CUOTAS NUEVAS` | `REPOSICIÓN DE CARGA +{n}` · `DEBE {n}` | `LA CASA COBRA` |

**Cifras de la deuda (solo decorado, sin guardado):** empieza en 3.112 fichas. Victoria: paga 40 y la deuda baja a la vista (3.072); 1,4 s después cobra 52 de intereses y la deja en 3.124. Derrota: reposición de carga +60. Se reinicia al cerrar el juego, porque el guardado está fuera del MVP. Si ingeniería no quiere lógica, M3 puede ser una textura fija con `DEBE 3.112`. **La regla es una sola y vive en `board.json` › `house._debt_rule` (T-384, D-054 a):** la casa le deja ver bajar el número y se lo quita delante; ninguna ronda cierra con menos deuda que al empezar.

**Cuotas:** formato «X A Y» de toda la vida (más legible y más de garito que los decimales). El cálculo lo decide el game-designer. Sugerencia: empezar en `SALE 1 A 4` y mover un paso hacia `NO SALE` cada vez que Orox dude o quede poco tablero.

### 4.4 Otros textos del decorado (detalle de captura)
- **Etiqueta de papel del tubo de balizas:** `BALIZAS DE OBRA · 12 U.` y, a mano, `devolver al mostrador`. **[T-145.5]** Era un prop del tubo de Tento. Orox saca la baliza del cinturón (brief T-145.1): si el modelo no lleva tubo, la etiqueta se queda sin soporte y no se pinta. Si arte pone una bolsa de balizas en el cinturón, vale el mismo texto.
- **Latas de las cargas** (se ven al perder): etiqueta de conserva desteñida, `MELOCOTÓN EN ALMÍBAR · 1 KG`, de una marca inventada, `LA HUERTANA`. Casi ilegible por el óxido. Es el detalle surrealista: la muerte en lata de postre. Sin texto de advertencia, porque la casa no avisa.
- **Neón de la calle** (lo que se adivina por el respiradero, L4): `EMPEÑOS EL REGRESO`, en rosa, con la `G` y la `S` fundidas, así que de noche se lee `EMPEÑOS EL REGRE O`.
- **Compuerta sur:** candado abierto con una chapa troquelada que dice `0417`.
- **Puerta norte** (la que se entreabre al ganar): ningún texto. Solo la franja de luz.

## 5. Rótulos de capítulo (GDD §6.5, `round_title`)

A lo Tarantino: corte seco, tipografía con carácter, blanco roto sobre la imagen, 1,2 s y **sin bloquear nada**.
- Línea 1: `CAPÍTULO {n}` (número de ronda de la sesión).
- Línea 2: el subtítulo, seco, en mayúsculas.
- Si se monta en una línea: `CAPÍTULO 3: INTERESES`.
- La primera ronda de la sesión lleva siempre `EL LOTE 0417`. Las demás eligen al azar del grupo `round_title_sub_01`–`_12`, sin repetir hasta agotarlo.

Subtítulos: INTERESES · ARRIBA SE RÍEN · LA CUOTA BAJA · QUINCE LATAS · EL SUELO ESCUCHA · LA BOMBILLA NO APUESTA · DEUDA A PLAZOS · CUENTA HASTA OCHO · LA CASA INVITA · OTRA VEZ ABAJO · SILENCIO, QUE SONDEA · LAS LATAS NO AVISAN.

Funcionan como greguerías de bolsillo: frases cortas, raras y verdaderas a la vez, que le dan al juego su humor negro sin explicar nada.

## 6. Tono de los textos

- **Breve.** El HUD cabe en 25 caracteres y se lee en menos de 3 s. Los subtítulos de capítulo, en 22.
- **Seco.** Frases cortas, punto y aparte, sin exclamaciones. El humor está en lo que no se dice («La casa paga. Poco.»).
- **La voz es de la casa, no de Orox.** Los mensajes de victoria, derrota, CRT y carteles los «escribe» la casa: educada, contable y fría. Las instrucciones (pistas, pausa) son neutras e imperativas.
- **Voz de recibo (T-302, ejemplo `chip_received_01`: «Chip prestado. Se cobra.» / «Chip on loan. Billed.»).** Los textos de la casa que informan de un hecho (victoria, derrota, chips, avisos CRT) suenan a recibo, no a premio ni a consuelo. Reglas medibles: (1) máx. 25 car. en pantalla de juego (excepciones declaradas: `crt_ticker_04` 26 solo CRT, `defeat_final` 40 solo cine); (2) máx. 2 frases, la segunda de 1–3 palabras («Se cobra.», «Poco.»); (3) sin «!» y sin palabras de logro o ánimo (ES: «desbloqueado», «nuevo», «felicidades», «ánimo», «premio»; EN: «unlocked», «new», «congrats», «reward»); (4) el hecho va en indicativo y en tercera persona o impersonal («La casa paga», «Se cobra»), o en segunda solo para el resultado del jugador («Hoy cobras tú»); (5) lo que la casa da, lo presta o lo cobra: nunca lo regala ni lo consuela. Ejemplos ES/EN: «La casa paga. Poco.» / «The house pays. Barely.»; «Arriba aplauden.» / «Upstairs, applause.». Las instrucciones (pistas, pausa) quedan fuera: son neutras e imperativas.
- **Sin gore ni muerte.** Nada de sangre, restos ni «has muerto». La derrota es chisporroteo, polvo y otra ronda.
- **Nunca burla del cuerpo de Orox ni de su ojo.** El ojo izquierdo, los módulos y la tela solo aparecen como gasto en el libro, nunca como chiste. Nadie se ríe de él: es pequeño, no es una mascota.
- **No culpar al azar.** Arriba hablan de suerte y de cuotas. Abajo, los mensajes al jugador nunca dicen «mala suerte»: la carga estaba ahí (pilar 3).
- **Vocabulario fijo (spec V.1):** baliza, carga, canaleta, compuerta, sala o Cuarto de Abajo, «Mirar». Nunca bandera, mina, bordillo ni plataforma en un texto visible.
- **Tuteo.** En inglés, segunda persona informal. Sin pronombres de género para Orox en inglés (nadie sabe qué es).
- **Onomatopeya de marca:** «toc». El «¡pof!» de la v1.3 desaparece.

## 7. Notas de implementación (para Fernando)

- Todos los textos de pantalla están en `design/narrative/minesweeper3d/ui_text.json` v2.0. Cada uno tiene clave estable, `es`, `en`, `max_chars` y contexto. Las claves de v1.1 se conservan con texto nuevo; las nuevas están marcadas en `meta.new_keys`.
- **Clave nueva `hint_look`** («Mantén Tab: Mirar»): para que salga en la pista hay que añadirla a `hud.hint_rows` de `board.json`. Eso es del game-designer; propuesta: primera fila `["hint_move", "hint_camera", "hint_zoom", "hint_look"]`.
- **Rótulo de capítulo:** `round_title.enabled` sigue a `false` en `board.json`. Los textos ya están listos (`round_title_*`).
- **Vista «Mirar»:** `look_rec` y `look_cam_label` son la sobreimpresión del filtro CRT (guía B7.2).
- **Pausa:** `pause_shake_on` / `pause_shake_off` son el interruptor del temblor de cámara (GDD §7.1). La tecla no está fijada; si se añade, va delante («T: …») y hay que comprobar que siga cabiendo en 25.
- **CRT:** si las pantallas son texturas fijas, Carla usa los textos de §4.3. Si son dinámicas, las claves `crt_*` rellenan `{n}`, `{m}`, `{a}` y `{b}`.
- Las variantes `_01`–`_03` de victoria y derrota se eligen al azar sin repetir la anterior, igual que en la v1.1. Reserva por si se amplía: victoria «Ni un toc de más.»; derrota «Chispas, polvo y otra ronda.».
- Signo negativo del contador: `−` (U+2212), con `-` de respaldo.
- `game_title` lleva la recomendación («El Cuarto de Abajo») hasta que el CEO elija.

## 8. Referencias (inspiración, nunca copia)
- **Greguerías de Ramón de la Serna** (https://es.wikipedia.org/wiki/Greguer%C3%ADa): frases mínimas, absurdas y exactas. Tomo el formato de los subtítulos de capítulo y la idea de que lo raro se diga como si fuera obvio («La bombilla no apuesta»).
- **Rótulos de capítulo del cine de Tarantino:** número, dos puntos y un subtítulo seco, a corte. Tomo solo la estructura, sin frases ni tipografías de sus películas.
- **Carteles de seguridad laboral y de veladas de boxeo de barrio:** tomo los formatos (contador de días sin incidentes, «esta noche: X contra Y») para darles la vuelta con humor negro.
