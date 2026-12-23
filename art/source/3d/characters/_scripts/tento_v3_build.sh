#!/bin/bash
# Rebuild Tento v3 concept from scratch (headless Blender 5.3): 01 body -> 02 detail/props -> 03 materials+hair
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
D=/c/Users/usuario/games/art/source/3d/characters/_scripts
for s in 01_body 02_detail 03_mats_hair; do "$B" -b --python $D/tento_v3_A8_$s.py 2>&1 | grep -E "faces|done|hair|fail|Error|Trace"; done
