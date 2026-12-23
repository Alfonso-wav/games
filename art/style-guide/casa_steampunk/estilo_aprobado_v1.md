# Casa steampunk — estilo aprobado, v1

T-629.3 · Johannes, director creativo · 2026-12-23
Vale para: vídeos de la casa, el nivel jugable (T-629) y escenas nuevas del mismo mundo.

**En una frase:** una casa vieja que se mantiene caliente en mitad de una noche fría; cada luz tiene un objeto que la da y lo demás se queda en sombra.

## 0. Qué está aprobado y qué no

- **[CEO]** Aprobó el vídeo completo de 77 s (D-086): «está guapísimo […] me ha gustado mucho todo así en general». Aprobó **el conjunto**, no cifras sueltas.
- **[v1]** Lo que se ve en la v1 o consta en sus datos. Es la referencia que hay que igualar.
- **[JM]** Criterio mío para repetirlo. Se puede discutir.

**Fuentes.** Nueve fotogramas de la v1 (commit `709662d`), mirados a ojo: 150, 420, 530, 720, 930, 1410, 1800, 1980 y 2220. No he visto el vídeo en movimiento ni he escuchado la mezcla.
**Si los ficheros de `game/` no coinciden con las imágenes, mandan las imágenes.** La luz se está retocando (T-628.5b): el cielo con degradado, los faroles extra del porche, el foco de luna del recibidor y la luz que sigue a Tento no salen en esta v1. `MoonRim` tampoco es de la v1: no está en el commit `709662d` (comprobado por el Productor).

## 1. Paleta

HEX de las guías `dy_*` / `sp_*` y de las luces del proyecto; no son píxeles medidos del vídeo.

| Papel | Color | Dónde |
|---|---|---|
| Luz cálida | `#FFBE86` bombilla · `#FFC68A` gas y apliques · `#FFC27A` farol | Interior y porche |
| Fuego | `#FF8A3C` | Solo la caldera y su reflejo en el barro |
| Ventana encendida | `#FF9A45` | Pocas, contra una fachada casi negra |
| Luz fría | `#8FAAD6` | Luna: pizarra, suelo, dormitorio tras el apagón |
| Maderas | `#3B2A1F` · `#36201A` · `#4A3A2C` · `#2F2820` | Friso, suelo, fachada |
| Papel pintado | Verde oliva apagado, rombos hueso (a ojo) | Recibidor y estudio; con luna vira a verde azulado |
| Metal | Latón `#8A7448`, cobre `#7A5B44`, óxido `#6B3A1F` | Herrajes, tubos, reloj |
| Acento rojo | Estandarte de Tento; sangre de buey `#4A231C` en el sillón; manta | Un rojo dominante por plano |

- **[v1]** Naranja contra azul es todo el contraste de color. No hay un tercer color de luz.
- **[JM]** El rojo más vivo es siempre el estandarte. Si un mueble compite, se apaga el mueble.

## 2. Materiales y desgaste

- **[v1]** Tablones de tonos desiguales, veta visible y juntas oscuras; friso de caoba con brillo solo al rozarlo la luz.
- **[v1]** Papel con regueros de óxido que bajan; techo manchado; cuero agrietado; herrajes con óxido a parches; valla torcida, tablas repuestas, barro con charcos.
- **[v1]** El steampunk se dosifica: reloj de torre, tubos de cobre, caldera, latón. La casa es de madera; la máquina está adosada.
- **[JM]** El desgaste tiene causa: agua hacia abajo, roce donde toca la mano, hollín sobre la llama. Reglas D1–D7 en la [guía de mobiliario](../mobiliario_steampunk/style-guide.md).

## 3. Luz

1. **[v1] Cálido dentro, frío fuera.** Se tocan en umbrales: puerta, ventana, charco. El plano de la puerta abierta (17,7 s) es el modelo: papel cálido, suelo ámbar, raya de luna y campo azul detrás.
2. **[v1] Fuentes visibles o deducibles:** farol, lámpara de gas, aplique, bombilla, caldera, ventanas, luna. Una luz cálida principal por cuarto.
3. **[v1] Sombra dura y con dibujo:** bordes diagonales en la pared, siluetas en el suelo.
4. **[JM] Cuánta sombra:** entre un tercio y la mitad del cuadro muy oscuro, pero con una forma legible siempre. Oscuro es estilo; ilegible es fallo.
5. **[v1] Apagón (61,5–68 s):** la bombilla falla a tirones durante 1,5 s y muere. Quedan el pasillo ámbar al fondo y la luna sobre la cama. La luz que muere cuenta algo; las que quedan ya estaban antes.
6. **[JM]** Si a Tento no se le lee, primero se mueve la cámara, la marca o una fuente del decorado. Una luz sin objeto es el último recurso y no debe notarse.
7. **[v1]** Aire limpio, sin niebla: el render con path tracing no la admite (L-431). La profundidad sale de cuartos encadenados con luz distinta.

**Exposición de partida [v1]:** exterior 1,8 · recibidor 2,6 · estudio 1,4–1,8 · dormitorio 2,2. Los cambios se hacen durante un movimiento, en 1,5–2 s. Cambian con las luces: son punto de partida, no norma.

## 4. Cámara y encuadre

- **[v1]** Una sola óptica, **24 mm**. Exterior a 1,3 m del suelo; interior a 1,55 m (dormitorio, unos 1,25 m). Sin temblor.
- **[v1]** La casa se presenta entera, de frente y en plano fijo, con mucho negro alrededor. Tento es pequeño frente a ella.
- **[v1]** Dentro, la cámara **ya estaba allí**: espera a Tento y luego lo acompaña despacio. La puerta hace de telón.
- **[v1]** Tento nunca mira a cámara. Cruza marcos, da la espalda, se para.
- **[JM]** Cada plano interior tiene un marco (puerta, viga, mueble) y una segunda luz al fondo.

## 5. Montaje y ritmo

- **[v1]** 77 s, cuatro planos, tres cortes (13,0 · 52,5 · 68,0 s). El plano central dura 39,5 s y pasa de cuarto en cuarto sin cortar.
- **[v1]** Paso cojo: 1,0 m/s fuera, 0,65 m/s dentro. Paradas de 4,5 s en el estudio y 10,7 s en el dormitorio.
- **[v1]** El final repite la cámara exacta del principio. La casa se cierra y se apaga por ventanas (71,5 · 73,0 · 75,0 s).
- **[JM]** Se corta cuando cambia lo que sabemos, no para dar energía. Primero espera, luego gesto, luego consecuencia.

## 6. Sonido

Del diseño de audio (`audio/T-628_paseo.md`); los niveles son de ese documento, sin comprobar de oído.

- **[v1]** Sin música y sin voz. Viento, vapor, reloj y cama de sala; cada cuarto suena distinto.
- **[v1]** Fuera manda el viento (-12 dB); dentro queda sordo (-20 dB) y mandan los pasos, la madera y la vara.
- **[v1]** Tres silencios: antes de abrir la puerta (14,1–15,1 s), tras el apagón (solo viento) y tras la última ventana.
- **[JM]** Un sonido fuerte por escena. Aquí, el portazo (-4 dB). Las ventanas se apagan mudas: el susto está en no oírlas.

## 7. Límites conocidos de la v1: no son estilo

No se copian ni se defienden como intención.

| Límite | Dónde | Qué se busca |
|---|---|---|
| Recibidor casi negro | 13–15,5 s (se ve en el 420) | Puerta, friso y suelo legibles antes de que se abra |
| Tento en silueta, pelo casi negro | Casi todo el interior | Cabeza, hombro y vara separados del fondo |
| Cielo negro liso | Planos 1 y 4 | Noche con degradado frío; el tejado se recorta |
| Tento pequeño fuera | Plano 1, ~15 % del alto a los 5 s (a ojo) | Que se encuentre a la primera, sin perder la escala de la casa |

**Vistos por mí en los fotogramas, por confirmar:**
- El cristal de la puerta sale como un rectángulo blanco quemado (530) y compite con Tento.
- A los 74 s la ventana del recibidor sigue ámbar (2220), aunque los datos la apagan a los 71,5 s. Puede ser el farol sobre la cortina. Debilita el final.

## 8. Hacer y evitar

| Hacer | Evitar |
|---|---|
| Empezar por el objeto que da la luz | Subir la luz ambiente para «que se vea» |
| Dejar ventanas apagadas | Fachada encendida entera |
| Reflejos ámbar en charcos y latón | Neón magenta o cian, humo de relleno |
| Desgaste con causa y asimetría | Óxido uniforme, engranajes de adorno |
| Cámara lenta que espera | Temblor, zoom, cortes para tapar |
| Silencio antes del gesto | Música que explique la emoción |

## 9. Criterios medibles para un brief

**[JM]** Objetivos para piezas nuevas. **No están medidos sobre la v1**, y alguno no lo cumpliría (véase § 7). L* sobre el fotograma final.

1. Toda luz de la escena tiene un objeto o una fuente natural con nombre. Excepciones: 0, o escritas en el brief.
2. Como mucho el 25 % del cuadro interior con L* < 3. Ningún tramo de más de 1 s sin una forma legible, salvo negro de guion.
3. Tento contra su fondo: ΔL* ≥ 12 en al menos la mitad de la silueta.
4. Blanco quemado (L* > 98) solo en llama o filamento, ≤ 0,5 % del cuadro.
5. Exterior de noche: entre 3 y 5 ventanas encendidas, y nunca la mitad o más de la fachada.
6. 24 mm en todos los planos. Cámara < 2 m/s y < 60 °/s, a ≥ 0,2 m de cualquier superficie.
7. Tento, ≤ 85 % del alto del cuadro.
8. Apagón: la luminancia media cae entre un 60 y un 85 % y queda estable en ≤ 0,5 s.
9. Audio: pico ≤ -1 dBFS y al menos un silencio de ≥ 1 s antes del gesto principal.

**En el nivel jugable [JM]:** se heredan paleta, materiales, luz con motivo y sonido por cuartos. La cámara de autor, no: el jugador se detiene y mira donde quiere, así que los criterios 2 y 3 se comprueban en todo el recorrido. Los valores de luz y exposición hay que reajustarlos si el nivel no usa el mismo render.

## Enlaces

Identidad: `studio/IDENTIDAD.md` · Guion: `art/briefs/T-628_paseo_tento.md` · Datos de cámara y tiempos: `game/data/cinematics/house_walk.json` · Muebles: `art/style-guide/mobiliario_steampunk/style-guide.md`
