# Arena de «Sondeo» — blockout (T-011)

Versión 1.0 · Level designer · Escena: `game/scenes/levels/blockout/arena_blockout.tscn`
Fuentes: `design/specs/minesweeper3d/T-003-core.md` §1 y §18, `design/data/minesweeper3d/board.json`, `art/briefs/minesweeper3d/brief_3d.md`.

## 1. Objetivo del nivel

Un único espacio: el tablero de 10 × 10 celdas (20 × 20 m) y la plataforma de salida pegada a su borde sur. El jugador sale de la plataforma, entra por la abertura y limpia las 85 losas seguras sin pisar el vacío ni salir del área. No hay ruta crítica fija: la ruta la dicta la deducción.

## 2. Plano (vista desde arriba, norte arriba)

Cada `.` es una celda de 2 × 2 m. Origen (0, 0) = esquina suroeste del tablero. +X al este, −Z al norte.

```
 z=-20  ####################################   <- muro y bordillo norte
        #  9 . . . . . . . . . . row 9   #
        #  . . . . . . . . . . . . . . . #
        #            TABLERO              #
        #         10 x 10 celdas          #
        #         (losas: Board)          #
        #  0 . . . . . . . . . . row 0   #
 z=0    ########## ........... ###########   <- bordillo sur con ABERTURA x 8..10
                 #  [ P S ]  #               <- plataforma (celda -1,4)
 z=2             ############
        x=0       8    10               20
```

- `P` = `PlayerSpawn` en (9,0 ; 0,05 ; 1,0). `S` = flecha de salida (la pone el arte final).
- Columnas: col 0 = x 0..2 (oeste) … col 9 = x 18..20 (este). Filas: row 0 = z 0..−2 (sur) … row 9 = z −18..−20 (norte).

## 3. Medidas (todas de la spec §1 y `board.json`)

| Elemento | Medida |
|---|---|
| Tablero | x ∈ [0, 20], z ∈ [−20, 0] |
| Plataforma | x ∈ [8, 10], z ∈ [0, 2]; arriba a y = 0,05 |
| Suelo de colisión | un único `StaticBody3D` (`CollisionFloor`) con dos cajas planas alineadas: tablero (20 × 0,5 × 20) y plataforma (2 × 0,5 × 2). Parte de arriba en y = 0,05 |
| Muros invisibles | `InvisibleWalls`, 8 cajas de 1,5 m de alto y 0,5 m de grosor, por fuera del contorno de tablero ∪ plataforma. Sin malla. Capa de colisión 1 (la de por defecto) |
| Bordillo visible | `Visual/Curbs`, 8 cajas de 0,3 m de ancho, de y = −0,10 a +0,15 (0,25 de alto, `curb_height_m` = 0,15 sobre la losa abierta). Por fuera del contorno. Sin colisión |
| Abertura | Borde sur, x ∈ [8, 10]: ni bordillo ni muro. La plataforma lleva bordillo y muro en este, oeste y sur |
| Base del tablero | `Visual/BoardBase`, caja oscura con la cara superior a y = −0,02: es el fondo que se ve por las juntas de 0,1 m |
| Losa de la plataforma | `Visual/StartPlatform`, 1,9 × 1,9 m, arriba a y = 0,05, color ámbar para distinguirla (como pide el brief F) |

Las losas no están en esta escena: las genera `Board` por código.

Encaje con el arte final (`brief_3d.md`): bordillo de 0,30 de ancho y cara superior a +0,15 (E), plataforma de 1,90 × 1,90 con arriba a +0,05 (F), losas con arriba en +0,05 / 0,0 (A y B). Las medidas del blockout son las mismas, así que se puede cambiar la instancia sin mover nada.

## 4. Marcadores (`Markers`)

| Nodo | Posición | Uso |
|---|---|---|
| `PlayerSpawn` | (9, 0,05, 1) | Posición inicial del topo, sector 0 (norte). Es el centro de la plataforma |
| `BoardOrigin` | (0, 0, 0) | Esquina suroeste. Referencia para Board |
| `BoardCenter` | (10, 0,05, −10) | Centro del tablero |
| `CameraPivotStart` | (9, 1,05, 1) | Pivote inicial de la cámara (topo + 1,0 m) |

No hay `Goal`, `Checkpoint` ni `Enemy_Spawn`: «Sondeo» no tiene meta física, checkpoints ni enemigos. La victoria es abrir las 85 losas seguras.

## 5. Garantías de contención (topo)

- Cápsula de radio 0,3 m. Las caras interiores de los muros están exactamente en el borde de la zona caminable (x = 0 y 20, z = −20, z = 0 salvo la abertura, x = 8 y 10 y z = 2 en la plataforma), así que el centro del topo llega a 0,3 m del borde y a ninguna otra parte.
- Las esquinas se cierran con solape entre cajas, sin rendijas.
- En la abertura (x ∈ [8, 10], z ∈ [0, 0,5]) no hay muro: la cápsula de 0,6 m cabe en los 2 m de paso. Los muros de la plataforma (x = 8 y x = 10) continúan hasta z = 2,5, de modo que desde la plataforma solo se sale hacia el norte.
- Los muros llegan hasta y = 1,5 con el topo de 1,4 m, y no hay salto: no se pueden sortear.
- Los muros y el suelo usan la capa 1. La cámara no tiene colisión (spec §9.1), así que no la afectan.

## 6. Ritmo y decisiones de nivel

- **Aparición del topo:** en la plataforma, mirando al norte, con la losa (0, 4) resaltada. Es lo primero que ve el jugador. Fuera del tablero, para que empezar sea «llegar» y no «ya estás dentro» (GDD).
- **Qué ve la cámara al empezar:** yaw 0, pitch 45°, distancia 10 m, FOV 60°. Con el pivote en (9, 1,05, 1), la cámara queda en (9, ≈ 8,1, ≈ 8,1), al sur y por encima. Encuadra la plataforma, el bordillo sur y unas 4 o 5 filas del tablero; la fila norte queda fuera de plano hasta que el jugador avance o aleje el zoom (14 m abarcan el tablero casi entero). Es una decisión buscada: el primer sondeo cerca de la salida, y el resto se descubre al avanzar.
- **Primer movimiento:** la abertura estrecha (2 m) obliga a pasar por el centro de la columna 4. Es un pequeño «umbral» de tensión antes del primer sondeo. Desde la plataforma solo hay objetivo hacia (0, 3), (0, 4) y (0, 5), lo que enseña la mecánica de orientación sin ruido.
- **Por dónde se sale:** no hay salida. Se vuelve a la plataforma por la abertura (spec §15.23) y no hay otra forma de abandonar el área. Terminar es victoria, derrota o reinicio (R) en el sitio.
- **Tensión y descanso:** la tensión viene del tablero, no del recorrido. Cruzar el tablero cuesta 5 s (descanso entre deducciones). El bordillo no estorba: es solo lectura visual de límite, con 0,15 m no es un obstáculo (el suelo de colisión es plano).
- **Secretos y caminos opcionales:** ninguno en el MVP, a propósito.

## 7. Qué debe hacer el gameplay-programmer

1. Instanciar `arena_blockout.tscn` como hija de `World/Arena` en Main (posición (0,0,0)).
2. Leer `Markers/PlayerSpawn` para la posición inicial del topo, o seguir usando el valor del JSON (mismo número).
3. Colocar `Board` con el origen en el mismo (0,0,0), de modo que las losas queden sobre `BoardBase` y el suelo de colisión.
4. Comprobar que la capa/máscara de colisión del topo incluye la capa 1.

## 8. Verificación hecha

- El editor abre la escena sin errores de la escena. Captura del editor en vista cenital: el tablero, la plataforma y la abertura se ven alineados con las cotas de la spec.
- No se ha podido ejecutar con `project_run`: la escena Main no la instancia todavía (ese es el siguiente paso) y la escena sola no tiene topo ni cámara.
