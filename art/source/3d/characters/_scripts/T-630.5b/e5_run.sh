#!/bin/bash
# T-630.5b: repite piel (b8) -> ropa (d6) -> render de cabeza y de ropa desde stageC.
D=/c/Users/usuario/games/art/source/3d/characters/_scripts/T-630.5b; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; T=C:/Users/usuario/humano_lab/t5b; L=/c/Users/usuario/humano_lab/t5b
rm -f $L/run5_done.txt
"$B" -b --python $D/b8_skin.py > $L/log_b8.txt 2>&1
"$B" -b --python $D/d6_clothes.py > $L/log_d6.txt 2>&1
"$B" -b --python $D/b2_head_render.py -- $T/stageC.blend $T/hD REST front,l34,r34,lprof,eye 64 900 outfit_,equip_ > $L/log_r.txt 2>&1
"$B" -b --python $D/d2_render.py -- $T/stageC.blend $T/cD REST jF,jB,jS,btn,hem,front 48 > $L/log_c.txt 2>&1
echo done > $L/run5_done.txt
