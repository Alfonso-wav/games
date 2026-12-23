#!/bin/bash
# quick clay preview of v3 body: VOX=0.008 body -> front/side/q34
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; D=/c/Users/usuario/games/art/source/3d/characters/_scripts
VOX=${VOX:-0.008} "$B" -b --python $D/tento_v3_A10_01_body.py 2>&1 | grep -E "faces|Error|Trace|line [0-9]|Exception"
"$B" -b $D/../tento_v3_concept_v3.blend --python $D/tento_v3_A10_prev.py -- /c/Users/usuario/games/art/source/3d/_previews/tento_v3_$1 2>&1 | grep -E "Error|Trace|line [0-9]"
