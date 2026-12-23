#!/bin/bash
# T-630.5b: regenera cabeza (b6 -> b8) y renderiza la hoja.
D=/c/Users/usuario/games/art/source/3d/characters/_scripts/T-630.5b; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; T=C:/Users/usuario/humano_lab/t5b
rm -f /c/Users/usuario/humano_lab/t5b/head2_done.txt
"$B" -b --python $D/b6_head.py > /c/Users/usuario/humano_lab/t5b/log_b6.txt 2>&1
"$B" -b --python $D/b8_skin.py > /c/Users/usuario/humano_lab/t5b/log_b8.txt 2>&1
"$B" -b --python $D/b2_head_render.py -- $T/stageB.blend $T/hC REST front,l34,r34,lprof,eye 64 900 outfit_,equip_ > /c/Users/usuario/humano_lab/t5b/log_r.txt 2>&1
echo done > /c/Users/usuario/humano_lab/t5b/head2_done.txt
