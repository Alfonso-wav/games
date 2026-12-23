#!/bin/bash
# cadena reentrante T-209.4: build -> fold_bake -> T319 -> T334 (L-288)
cd /c/Users/usuario/games/art/source/3d/characters
B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$B" -b --factory-startup --python _scripts/orox_v3_build.py 2>&1 | grep -c "Saved as"
"$B" -b orox_v3.blend --python _scripts/orox_v3_fold_bake.py 2>&1 | grep -c "FOLDBAKE OK"
for t in T319_fix_arm_L T334_fix_waist; do "$B" -b orox_v3.blend --python _scripts/orox_v3_${t}_weights.py -- --save 2>&1 | grep -c SAVED; done
