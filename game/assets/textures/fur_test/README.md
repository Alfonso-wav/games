# fur_test: mapas de prueba de pelo (T-050a/b)

Origen: `tools/lib/blender/fur_bake.py` sobre `tento_fur_test.blend` (Tento_body, UV Smart de prueba, 1024 px).
Regenerar directo aqui: `... --python tools/lib/blender/fur_bake.py -- --obj Tento_body --res 1024 --out-dir <dir> --prefix tento --godot-out game/assets/textures/fur_test`

## Contenido de los canales
- `tento_flow.png` RGBA: RG = flujo tangente (0.5 = neutro; decodificar `rg*2-1`), B = apelmazado, A = largo normalizado.
- `tento_density.png` RGB: R = densidad (p99 = 1), G = ID de mechon, B = 0.
- `tento_tip.png` RGB: color de punta (color real, sRGB).

## Reglas de importacion (no hay `.import` escrito a mano)
El `.import` necesita `uid` y el hash de `dest_files`/`path`, que solo genera el editor. No se inventan. Al importar, en el dock Import:

| Fichero | Compress > Mode | sRGB (hdr_as_srgb no; en 4.x: Compress/Normal Map=Disabled, y el sRGB lo decide el uso) | fix_alpha_border | premult_alpha | Mipmaps |
|---|---|---|---|---|---|
| flow | Lossless (`compress/mode=0`) | NO: lineal (`source_color` ausente en el sampler) | false | false | Generate = on |
| density | Lossless (`compress/mode=0`) | NO: lineal | false | false | on |
| tip | Lossless (`compress/mode=0`) | SI: sRGB (`source_color` en el sampler) | por defecto | false | on |

Notas: en Godot 4 el espacio lineal/sRGB lo fija el uniform del shader, no el `.import`: `uniform sampler2D tex_flow : hint_default_white, filter_linear_mipmap, repeat_disable;` (sin `source_color`) frente a `tex_tip : source_color`. Otros params: `compress/normal_map=0` (Detect/Disabled, no Enabled), `process/channel_remap` por defecto. `fix_alpha_border=false` en flow: el canal A es DATO (largo), no transparencia; Godot lo "arreglaria" y manchara el largo. Mismo motivo para `premult_alpha=false`.
Ojo: mipmaps de flow promedian vectores (RG ~0.5 neutro se atenua); leer flow con `textureLod(...,0.0)` o un LOD bajo si se ve plano de lejos.

## Convencion de V frente a Godot (comprobar el signo)
- Bake: fila 0 de la imagen = v = 1 (como el editor UV de Blender: `py = (1-v)*res`). Columna crece con +U.
- Flujo guardado: R = componente a lo largo de +U (tangente), G = componente a lo largo de +V (bitangente en espacio de UV de Blender), ambos sobre la superficie, tangente-espacio.
- El importador glTF de Godot voltea V al leer (v_godot = 1 - v_blender), asi que en Godot `UV.y = 0` es la fila 0 de la imagen. Resultado: la textura (fila 0 arriba) se muestrea igual que en Blender sin tocar nada, pero la direccion +V de Blender es "hacia arriba de la imagen" = -UV.y en Godot.
- `BINORMAL` de Godot sale de `cross(NORMAL, TANGENT) * sign` con la tangente del glTF (+U) y, por el volteo, apunta a +UV.y de Godot = hacia ABAJO de la imagen, es decir -V de Blender.
- Consecuencia: para pasar el flujo bake a espacio de vista/mundo en el shader, `dir = TANGENT * f.x - BINORMAL * f.y` (signo menos en G). Si el pelo cae contra el pelaje al reves, el signo de G esta mal: prueba `+ BINORMAL * f.y`. Verificacion rapida: mirar el cuerpo con el flujo pintado como color (R=f.x, G=f.y) y confrontar con la lamina `tento_sheet.png` (si G sube hacia el hombro en Blender, tiene que subir igual en Godot).
- Este signo NO esta verificado en el editor; lo comprueba Ximena al conectar.
