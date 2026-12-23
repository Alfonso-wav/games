#!/bin/bash
# variantes de geometria de pelo sobre head2 (sin atlas): j_hv.sh <nombre> [env...]
B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd "./art/source/3d/characters/_scripts/T-630.5j"
N=$1; shift
env J_OUT=C:/Users/usuario/humano_lab/t5j/hv_$N.blend "$@" "$B" -b --python j_hair.py > C:/Users/usuario/humano_lab/t5j/hv_$N.log 2>&1
grep "\[H\]" C:/Users/usuario/humano_lab/t5j/hv_$N.log
O=C:/Users/usuario/humano_lab/t5j/diag
E2_KMUL=0.5 "$B" -b --python e_render.py -- C:/Users/usuario/humano_lab/t5j/hv_$N.blend $O/hv_$N REST rprof,l34,r34 32 480 > $O/hv_$N.log 2>&1
ls $O/hv_$N
