#!/bin/bash
# uso: run_walk.sh <log> from=S to=S out=ruta/ [warm=N spp=N shells=N fill=E ...]
cd /c/Users/usuario/rtx_lab/bin; log=$1; shift
./godot.windows.editor.x86_64.console.exe --path ../project --resolution 1920x1080 --rendering-driver vulkan --audio-driver Dummy res://walk_pt.tscn -- "$@" > $log 2>&1
grep -E "WALK_PT|ERROR|SCRIPT" $log | tail -20
