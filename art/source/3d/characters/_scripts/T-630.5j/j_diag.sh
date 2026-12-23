#!/bin/bash
B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd "./art/source/3d/characters/_scripts/T-630.5j"
O=C:/Users/usuario/humano_lab/t5j/diag; mkdir -p $O
for V in base noshadow flatlit noskinshadow; do
  J_VAR=$V E2_HOOK=./art/source/3d/characters/_scripts/T-630.5j/j_hook.py E2_KMUL=0.5 "$B" -b --python e_render.py -- ./art/source/3d/characters/tiny_human_v3d_head2.blend $O/$V REST rprof,r34,l34 32 480 > $O/$V.log 2>&1
done
echo DONE > $O/done
