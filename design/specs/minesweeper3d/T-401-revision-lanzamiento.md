# T-401 — Hoja de revisión: lanzamiento de bandera (T-392.1)

Autor: Kenji. Para: el CEO. Fecha: 2026-12-17. Identidad: `studio/IDENTIDAD.md` (lúgubre, imperfecto, gesto de oficio sin cortesía).
Qué se revisa: Tento, cojo, saca una bandera del carcaj y la clava en la losa. Versión procedimental de Fernando; después llegará el clip de Paco. Fuente: `T-003-core.md` §T.8 y `research/T-394-lanzar-clavar.md`. Las cifras son de diseño y pueden moverse.

## A. Qué mirar (a cámara de juego, sin acercarse)

1. **Se lee a distancia.** Bien: se ve que saca algo de la espalda y lo lanza. Fallo: parece un salto o un temblor sin más.
2. **Anticipación (0,23 s, suelta en f7; spec v2.7).** Bien: Tento se para, carga y suelta. Se nota el aviso sin que sea lento. Fallo: sale de golpe o se queda esperando.
3. **Cojera.** Bien: el peso va en la pierna buena y la mala acompaña. Fallo: planta firme, o los pies deslizan.
4. **Vuelo (0,45–0,60 s).** Bien: arco corto, punta por delante, media vuelta. Impacto a los 0,68–0,83 s (típico 0,73). Fallo: flota, atraviesa la losa o llega recta como un dardo.
5. **Clavado.** Bien: golpe seco, se hunde 5–7 cm, polvo corto y queda torcida un punto. Fallo: se queda encima, se entierra entera o queda perfecta.
6. **Oscilación (ζ 0,20, ~8 Hz; v2.6).** Bien: el mástil vibra unos 0,4 s y se calma. La tela va un poco por detrás. Fallo: dura más de 0,5 s, se mueve de golpe o el mástil y la tela van a la vez.
7. **Carcaj.** Bien: 3 banderas, falta una en la mano y vuelve sola a los 0,6 s. Fallo: se ven menos de 2, o la bandera de la mano no es la que falta.
8. **Sonido.** Bien: sacar (al empezar), silbido (en la suelta), golpe (en el impacto), sin repetir la misma variante dos veces. Fallo: el golpe suena antes de tocar la losa, o no suena.
9. **Parón de impacto (hitstop, 0,05 s; rango 0,03–0,07; spec T.8 v2.6).** Bien: se nota un tirón mínimo en el impacto. Fallo: congela a Tento o al sonido, o dura tanto que parece un cuelgue.
10. **Estado.** Bien: el contador baja justo en el impacto, no antes. Fallo: baja al pulsar.

## B. Pruebas de mano

1. **10 toques rápidos** de bandera sobre la misma losa. Debe salir 1 bandera y 9 avisos de bloqueo. Cero banderas duplicadas.
2. **Quitar bandera** de una losa ya marcada. Debe ser el gesto de siempre, sin lanzamiento. Quitar con la bandera aún en el aire: bloqueado.
3. **Reinicio en pleno vuelo** (tecla de reinicio, R). Todo desaparece al instante: sin bandera huérfana, contador 15, carcaj en 3. Repetirlo 5 veces seguidas.
4. **Derrota o pausa en vuelo.** Con pausa, todo se congela y aterriza al reanudar. Con derrota, la bandera en el aire se borra.
5. **Andar tras soltar.** Tras la suelta, Tento camina y la cámara gira. Pero no deja sondear ni marcar hasta el impacto. Antes de la suelta (0,23 s) no se mueve.
6. **Lejos y cerca.** Una losa a la distancia mínima y otra a la máxima. El vuelo debe ser algo más largo en la lejana.

## C. Formato de nota al autor

Una línea por nota: **punto — qué cambiar — a quién.**

- Fernando: tiempos, vuelo, vibración, bloqueos, carcaj, sonido cableado, hitstop.
- Paco: clip de lanzamiento (pose, peso, cojera, momento de la suelta).
- Alfonso: decisiones de estilo o alcance.
- Miriam: medición y capturas.

Ejemplo: «6 oscilación — dura demasiado, que se pare a los 0,4 s — Fernando».

Los cambios de tiempo y de ángulo son datos de `mole.flag_throw_*`. Se ajustan sin tocar el código.
