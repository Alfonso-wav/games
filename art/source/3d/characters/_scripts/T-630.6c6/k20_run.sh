#!/bin/bash
# Construye desde c5 en la carpeta temporal y monta la hoja de control (neutra, POSE).
# k20_run.sh <n> ["vista vista ..."]  ->  temp/b<n>.blend y temp/s<n>.png
T=C:/Users/usuario/AppData/Local/Temp/t6306c6
D=./art/source/3d/characters/_scripts/T-630.6c6
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
V=""
for x in ${2:-ax_r_f ax_r_s ax_r_b ax_l_f ax_l_s ax_l_b cad_r cad_r_b cad_l cad_l_b diag_f diag_b grapas grapas_f mano_l mano_l2 mano_l3 mano_l4}; do V="$V,$x:neutra:POSE"; done
rm -f "$T/b$1.blend"
"$B" -b --python $D/k10_build.py -- $T/c5.blend $T/b$1.blend 2>&1 | grep -E "Error|line [0-9]|^\[[0-9OQ]"
[ -f "$T/b$1.blend" ] && "$B" -b --python $D/j10_sheet.py -- $T/b$1.blend $T/s$1.png 6 340 340 "${V:1}" 2>&1 | grep -E "Traceback|line [0-9]|^\[D\] hoja"
