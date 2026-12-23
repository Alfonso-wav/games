#!/bin/bash
# quick clay preview of v3.1 body (VOX=0.008) -> front/side/q34
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; D=/c/Users/usuario/games/art/source/3d/characters/_scripts
VOX=${VOX:-0.008} "$B" -b --python $D/tento_v31_B1_01_body.py 2>&1 | grep -E "faces|Error|Trace|line [0-9]|Exception"
"$B" -b $D/../tento_v3_concept_v31b.blend --python $D/tento_v31_B1_prev.py -- /c/Users/usuario/games/art/source/3d/_previews/tento_v31_$1 2>&1 | grep -E "Error|Trace|line [0-9]"
