#!/bin/bash
# prueba de pelo: k_hair1.sh <tag> [vars de entorno K_*]  -> hair_<tag>.blend + medida + render 480
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
L=C:/Users/usuario/humano_lab/t5j2; mkdir -p $L
D=./art/source/3d/characters/_scripts/T-630.5j2
cd "$D"; T=$1
J_SRC=${K_SRC:-C:/Users/usuario/humano_lab/t5j/stageS.blend} J_OUT=$L/hair_$T.blend "$B" -b --python k_hair.py > $L/hair_$T.log 2>&1
J_SRC=$L/hair_$T.blend J_OUT=$L/brow_$T.blend "$B" -b --python j_brow.py > $L/brow_$T.log 2>&1
"$B" -b --python k_measure.py -- $L/brow_$T.blend 2>&1 | grep "\[M\]"
grep "TRIS\|tarjetas" $L/hair_$T.log
E2_KMUL=0.5 "$B" -b --python e_render.py -- $L/brow_$T.blend $L/r_$T REST ${K_VIEWS:-front,l34,r34,lprof,rprof,nape} ${K_SAMP:-24} ${K_RES:-480} > $L/render_$T.log 2>&1
echo FIN $T
