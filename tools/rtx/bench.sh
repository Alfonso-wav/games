#!/bin/bash
# T-628.2b: mediciones sin vsync (el script lo desactiva). Uso: bench.sh  -> imprime lineas LAB_STATS
BIN=/c/Users/usuario/rtx_lab/bin; cd $BIN
run() { tag=$1; shift
  "$BIN/godot.windows.editor.x86_64.console.exe" --path ../project --resolution 1920x1080 --rendering-driver vulkan res://lab_tento.tscn -- mode=bench tag=$tag light=v1 cam=wide warm=90 frames=150 "$@" 2>&1 | grep -E "LAB_STATS|ERROR|SCRIPT"; }
run raster_sala pt=0 tento=0
run raster_tento16 pt=0 shells=16
run raster_tento64 pt=0 shells=64
for s in 1 2 4 8; do run pt_sala_spp$s pt=1 spp=$s tento=0; done
for s in 1 2 4 8; do run pt_tento16_spp$s pt=1 spp=$s shells=16; done
run pt_tento32_spp1 pt=1 spp=1 shells=32
run pt_tento64_spp1 pt=1 spp=1 shells=64
run pt_tento16_spp1_sinDN pt=1 spp=1 dn=0 shells=16
run pt_tento16_spp4_sinDN pt=1 spp=4 dn=0 shells=16
run pt_tento16_spp1_b1 pt=1 spp=1 bounces=1 shells=16
