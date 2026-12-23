#!/bin/bash
# T-628.2b: serie de fotos fijas (cada una es un arranque de Godot). Uso: stills.sh <carpeta_salida>
BIN=/c/Users/usuario/rtx_lab/bin; OUT=$1; mkdir -p "$OUT"
run() { tag=$1; shift
  "$BIN/godot.windows.editor.x86_64.console.exe" --path ../project --resolution 1920x1080 --rendering-driver vulkan res://lab_tento.tscn -- mode=still tag=$tag light=v1 cam=close warm=${WARM:-60} out=$OUT/$tag.png "$@" 2>&1 | grep -E "LAB_STATS|ERROR|SCRIPT"; }
cd $BIN
for n in 8 16 32 64; do run r_fur$n pt=0 fur=1 shells=$n; done
for n in 8 16 32 64; do run p_fur$n pt=1 spp=4 fur=1 shells=$n; done
run r_nofur pt=0 fur=0
run p_nofur pt=1 spp=4 fur=0
