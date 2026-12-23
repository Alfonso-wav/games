#!/bin/bash
# Rebuild Tento v3 concept v3 (A8e, A8i): 01 body -> 02 sculpt+props -> 03 mats+hair  (VOX=0.008 for quick previews)
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
D=/c/Users/usuario/games/art/source/3d/characters/_scripts
for s in 01_body 02_detail 03_mats_hair; do "$B" -b --python $D/tento_v31_B1_$s.py 2>&1 | grep -E "faces|done|hair|fail|Error|Trace|line [0-9]|Exception|^M "; done
