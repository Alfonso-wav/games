# Plano de la sala — Minesweeper 3D (T-074)

Autora: Ximena (lookdev-artist). Fecha: 2026-12-15. Mantiene: lookdev. Consulta: narrativa y diseño ANTES de acotar cámara (L-107).
Fuente: lectura de `game/scenes/environment/dark_room.tscn`, `main/main.tscn`, `cine/cine_stage.tscn`, `environment/posters.tscn`, `props/arena_final.tscn` y `scripts/vfx/crt_screens.gd`. Sin editor. Si cambia la escena, se actualiza este plano.
Dibujo: `plano-sala.svg` (misma carpeta).

## Ejes
- Mundo Godot, Main en el origen. **+X = este, -Z = norte, +Y = arriba.** Metros.
- Interior de la sala: x de -1 a 21, z de -21 a 1 (22 x 22 m). El tablero ocupa x 0..20, z -20..0 (bordillos en x -0.15 y 20.15, z -20.15 y 0.15).
- Marcadores: la cámara mira por **-Z local**. Rumbo en grados: 0 = norte, 90 = este, 180 = sur, 270 = oeste.

## Planta (norte arriba)
```
 x:  -1      3       7  9  10      13            19  21
z=-21 +=============================================+  muro NORTE
      | [M3][M1][M5]  <- CRT, cara hacia el sur (z=-20.4)|
      |  M2    M4   (fila alta y=3.35)              |
      | cartel CUOTAS (5.2,-20.98)                  |
      |                                             |
      |                                    cartel NEON (20.98,-13.6) en muro este
      |                                    canaleta E (borde este del tablero, x~19-20)
      |                                             |
      |                  L1 BOMBILLA (10, -10)      |  [L4 respiradero+neon rosa (20.95,-8), muro ESTE]
      |             (colgada de 11.8 m de cable)    |
      |        TABLERO 20x20 (x0..20, z-20..0)      |
      |                                             |
      |   lata plano 2 (9.8, 0.32)                  |
      |   cartel NORMAS (6.3, 0.985) muro sur       |
z=1   +==========+  COMPUERTA (x8..10) +===========+  muro SUR
                 |  plataforma de salida de Tento   |
z=2              |  .  .  .  (sombra del nicho)  .  |
z=4.4            +------ GateLeaf (x7.9..10.1) -----+   nicho T-367: 3.3 m de fondo
```
Elementos con coordenadas:
- **Muros:** norte z=-21.1 (centro), oeste x=-1.1, este x=21.1, sur z=1.1 en dos tramos (x -1.2..8.0 y 10.0..21.2). Grosor 0.2.
- **Compuerta sur:** hueco de 2 m en x 8..10 (centro x=9). Dintel desde y=3.0 hasta el techo (y 3.0..16.1). Rejilla `PLACEHOLDER_GateGrate` en (9, 0, 1).
- **Nicho de la puerta (T-367, leído en `dark_room.tscn` › `RoomCollision`, T-381):** fondo `GateLeaf` en (9, y1.5, **z4.4**), 2.4 x 3.2 m ([historial] ~~z2.1~~). Laterales `NicheWest` (7.9, 1.5, **2.75**) y `NicheEast` (10.1, 1.5, **2.75**), 0.2 x 3.2 x **3.3 m** de fondo ([historial] ~~1 m, z1.5~~): cubren z 1.1..4.4. El nicho mide 2 m de ancho, 3.3 m de fondo y 3.2 m de alto. Detrás de la plataforma de salida quedan ~2.25 m de sombra (z 2.15..4.4) para que la puerta se lea como pasillo y no como armario.
- **Plataforma de salida de Tento:** nicho x 7.85..10.15, z 0.15..2.15 con bordillos (CurbPlatW/E/S). Tento y el CameraRig empiezan en (9, 0.05, 1) (el CameraRig a y=1.05).
- **Tablero:** `Board` + `ArenaFinal` en el origen. Bordillos de 2 m en cada lado: 10 x 10 casillas de 2 m, inferido de los bordillos (comprobar en `config` antes de dar el dato por bueno). Tile visual 1.9 m.
- **Canaleta:** NO hay nodo "canaleta" en las escenas. Es el nombre narrativo del borde este del tablero; los marcadores `End_V1_Gutter_*` la tratan como la franja x ~15.6..20 a z -12 (Tento en x 19.2). Es el hueco entre bordillo y muro, no una zanja modelada.
- **Tablero (diorama):** `Diorama` en (10, 0, -10), ahí va L1 encima.
- **CRT (grupo `Monitors` en (10, 0, -20.4), `crt_screens.gd`):** numeración REAL:

| ID | Nodo | Contenido | Posición mundo (x, y, z) |
|---|---|---|---|
| M1 | PLACEHOLDER_Crt1 | cuotas (la que más se lee) | 10.0, 2.0, -20.4 |
| M2 | PLACEHOLDER_Crt3 | vigilancia (CAM) | 8.9, 3.35, -20.4 |
| M3 | PLACEHOLDER_Crt0 | libro | 7.8, 2.0, -20.4 |
| M4 | PLACEHOLDER_Crt4 | nieve | 11.1, 3.35, -20.4 |
| M5 | PLACEHOLDER_Crt2 | avisos / ticker | 12.2, 2.0, -20.4 |

  Cada caja 1.6 x 1.3 x 1.2 m; pantalla 1.3 x 1.0 a +0.61 m delante (z ~ -19.79), mirando al sur. Fila baja y 1.35..2.65; fila alta y 2.7..4.0. Cuidado: Crt0=M3, Crt1=M1, Crt2=M5, Crt3=M2, Crt4=M4 (no coinciden con el número del nodo).
- **Carteles (`posters.tscn`, quad 1 x 1.5, torcidos y descentrados):** CUOTAS en muro norte (5.2, y2.35, -20.985); NORMAS (house rules) en muro sur (6.3, y2.1, 0.985), mira al norte; NEON AD en muro este (20.985, y2.2, -13.6).
- **Texto real de cada cartel (T-049ac, leído de las texturas `game/assets/textures/poster_*_albedo.png`):**
  - NORMAS (`poster_house_rules`, muro sur, plano 7): título «NORMAS DEL SÓTANO». 1 «NO SE CORRE. LA CASA YA SABE DÓNDE ESTÁS.» 2 «NO SE TOCA LO QUE NO SE HA PAGADO.» 3 «UNA BANDERA ES UNA PROMESA. LAS PROMESAS SE COBRAN.» 4 «SI OYES UN CLIC, NO TE MUEVAS. DESPUÉS, TAMPOCO.» 5 (el 5 en rojo) «LA DEUDA NO CADUCA. TÚ, SÍ.» Pie «LEÍDO Y ACEPTADO. SIN EXCEPCIONES.» y a lápiz «- el contable». **NO lleva «DÍAS SIN INCIDENTES» ni placa con el 0.**
  - CUOTAS (`poster_odds_board`, muro norte): «APUESTAS ABIERTAS» y tablón de cuotas (no releído en T-049ac).
  - NEON (`poster_neon_ad`, muro este): anuncio «ÁMBAR Nº 9» (neón por emisión). No es C3.
  - C3 «ESTE CUARTO LLEVA [ 0 ] DÍAS SIN INCIDENTES»: no existe en ningún cartel.
- **Lata plano 2** (`Shot02_Can`): (9.8, 0.05, 0.32), borde NE de la plataforma, con vapor, etiqueta girada hacia Shot02_Floor (T-049y-w).

## Luces (grupo `room_lights` salvo indicación)
| Luz | Nodo | Tipo | Posición | Notas |
|---|---|---|---|---|
| L1 bombilla | `BulbAnchor/Bulb/BulbLight` | Omni | (10, 4.2, -10) | 9.0, cálida (1, .71, .42), rango 20, con sombra; cuelga de (10,16,-10) con cable 11.8 m, se balancea (`light_swing`) |
| CRT | `Monitors/CrtLight` | Omni | (10, 2.6, -18.9) | 1.2, verdosa, rango 9, parpadeo (`light_flicker`) |
| L4 respiradero | `Vent/VentLight` | Spot | (20.65, 3.4, -8) | 5.0, rosa neón (1, .18, .53), 16 grados, rango 24, apunta al oeste y hacia abajo ~25 grados |
| Relleno plano 2 | `Shot02_FloorFill` (cine_stage) | Spot | (9.9, 1.6, -0.5) | 2.8, cálida; sigue encendida en la partida; NO está en `room_lights` |
| Relleno cartel | `Shot07_SignLight` (cine_stage) | Spot | (6.9, 3.0, 0.2) | 1.1, cálida, ilumina NORMAS; tampoco en `room_lights` |
Niebla: `FloorMist` (22 x 2.4 x 22), `BulbHaze` (9 x 5 x 9 en (10,2.6,-10)), `VentBeam` (rayo del respiradero). Niebla volumétrica global densidad 0.018.

## Alturas clave
| Elemento | Altura (y) |
|---|---|
| Suelo (cara superior de la losa de sala) | ~ -0.12; el tablero/Tento a y=0 (Tento 0.05) |
| Techo (cara inferior) | **16.0** (muros -0.1..16.1) |
| Anclaje del cable | 16.0 |
| Bombilla L1 (centro) | **4.2** (cable de 11.8 m; con el vaivén oscila unos cm) |
| CRT fila baja / alta (centro de pantalla) | **2.0 / 3.35** (caja 1.35..2.65 y 2.7..4.0) |
| Respiradero L4 | 3.4 (rejilla 1.4 alto, 2.4 ancho) |
| Cartel NORMAS / CUOTAS / NEON | 2.1 / 2.35 / 2.2 |
| Tento: cápsula de colisión | 1.4 m de alto (configurable en `character/capsule_height_m`) |
| Tento: ojos | **No definido en la escena.** De pie, estimar 1.0-1.2 m solo para encuadrar (sin medir). [T-381, D-052a] En la derrota Tento cae y queda **tumbado** boca abajo (`defeat` → `defeat_loop`): ojos a ~0.30-0.45 m (sin medir). ([aparcado: Orox, T-278] ~~Orox de pie, ojos a ~1.0-1.2 m~~). Usar siempre los marcadores de abajo en vez de inventar |
| CameraRig (pivote) | 1.05 (cámara de juego a 45 grados, 10 m detrás del pivote) |

## Marcadores de cámara (`cine_stage.tscn`, mundo)
FOV: los planos 02-11 (`Shot*`) no fijan FOV en el marcador: usan el de `CineCamera` = **40** (35-40 mm). Los `End_*` y T5 lo llevan en su nota (la tabla de `end_director.gd` manda). Rumbo/pitch calculados de la matriz; pitch + = mira arriba.

| Marcador | Posición (x, y, z) | Mira a | Rumbo / pitch | FOV |
|---|---|---|---|---|
| Shot02_Floor | 10.35, 0.38, -0.7 | lata en primer termino (abajo izq., a 1,2 m), Tento detras junto a la compuerta (T-049y-w) | 211 / +2 | 40 |
| Shot03_Ledger | 8.35, 1.8, -17.9 | M3 (libro, Crt0) de cerca, de lado | 344 / +6 | 40 |
| Shot05_Hatch | 9.5, 0.12, -1.2 | compuerta sur desde abajo, contraluz | 190 / +39 | 40 |
| Shot06_Cam2 | 6.39, 4.01, -2.65 | picado de CAM 2 desde la esquina (hacia SE) | 142 / -41 | 40 |
| Shot07_Sign | 8.14, 1.14, -1.563 | cartel NORMAS junto a la compuerta | 207 / +13 | 40 |
| Shot08_Tag | 9.3, 1.0, 0.0 | etiqueta del cuello de Tento (primer plano) | 198 / -3 | 40 |
| Shot09_Slab | 10.4, 0.75, -0.9 | Tento frente a la losa, perfil bajo | 219 / -1 | 40 |
| Shot10_Probe | 10.0, 0.5, -1.6 | la vara contra la losa | 213 / -12 | 40 |
| Shot11_Crt5 | 11.3, 1.6, -16 | M5 (Crt2) sola a oscuras | 13 / +6 | 40 |
| End_D1_Room | 17.5, 5.0, -0.3 | general desde la esquina SE: tablero, L1 y CRT al fondo | 322 / -16 | 38 |
| End_D1_Room_Tento | 10.8, 0.05, -8.8 | (Tento) en el charco de L1, mira a camara (SE). Solo actua si d01 lleva `mole` en la tabla | 142 | - |
| End_D3_TileTrunk | 10.05, 0.16, -4.7 | hocico de Tento a ras de losa; L1 detras arriba | 359 / +12 | 67 |
| End_D3_TileTrunk_Tento | 10, 0.05, -6.2 | (Tento) [T-381, D-052a] **tumbado** boca abajo en `defeat_loop` (casco torcido, vara floja), cabeza hacia el sur (180) y hocico hacia la cámara ([aparcado: Orox, T-278] ~~de pie, congelado en la pose de sondeo~~) | 180 | - |
| End_D4_Crt | 9.35, 1.35, -14.9 | M1 (Crt1) de frente, M3 a la izq. | 356 / +7 | 27 |
| End_V1_Gutter_A | 15.6, 0.75, -11.55 | paralela a la canaleta este, mirando +X | 90 / -4 | 38 |
| End_V1_Gutter_B | 15.6, 0.75, -12.45 | fin del dolly (0.9 m en -Z) | 90 / -4 | 38 |
| End_V1_Gutter_A_Tento | 19.2, 0.05, -12 | (Tento) borde canaleta este, mira a camara (oeste) | 270 | - |
| End_V2_Door | 9.7, 0.4, -9.6 | compuerta SUR al fondo; Tento de espaldas en 1er termino | 184 / +4 | 53 |
| End_V2_Door_Tento | 9.3, 0.05, -4.8 | (Tento) de espaldas a camara, mira al sur | 180 | - |
| End_V3_Crt | 8.7, 1.75, -15.3 | M1 y M3 de frente a la altura de pantalla | 3 / +3 | 27 |
| T5_TopDown | 10, 15.4, -10 | cenital, norte arriba, mitad central del tablero con L1 en cuadro | 0 / -90 | 38 |

Las 3 cámaras de rumbo ~180-220 con y bajo (Shot02/05/07/08/09/10) estan en la zona sur (z 0..-1.6), es decir, ven la compuerta y la plataforma; no ven los CRT.

## Lo que NO existe (no lo pidáis)
- **Puerta norte.** El muro norte es ciego (cartel CUOTAS, tuberías, los 5 CRT). La única salida es la **compuerta sur**.
- **Losa levantada / baldosa que se abre.** No hay tile levantado en escena; `End_D3_TileTrunk` es el respaldo: cámara a ras de losa.
- **Nodo "canaleta":** solo es el borde este del tablero (ver arriba).
- **Ventanas, techo abierto, escaleras, segundo nivel.** Techo plano a 16 m, sin claraboya; sala cerrada de 22 x 22 m.
- **Más luces que las 5 de la tabla** (bombilla, CRT, respiradero, 2 rellenos). Sin luz de emergencia, linternas ni sol; fondo y ambiente casi negros (ambient 0.1).
- **Puerta en el muro oeste o este:** tienen tuberías (`WestMain`, `EastSmall`, `DownNW/NE`) y el respiradero; nada practicable.
- **Ojos de Tento como punto de cámara:** no hay nodo; se usan los marcadores.
- Pantallas con más de 5 CRT: no hay M6.
- Cartel en el muro oeste.

## Mantenimiento
Lookdev actualiza este plano y el SVG cuando cambien dark_room, cine_stage, posters o el reparto de CRT. Narrativa/diseño: si una acotación pide algo que no está aquí, preguntar a Ximena antes de escribirla.
