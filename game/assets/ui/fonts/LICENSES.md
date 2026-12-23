# Licencias de fuentes (T-049e, descargadas el 2026-12-14, decision D-004)

Todas bajo SIL Open Font License 1.1. Se pueden incrustar en el juego y modificar; no se venden sueltas.
Cada carpeta lleva su `OFL.txt`. Fuente de descarga: repositorio oficial https://github.com/google/fonts (rama main).

| Fuente | Uso | Fichero | Origen (URL) | Licencia | Fecha |
|---|---|---|---|---|---|
| Big Shoulders Stencil (variable opsz+wght) | Capitulos, sello, titulos CRT | `big_shoulders_stencil/BigShouldersStencil.ttf` (en origen `BigShouldersStencil[opsz,wght].ttf`) | https://github.com/google/fonts/tree/main/ofl/bigshouldersstencil | OFL 1.1, (c) 2019 The Big Shoulders Project Authors | 2026-12-14 |
| VT323 Regular | Pantallas CRT y cifras | `vt323/VT323-Regular.ttf` | https://github.com/google/fonts/tree/main/ofl/vt323 | OFL 1.1, (c) 2011 The VT323 Project Authors | 2026-12-14 |
| Reenie Beanie Regular | Letra a lapiz del Contable | `reenie_beanie/ReenieBeanie.ttf` | https://github.com/google/fonts/tree/main/ofl/reeniebeanie | OFL 1.1, (c) 2010 James Grieshaber | 2026-12-14 |

Fredoka (HUD v1, `Fredoka.ttf`) no se usa en las tarjetas (style-guide B10).

## Temas de tarjetas (`game/assets/ui/themes/`)
Escritos a mano en texto; los `.ttf` aun no estan importados (sin `.import`). Fernando (T-049i) abre el editor una vez para importar.
Tamanos para 1920x1080 con alto de mayuscula estimado en 0,70 em (Big Shoulders): verificar en pantalla y ajustar si Carla lo pide.
Tracking de B10.2 convertido a `spacing_glyph` en px (em x tamano). Eje `wght`=2003265652, `opsz`=1869640570.
- `card_chapter.tres`: CardLine1 (46 px, 85 %), CardLine2 (139 px). Tipo base Label.
- `card_house.tres`: CardStamp (185 px, `#A8352A`), CardStampFrame (marco 6 px), CardAccountant (62 px, 80 %).
- `card_crt.tres`: CardCrtTitle/Data/Rec, con variante Alert en azul. Tamanos para monitor de 1024 px de ancho.
- `card_hour.tres`: CardHourTitle (123 px) y CardHourData (48 px, verde CRT).
Uso: `theme_type_variation = &"CardLine2"` en un Label. Giro del sello, grano, estarcido y tipo maquina quedan para escena/shader.
