#!/bin/bash
# T-630.5j2 final: bake 4096 de head4 -> pelo -> ceja -> head4.blend -> medidas -> hoja (head3 arriba, head4 abajo)
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
L=C:/Users/usuario/humano_lab/t5j2; CH=./art/source/3d/characters
D=$CH/_scripts/T-630.5j2; cd "$D"
V=nape,l34,r34,lclose,lprof,rprof
E2_RES=4096 K_CORDH=0.35 K_CORD="#86604F" K_CORDMIX=1.0 K_VALLEY="#BCA698" "$B" -b --python k_skin.py > $L/skin_final.log 2>&1; echo SKIN $(grep -c "OK" $L/skin_final.log)
J_SRC=$L/stageS.blend J_OUT=$L/hair_final.blend "$B" -b --python k_hair.py > $L/hair_final.log 2>&1
J_SRC=$L/hair_final.blend J_OUT=$CH/tiny_human_v3d_head4.blend "$B" -b --python j_brow.py > $L/brow_final.log 2>&1
grep "TRIS" $L/hair_final.log
"$B" -b --python k_measure.py -- $CH/tiny_human_v3d_head4.blend 2>&1 | grep "\[M\]"
E2_KMUL=0.5 "$B" -b --python e_render.py -- $CH/tiny_human_v3d_head4.blend $L/f_h4 REST $V 64 800 > $L/render_f4.log 2>&1
E2_KMUL=0.5 "$B" -b --python e_render.py -- $CH/tiny_human_v3d_head3.blend $L/f_h3 REST $V 64 800 > $L/render_f3.log 2>&1
python -I k_sheet.py ./art/source/3d/_previews/T-630/tiny_human_v3d_head4_sheet.png $V head3=$L/f_h3 head4=$L/f_h4
echo FIN_FINAL
