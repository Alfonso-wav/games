#!/bin/bash
# T-630.5j: ensambla head3 = piel nueva (stageS) -> pelo D2 -> ceja izq. Requiere stageS.blend del bake 4096.
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
L=C:/Users/usuario/humano_lab/t5j
D=./art/source/3d/characters/_scripts/T-630.5j
cd "$D"
J_SRC=$L/stageS.blend J_OUT=$L/hair_stage.blend J_LIFTM=2 J_LIFT0=0.32 J_WB=2.5 J_WL0=0.5 J_WR=4 "$B" -b --python j_hair.py > $L/as_hair.log 2>&1
J_SRC=$L/hair_stage.blend J_OUT=./art/source/3d/characters/tiny_human_v3d_head3.blend "$B" -b --python j_brow.py > $L/as_brow.log 2>&1
E2_KMUL=0.5 "$B" -b --python e_render.py -- ./art/source/3d/characters/tiny_human_v3d_head3.blend $L/diag/h3 REST front,l34,r34,lprof,rprof,lclose 64 800 > $L/as_render.log 2>&1
echo FIN
