# T-146e — Revisión de contraste Orox / losa / números (Carla, directora de arte)

Modo desarrollo, una ronda, sin capturas nuevas. Revisadas: `game/tests/captures/T-146d_board.png` y `T-146c_board.png`. Identidad: `studio/IDENTIDAD.md` (lúgubre, hiperrealista, luz de cine). Orden del CEO: mate, más contraste, menos brillos. Lecciones aplicadas: L-188 (Orox solo se juzga contra losa clara) y L-194 (medir la luz antes de fijar un objetivo).

## Lo que veo

- T-146d: la losa ya no es un agujero negro. Las manchas iluminadas son ámbar mate con dibujo legible y sin brillos. Cumple "mate" y "menos brillos". Pero son islas: casi todo el plano sigue negro entre ellas. A cámara de juego Orox pasará la mayor parte del tiempo sobre ese negro.
- T-146c (antes): la silueta de Orox solo se leía por el borde cálido y por el azul del suelo. El cuerpo se fundía con el fondo.

## Números (ΔL* = Orox o número frente a fondo)

| Pareja | Orox L* 17,7 contra | ΔL* | Lectura |
|---|---|---|---|
| Pico iluminado (57) | losa clara | ~39 | Se lee bien |
| Mediana iluminada (26) | losa típica | ~8 | No se lee |
| Sombra (12–25) | resto de la losa | -6 a +6 | No se lee |

| Pareja | Número L* 85 contra | ΔL* | Lectura |
|---|---|---|---|
| Pico (57) | losa clara | 24–28 | Justo en el límite de 25 |
| Losa típica (~42 de referencia) | losa típica | ~43 | Se lee bien |

## Veredicto

**Números: vale con retoque.** Contra la losa típica sobran 43. Solo contra los picos se llega al límite. Basta con no dejar que los picos suban más.

**Orox: no vale.** ΔL* ~8 en la mediana y negativo en sombra. Para un personaje negro, más ganancia de albedo no arregla eso. Con 3,5 ya está en el techo de lo que da la luz actual (L-194), y subir más quemaría los picos y mataría los números. El problema es de luz, no de textura.

## Opciones (la recomendada, primera)

**A (recomendada). Luz de relleno local baja y fría junto a Orox, más rim light en el traje.**
Una luz puntual o spot de energía baja, azul-grisácea, que sigue a Orox y alumbra un círculo de losa de ~1,5 m a su alrededor. Se suma un rim suave por detrás para que el traje facetado devuelva líneas (ya lo previsto en T-145.1).
- Coste: 1 luz local y 1 rim en la escena de Orox. Sin tocar el shader ni la ganancia. Lookdev/Ximena, 1 iteración.
- Riesgo: si el relleno es plano o muy brillante, queda un "foco de escenario" y se pierde la oscuridad. Mitigación: energía baja, caída rápida (radio ≤ 2 m), sombra suave, tono frío frente al ámbar de la losa. Objetivo medible: losa junto a Orox L* ≥ 40, sin pasar de 60 en ningún punto.
- Look: refuerza el contraste cálido/frío de cine. Es lo más fiel a la identidad.

**B. Bajar la ganancia a 3 y salvar los números.**
Los picos bajan a L* ~50 y el ΔL* del número sube a ~35.
- Coste: un parámetro, 5 minutos.
- Riesgo: la losa típica baja a ~22 y Orox se funde aún más. Solo arregla los números, no el problema principal. Útil como complemento de A, no sola.

**C. Subir el borde del ojo (ojos azules más intensos).**
Los ojos dan el punto de lectura aunque el cuerpo se pierda.
- Coste: un parámetro de emisión.
- Riesgo: hay techo en el AgX (L-076) y colisión con el 1 `#2FA8FF` y el 4 `#6B2DFF` (ΔE00 ≥ 10 exigido en T-145.1). Orox se lee como dos puntos flotando, no como personaje. Insuficiente por sí sola.

## Recomendación

Aplicar **A**. Añadir **B** solo si, tras A, los números siguen cerca del límite (ΔL* < 25 en picos). Descartar C como solución única.

Tras A: una captura a cámara de juego con Orox sobre losa clara y con losa típica, medir ΔL* (objetivo ≥ 25 de Orox contra la losa de su entorno inmediato) y pasar la lectura de números.

La decisión de estilo (relleno frío local sobre un tablero ámbar) afecta al look. Si el Productor quiere llevarla al CEO, esta es la opción que Carla defiende.
