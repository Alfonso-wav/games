#!/bin/bash
# T-630.5e2b: prueba a 2048 (piel + pelo + 3 vistas). Uso: t3_run.sh <ronda>
B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd "./art/source/3d/characters/_scripts/T-630.5e2"
L=C:/Users/usuario/humano_lab/t5e2; R=$1
rm -f $L/t3.done
E2_RES=2048 "$B" -b --python e_skin.py > $L/skin_$R.log 2>&1
E2_TEST=1 "$B" -b --python e_hair.py > $L/hair_$R.log 2>&1
E2_KMUL=0.5 "$B" -b --python e_render.py -- $L/hair_test.blend $L/$R REST lclose,brow,l34,top,r34 64 800 > $L/render_$R.log 2>&1
echo DONE > $L/t3.done
