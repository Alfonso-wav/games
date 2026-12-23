# Tento — ficha de personaje

T-558 · Director creativo (Johannes) · 2026-12-18 · Modo desarrollo
**Estado: canon.** Protagonista de *El Cuarto de Abajo* (GDD v4.0, aprobado en D-075).
**Fuentes que mandan:** GDD `design/gdd/minesweeper3d/gdd.md` v4.0 (§1, §4, §6.3–§6.4, §10) y la **Parte T** de `design/specs/minesweeper3d/T-003-core.md` v2.11 (T.1–T.8). **Si chocan, manda la Parte T.** Esta ficha no fija tiempos ni frames: los cita. Identidad: `studio/IDENTIDAD.md`.
Código: `mole`, `MoleController` (L-011, T.1). Modelo: `tento_v31.glb` (T.7).

## 1. Quién es

**Un topo europeo viejo, cojo y profesional, que la casa tiene apuntado como el lote 0417 y que debe 3.112 fichas.** Baja cada noche al sótano de *Empeños El Regreso* a sondear un suelo con quince cargas, mientras arriba apuestan a si vuelve a salir (GDD §1).

- **El lote 0417.** Para la casa no es nadie, es un artículo. Lo nombra por número en las pantallas («LOTE 0417», «NADIE PREGUNTA POR 0417», «LOTE 0417: SIN DEVOLUCIÓN») y por especie («EL TOPO DUDA», «EL TOPO NO ES SOCIO»). **La casa nunca dice «Tento».** El nombre es solo del jugador.
- **La deuda: 3.112.** Empieza cada sesión en 3.112 y **nunca baja al cerrar una ronda**. Si gana, PAGA +40 → DEBE 3.072 y, a los 1,4 s, INTERESES +52 → DEBE 3.124 (GDD §6.4; T.5, `house._debt_rule`). Tento lo sabe y vuelve a bajar igual. Ese es el chiste, y no se explica con una sola palabra.
- **La pierna izquierda.** Se la rompió una carga en su primera ronda. Quedó rígida: la rodilla casi no se dobla, el pie va girado hacia dentro y la arrastra en cada paso. La cicatriz sin pelo del muslo izquierdo lo confirma (GDD §4.2). La férula de alambre y trapo no tiene modelo: está **[reservada]** para M3 (T, preámbulo).
- **El oficio.** Es la única pieza de la casa que lee el suelo. Por el hocico le llega un temblor que le dice **cuántas** cargas hay alrededor, pero no dónde. La casa lo proyecta en el aire para el público (GDD §1). No es una víctima que llora: es un profesional cansado metido en un trabajo absurdo (GDD §4.3).
- **Por qué sigue.** Cada victoria le acerca a pagar, aunque los intereses se encargan de que no llegue nunca. Y abajo, con la vara, es bueno. Fuera del sótano no sabemos qué es.

## 2. Voz y gesto

**No habla.** No tiene diálogo ni voz con palabras (GDD §10, Audio). En los textos de juego habla la casa: el Contable firma a lápiz (`cine_signature`) y las pantallas cantan las cuotas. Tento solo tiene voz en lo que hace con el cuerpo y en lo que suena: la vara, el pie que arrastra y el «toc» en la losa.

| Momento | Gesto (clip) | Sonido | Qué cuenta |
|---|---|---|---|
| Reposo | `idle` + `idle_sniff_add` cada 4–8 s: el hocico olfatea, las vibrisas tiemblan (T.6) | Nada propio. **Sin respiración audible** | Nunca está quieto del todo; trabaja hasta parado |
| Andar | `walk_limp_slow` / `walk_limp`: un paso malo, uno bueno y un arrastre; al parar clava la vara (`stick_plant`) (T.6) | Paso malo, paso bueno, arrastre y vara | La herida, sin texto. 1,25 m/s de techo (T.2) |
| Sondear | `probe`: alza la vara, golpea la losa, acerca el hocico a escuchar (T.3) | Golpe metálico seco (`probe_tap`) | Por un instante se queda apoyado solo en la pierna buena |
| Bandera | `flag_throw`: saca la bandera del carcaj y la lanza por encima del hombro derecho (T.8) | Carcaj, silbido y clavado | Oficio sucio y sin cortesía |
| Duda | Sin clip propio: sigue el reposo | Sube el murmullo de arriba | **La duda la cuenta la casa** («EL TOPO DUDA»), no su cuerpo |

**Regla de voz:** el hocico es lo más expresivo que tiene, porque el tema es el tacto (GDD §4.2). Los ojos casi no se ven, no emiten luz y **no se hace ningún chiste sobre la vista**. La vara va siempre en la mano derecha, el lado contrario a la pierna mala.

## 3. Lo que ve el jugador

**Victoria (GDD §6.4; T.5).** Tento **no celebra**. Da dos golpes de vara contra el suelo (`victory`, f9 y f18, con polvo) y se queda apoyado en ella (`victory_loop`). Arriba suena el timbre y la compuerta se entreabre con una franja de luz blanca. Las pantallas anotan el pago y, enseguida, los intereses.
- **Solo la primera victoria:** desde el techo baja un gancho oxidado con la **lata 0417 abierta y vacía**. Se para delante de él con un golpe metálico. Tento levanta el hocico hacia la lata **sin tocarla**, y la lata sube vacía. **No recibe nada: solo debe menos.** No se le monta nada en el cuerpo (T.5, T-4).

**Derrota (GDD §6.4; T.4).** Una caída hacia delante, con la vara escapándosele de la mano. El fogonazo le pilla en el contacto con el suelo, cara contra la losa (~~a media caída~~ T-577: ver T-003 v2.13 T.4.1 — boca abajo, contacto f10), y llega el corte seco a negro con el pitido de oído. Cuando vuelve la imagen, Tento está **tumbado boca abajo, tiznado e inmóvil**, con los bigotes caídos y la vara floja a un palmo de la mano. Sin tos, sin respiración y sin gesto (D-055 a). **Está vivo:** la ronda siguiente entra por la compuerta como si nada (GDD §4.1). El mensaje lo pone la casa (`defeat_01..03`).

## 4. Lo que no se cuenta nunca

1. **Quién lo empeñó, ni cuándo ni por qué.** La etiqueta del cuello (`tento_tag_label`: LOTE 0417, una fecha, DEBE 3 112, sello de la casa) da una fecha y no la explica.
2. **La primera ronda.** Ni flashback ni rótulo. Solo la cuentan la cojera y la cicatriz.
3. **Si alguna vez sale.** La compuerta se entreabre en la victoria, pero nunca le vemos cruzarla.
4. **Su dolor.** No se queja, no tose (la tos solo vive en el rótulo `crt_ticker_17`, D-055 a), no jadea, no llora.
5. **Su muerte.** No muere en pantalla. Sin sangre ni restos (GDD §4.1).
6. **Lo que hay arriba.** Solo se oye: el murmullo, los aplausos, el timbre.

**Línea roja del tono:** se ríe la casa, nunca la cámara. Ningún texto se burla de la vista, del cuerpo ni de la herida (GDD §10, Narrativa). Tento no hace monerías ni mira al jugador.

## 5. Referencias para arte y sonido (inspiración, no copia)

Detalle y enlaces: `design/reference/minesweeper3d/T-558-referencias.md`.
- **Arte (artista 3D).** El topo europeo real (*Talpa europaea*): hocico con miles de órganos de Eimer, receptores del tacto y la vibración. Justifica que el hocico sea su órgano de lectura. Las texturas táctiles de los sótanos de Švankmajer: pelo apelmazado, polvo de carbón, garras gastadas. La escala de Little Nightmares: un cuerpo pequeño en una sala hecha para personas (×6,67, GDD §3.2). **Restricciones vinculantes:** GDD §4.2 (sin linterna ni gafas, sin bastón blanco y sin parecido con ningún topo conocido).
- **Sonido (sound-designer).** La herida se oye en la asimetría del paso: el malo más sordo, el bueno más firme, el arrastre áspero sobre el cemento. Los foleys de prótesis y muletas del cine negro: madera o hierro que carga peso. El silencio como base (GDD §10). **Prohibido:** voz con palabras, tos, respiración y jadeo.

## 6. Avisos al game-designer (no cambian esta ficha)

- **T.4 dice «casco torcido»** dos veces. GDD §4.2 dice «nada de casco de obra», y la tabla de V de la misma spec dice «sin casco ni chaleco; manda el GDD». Es un resto del Tento v1 (`brief_tento_v2.md`). Esta ficha no describe ningún casco. Hay que corregir la Parte T y, si `tento_v31` lo lleva aún, que el CEO lo vea en el juego.
- **T.6 dice «Tento lleva el borde cian».** El GDD D1 fija un contraluz **ámbar** de bombilla, y el cian es solo el derrame del gobo cuando Tento está sobre la losa objetivo. Esta ficha no fija el color del borde: manda la guía de estilo.

**Aparcado:** Orox (`orox.md`, anexo A del GDD) no sale en ninguna escena ni en ningún texto de Tento.
