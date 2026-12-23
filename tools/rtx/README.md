# tools/rtx — Godot con path tracing de NVIDIA (T-628.2a)

Laboratorio fuera del repo: `C:\Users\<usuario>\rtx_lab\` (src, venv, streamline, project, bin, out, scripts). No se sube código del fork, DLL ni binarios.

## Versiones comprobadas
- Fork `https://github.com/NVIDIA-RTX/godot`, commit `49a825dc52` (rama `nvidia-pt-dlss`) -> `4.8.dev.custom_build.49a825dc5`.
- SCons 4.11.1 (venv), MSVC 2022 Build Tools x64, Python 3.13.
- Streamline SDK 2.10.0 (release oficial NVIDIA-RTX/Streamline; coincide con `thirdparty/streamline/include/sl_version.h`). 16 DLL de `sdk\bin\x64` con firma Authenticode Valid, firmante NVIDIA Corporation.
- RTX 4070 SUPER 12 GB, driver 621.40, Vulkan 1.4.357.

## Pasos
1. `git clone https://github.com/NVIDIA-RTX/godot src\godot` y `git checkout 49a825d`.
2. `python -m venv venv\scons; venv\scons\Scripts\pip install scons`.
3. `gh release download v2.10.0 -R NVIDIA-RTX/Streamline -p "streamline-sdk-v2.10.0.zip"`, descomprimir, comprobar firmas con `Get-AuthenticodeSignature`.
4. `build_godot_rtx.ps1` (en esta carpeta): `scons platform=windows target=editor arch=x86_64 d3d12=no angle=no accesskit=no use_streamline=yes tests=no -j12`. Con `d3d12/accesskit/angle=no` no hay que descargar SDK extra. Tarda unos minutos en este PC.
5. Copiar `bin\godot.windows.editor.x86_64*.exe` y las 16 DLL a la misma carpeta (`sl.interposer.dll` se carga con LoadLibrary en ejecucion).
6. Proyecto aparte: `lab_project.godot` (Forward+, Vulkan, 1920x1080, `scaling_3d/mode=6` DLSS, `rendering/pathtracing/async_shader_compilation=false`) y `lab_main.gd` (construye la sala, luces y camara, captura y mide). Se lanza con ventana real:
   `godot...console.exe --path . --resolution 1920x1080 --rendering-driver vulkan -- pt=1 spp=1 out=C:/ruta/on.png` (args: `pt`, `spp`, `dn` 0/1, `dlss`, `bounces`, `warm`).
7. `montaje.py off.png on.png salida.png` (Pillow, `python -I`).

## Errores resueltos
- Con `$ErrorActionPreference = "Stop"` PowerShell aborta por el aviso "msgfmt not found" que scons escribe por stderr: usar `Continue`. No era fallo de compilacion.
- API: `Environment.pathtracing_enabled`, `pathtracing_denoiser` (`RenderingServer.PT_DENOISER_NONE/DLSS_RAY_RECONSTRUCTION`), `pathtracing_max_bounces`, `pathtracing_samples_per_pixel`.

## Resultados
Ver el informe T-628.2a. Imagen: `art/source/3d/_previews/T-628/pt_study_antes_despues.png`.

## T-628.2b: Tento con path tracing (mediciones y configuracion de video)
Scripts: `lab_tento.gd` (escena Tento + estudio; se copia a `rtx_lab\project\` con un `lab_tento.tscn` de un Node3D con el script), `stills.sh`, `bench.sh`, `hoja_tento.py`. Args tras `--`: `mode=still|bench|movie pt spp dn bounces shells fur light=v0..v3 cam=wide|close out tag`. Salida siempre a fichero, no por tuberia (se queda colgado).
Todo con vsync OFF, 1920x1080 con DLSS, Tento = `tento_v31.glb` con `walk_limp`, camara `wide`, luz v1. GPU RTX 4070 SUPER compartida con el escritorio (sin Blender ni otro proceso de computo en la GPU; el Godot del juego abierto, inactivo).

| Config | ms/frame | fps | VRAM Godot MB |
|---|---|---|---|
| Raster sala sola | 2.85 | 351 | 199 |
| Raster Tento 16 capas | 4.79 | 209 | 547 |
| Raster Tento 64 capas | 9.53 | 105 | 569 |
| PT sala sola 1/2/4/8 spp | 11.6 / 17.7 / 29.1 / 52.6 | 86 / 57 / 34 / 19 | 183 |
| PT Tento 16 capas 1/2/4/8 spp | 26.7 / 51.3 / 95.6 / 133* | 37 / 19.5 / 10.5 / 7.5* | 617 |
| PT Tento 32 capas 1 spp | 31.5 | 32 | 653 |
| PT Tento 64 capas 1 spp | 45.7 | 22 | 731 |
| PT Tento 16 capas 1 spp sin denoiser | 20.1 | 50 | 566 |
| PT Tento 16 capas 4 spp sin denoiser | 83.3 | 12 | 566 |
| PT Tento 16 capas 1 spp, 1 rebote | 23.8 | 42 | 617 |

*A 8 spp (y a 4 spp con 32-64 capas, close-up) `ms` se queda en ~133 mientras `gpu_ms` sube (187-260): el reloj de pared satura en ~133 ms; fiarse de `gpu_ms`. nvidia-smi marca 3-6.7 GB usados en total (incluye escritorio).
Close-up, PT 4 spp: 8 capas 96.7 ms, 16 107.9, 32 131.7, 64 133 (gpu 197).

### Pelo
Funciona en PT: capas, cartas y aletas se ven y proyectan luz/sombra; no hay fallo. Con 8 capas ya se lee piel con flequillo; 16 es el minimo sin escalones visibles; 32 es el punto dulce de calidad (+4.8 ms a 1 spp frente a 16: 26.7 -> 31.5, segun la tabla). 64 cuesta +14.2 ms a 1 spp (+45 % vs 32: 31.5 -> 45.7) por poca ganancia. (Corregido en T-628.2c: el texto anterior decia +0.6 ms y +70 %, no coincidia con la tabla.) Recomendado para video: 32 capas. Causa probable (no confirmada) del salto de coste con muchas capas: presupuesto de triangulos skinned del fork (1.5 M/frame para actualizar).
`--write-movie` NO sirve con PT en este fork: saca fotogramas negros. Solucion: `mode=movie out=<prefijo>` guarda cada fotograma del viewport (PRE=30 fotogramas descartados, pose determinista por indice).

### Configuracion de video recomendada (provisional)
1080p, DLSS activo, PT 4 spp, 3 rebotes, denoiser DLSS-RR, 32 capas de pelo: ~130-260 ms/frame, clip de 10 s (300 + 30 de calentamiento) en 4 min 22 s con guardado de PNG (~0.8 s/frame incluyendo escritura). Para 1 min de video: ~26 min. Frame: 1920x1061 al guardar desde la ventana; `pad=1920:1080` en ffmpeg (para el final hay que renderizar a una ventana de altura exacta o con SubViewport).
Clip: `art/source/3d/_previews/T-628/pt_tento_walk_10s.mp4` (h264 yuv420p, 30 fps, 300 fotogramas, 16 MB).
Luz de prueba v3 (no es el look final): v1 + llave calida baja (5.0) + contraluz frio (4.0); Tento ya se lee. Pared demasiado clara: bajar luces calidas en el look final.

## T-628.2c: configuracion de video cerrada, flicker, materiales y receta
Todo con `run.sh <RUTA ABSOLUTA del log> args...` (hace cd a bin, lanza la consola con `--path ../project --resolution 1920x1080 --rendering-driver vulkan res://lab_tento.tscn -- args`, salida a fichero). La ruta del log tiene que ser absoluta.

### Configuracion final (clip v2)
`campos=2.5,1.45,-2.0 camlook=-0.3,0.8,0.5 lens=24 cx=-0.3 cz=0.5 radius=0.6 spd=0.78 shells=32 light=v4 pt=1 spp=4 dn=1 bounces=3 mode=movie tento=1 frames=330 out=<prefijo>`
Salen 300 fotogramas (se descartan 30 de calentamiento). Camara de 24 mm (sensor 36, FOV horizontal 73.7, KEEP_WIDTH). Distancia camara-Tento medida: min 3.20 m, max 4.39 m (>= 2.4 m); Tento entero en cuadro (a 3.2 m ocupa ~65-69 % de la altura). Codificar: `ffmpeg -framerate 30 -i f_%08d.png -c:v libx264 -pix_fmt yuv420p -crf 18` -> 1920x1080 exacto, 300 fotogramas.
Luz v4 (mas lugubre que v3): luna fria 1.3 (0.56,0.67,0.84), llave calida baja omni 1.8 en (1.5,0.9,1.2) rango 3.2, contraluz frio 2.2 en (-0.9,1.5,-0.7), ambiente 0.06; yeso 0.19 y roble oscurecidos (los albedos originales 0.62 quemaban las paredes a crema). Paredes ya no quemadas.

### 1080 exacto
La ventana del editor da 1920x1061 al guardar. Solucion: ventana sin bordes 1920x1080 en (0,0) (arg `bl`, por defecto 1). Medido: viewport 1920x1080 y PNG 1920x1080; ya no hace falta `pad`.

### Flicker (camara fija, medido, 60 fotogramas tras calentamiento, luminancia 0-255)
| Zona | 4 spp dif. media entre fotogramas | 4 spp desv. temporal | 8 spp dif. media | 8 spp desv. temporal |
|---|---|---|---|---|
| Pared (lum 93) | 0.081 | 0.40 | 0.077 | 0.35 |
| Suelo (lum 32) | 0.026 | 0.15 | 0.023 | 0.13 |
| Penumbra (lum 48) | 0.245 | 0.96 | 0.219 | 0.81 |
Maximo puntual 31 (4 spp) y 32 (8 spp) en bordes de penumbra, p99 de 1-2 niveles. Luminancia media por fotograma: 51.07-51.20 (sin parpadeo global). 8 spp mejora ~10 % y cuesta el doble: **4 spp es suficiente para video**; DLSS-RR acumula en el tiempo.
Con Tento cruzando (camara fija, 120 fotogramas): visto en tiras de fotogramas consecutivos ampliadas, sin estelas ni fantasmas en suelo ni pared detras de el, borde del pelo estable con algo de moteado y desenfoque de movimiento en pies y hocico. Medido (menos fiable): residuo medio frente al fondo en la zona que deja libre 6.6 como maximo (media 3.7), pero incluye su sombra y rebote de luz, asi que no separa fantasma de iluminacion real.

### Materiales (probados en PT)
- Bombilla emisiva en `Add` con su luz al lado: funciona, se ve el disco brillante y la luz de la lampara ilumina (visto).
- Cristal de la ventana (`shell_glass`): funciona; con y sin el cristal la imagen es casi la misma. Los discos blancos/azules de la ventana NO son un artefacto del cristal: aparecen igual sin el. Son geometria o luces visibles del exterior de la casa (farola colgada y su halo), no un fallo de PT. Si molestan, ocultar esos nodos.
- Niebla volumetrica (`volumetric_fog`): el render termina (44 ms) pero **PT la ignora**: imagen identica a sin niebla (dif. media 0.08 sobre 255). Alternativa: tarjetas de niebla emisivas/transparentes, o rayos de luz con mallas, o postproceso en el compositor. El brief dice sin niebla volumetrica, asi que no bloquea.

### Receta para poner una escena del juego en este motor
1. Abrir un proyecto aparte en `rtx_lab` (no el del juego), instanciar la escena exportada.
2. Ventana: `--resolution 1920x1080 --rendering-driver vulkan` y ventana sin bordes en (0,0); vsync off; `rendering/pathtracing/async_shader_compilation=false`; `scaling_3d/mode=6` (DLSS).
3. Entorno: `pathtracing_enabled=true`, `pathtracing_denoiser=PT_DENOISER_DLSS_RAY_RECONSTRUCTION`, `pathtracing_max_bounces=3`, `pathtracing_samples_per_pixel=4`.
4. Materiales: fijar a mano los uniforms `source_color` (issue #19 del fork); `_fix_mat` de `lab_tento.gd` lo hace.
5. Grabar con 30 fotogramas de calentamiento y guardar cada fotograma con `get_viewport().get_texture().get_image().save_png(...)`; `--write-movie` da negro con PT.
6. Pose determinista por indice de fotograma (`t=(frame-30)/30`); salida a fichero con ruta absoluta; nunca por tuberia.
7. Cabello 32 capas; luces sin sombras pequenas innecesarias; sin niebla volumetrica.

### Limitaciones y notas de medicion
- Los ms de las pruebas sueltas de esta ronda (99-159 ms de GPU con Tento, 42.65 sala sola, 44 con niebla) se tomaron con GPU posiblemente compartida (otro Godot 4.8 abierto, nvidia-smi 100 %); no sustituyen a la tabla de T-628.2b. El tiempo del clip v2 no se midio (el modo movie no imprime estadisticas).
- Clip: `art/source/3d/_previews/T-628/pt_tento_walk_v2.mp4`. Hoja: `art/source/3d/_previews/T-628/pt_tento_sheet_v2.png`.

## Paseo (T-628.4e)

Graba el paseo de Tento (77 s, cortes en 13.0, 52.5 y 68.0 s) con el motor path tracing, sin tocar el juego.
La imagen sale del motor PT; el sonido, del motor normal (`house_walk.tscn`), porque `--write-movie` con PT da negro.
Lo que se ve y lo que se oye vienen de la misma funcion pura `house_walk.gd.evaluate(t)`: no hay logica copiada.

Preparacion (un solo comando, repetible, tras cambiar algo en `game/`; T-628.4g):
```
python tools/rtx/sync_walk.py              # copia lo que difiera (escenas, scripts, JSON, audio, .glb y lo que citen por res://) e importa con los dos motores
python tools/rtx/sync_walk.py --check      # solo compara (sale 1 si hay diferencias)
python tools/rtx/sync_walk.py --no-import  # copia sin importar
```
Sale 0 bien (ultima linea `SYNC_OK`), 2 si un .glb esta a medias (otro agente lo guarda: relanzar), 3 si falla el import.
Nunca borra ni escribe en `game/`; ignora los ficheros que empiezan por `_` (temporales de otros agentes). Logs en
`rtx_lab/sync_import_pt.log` y `sync_import_ref.log`. Comprobar el .glb de la casa: sha1 igual en `game/` y `rtx_lab/project`.
Una seccion (argumentos `clave=valor`, sin guiones; segundos de entrada, 30 fps):
```
bash tools/rtx/run_walk.sh C:/Users/usuario/rtx_lab/A.log from=12 to=15 out=C:/Users/usuario/rtx_lab/out/A/ [scene=real|box|res://... warm=20 cwarm=20 shells=32 spp=4 bounces=3 lag=2 pt=1]
bash tools/rtx/audio_walk.sh 12 15 C:/Users/usuario/rtx_lab/out/A.wav
bash tools/rtx/mux_walk.sh C:/Users/usuario/rtx_lab/out/A 12 15 C:/Users/usuario/rtx_lab/out/A.wav C:/Users/usuario/rtx_lab/out/A.mp4
```
Paseo completo: `from=0 to=77.5` en una llamada, o por secciones (13 / 39.5 / 15.5 / 9.5 s) y `concat -c copy`.
Estimacion medida: 0.14 s/fotograma sin Tento en plano y 0.58 s con el pelo, unos 5-22 min para 2325 fotogramas
(mas 10-45 s de arranque y 20 fotogramas de calentamiento por lanzamiento).

- Reanudar: si se corta, se relanza el mismo comando; empieza en el primer PNG que falte y no repite ninguno.
- Retardo: la imagen del viewport llega 2 pasos tarde con PT+DLSS (`lag=2`, medido en los cortes). Con 1 el corte sale un fotograma tarde.
- Calentamiento: los 4 primeros pasos no sirven; 16-20 dan unos 49 dB contra una imagen de referencia con 58 pasos.
- Pose y camara: `... --path ../project res://walk_pt.tscn -- dump=out.txt times=0,13,24.8` (motor PT o normal; no renderiza) y se compara.
- El motor normal en modo pelicula no funciona con `--headless` (segfault): `audio_walk.sh` abre una ventana de 320x180.
- Luz (T-628.5): está en la escena (`LIGHTS` y `WINDOWS` en `house_real.gd`, niveles y exposición en `house_walk.json`, luna y
  ambiente en `house_walk_real.tscn`). `fill=E` solo sirve ya para ver geometría a oscuras: pisa el ambiente de la escena.
- Fotogramas sueltos: `stills=3,15.5,24` en vez de `from/to` (siempre se regraban). `mask=1` pinta a Tento de blanco quemado.
  Con las dos carpetas, `python tools/rtx/measure_light.py <buena> <mask>` da luminancia de Tento y de su fondo, borde legible,
  negro y quemado por fotograma.
- **Los `stills` no dan un nivel de brillo fiable** (medido): al saltar entre planos la imagen entera puede salir hasta ×2 más
  clara y `warm=40` no lo corrige. En toma continua no pasa. Para ajustar o medir exposición, graba un tramo corto con `from/to`.
- `rr=0` quita DLSS-RR (imagen con ruido): sirve para contrastar el nivel real de luz.

Escena (T-628.4g): `scene=real` (por defecto) usa `house_walk_real.tscn` (casa real); `scene=box` la caja gris de 4e.
`cwarm` (por defecto = `warm`) son los pasos de calentamiento extra antes de cada corte de plano (13.0, 52.5, 68.0 s) para que
el primer fotograma tras el corte salga limpio (medido 61 dB contra una referencia con 80 pasos). Al final imprime
`WALK_PT_FIN faltan=N`: PNG que faltan (0 = completo).
Hoja y clip de prueba: hoja de contacto con 8-12 fotogramas en `art/source/3d/_previews/T-628/walk_house_sheet.png`;
clip de 11 s (47.5-58.5, incluye el corte de 52.5): `run_walk.sh ... from=47.5 to=58.5`, `audio_walk.sh 47.5 58.5`, `mux_walk.sh` (330 fotogramas, con sonido).
