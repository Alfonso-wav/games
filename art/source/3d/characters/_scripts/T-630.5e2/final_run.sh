#!/bin/bash
# T-630.5e2b: horneado final 4096 + pelo + 7 vistas v3d2 + hoja
B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd "./art/source/3d/characters/_scripts/T-630.5e2"
L=C:/Users/usuario/humano_lab/t5e2; H=C:/Users/usuario/humano_lab; CH=./art/source/3d/characters
rm -f $L/final.done
E2_RES=4096 "$B" -b --python e_skin.py > $L/skin_final.log 2>&1
"$B" -b --python e_hair.py > $L/hair_final.log 2>&1
E2_KMUL=0.5 "$B" -b --python e_render.py -- $CH/tiny_human_v3d_head2.blend $H/t5e2b/v3d2 REST front,l34,r34,lprof,rprof,nape,lclose 64 800 > $L/render_final.log 2>&1
python -I e_sheet.py $H/t5e2b/v3c $H/t5e2b/v3d2 ./art/source/3d/_previews/T-630/tiny_human_v3d_head2_sheet.png > $L/sheet_final.log 2>&1
echo DONE > $L/final.done
