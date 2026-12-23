#!/bin/bash
# uso: run.sh <log> args...
cd /c/Users/usuario/rtx_lab/bin; log=$1; shift
./godot.windows.editor.x86_64.console.exe --path ../project --resolution 1920x1080 --rendering-driver vulkan res://lab_tento.tscn -- "$@" > $log 2>&1
grep -E "LAB_STATS|ERROR|SCRIPT" $log
