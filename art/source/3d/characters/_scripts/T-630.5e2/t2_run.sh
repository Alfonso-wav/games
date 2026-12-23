#!/bin/bash
B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd "./art/source/3d/characters/_scripts/T-630.5e2"
L=C:/Users/usuario/humano_lab/t5e2
E2_RES=2048 "$B" -b --python e_skin.py > $L/skin_test.log 2>&1
E2_TEST=1 "$B" -b --python e_hair.py > $L/hair_test.log 2>&1
E2_KMUL=0.5 "$B" -b --python e_render.py -- $L/hair_test.blend $L/r2 REST lclose,brow,l34 64 800 > $L/r2.log 2>&1
echo DONE > $L/t2.done
