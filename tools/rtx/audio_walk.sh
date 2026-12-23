#!/bin/bash
# Pista de sonido del paseo con el motor NORMAL: ejecuta el house_walk.tscn real (misma mezcla, mismos cues)
# en modo pelicula a 30 fps y extrae el WAV. Uso: audio_walk.sh <from_s> <to_s> <salida.wav>
# Requiere rtx_lab/walk_ref (lo crea sync_walk.py) importado una vez: Godot --headless --path walk_ref --import
set -e
from=$1; to=$2; wav=$3
GE="/c/Users/usuario/AppData/Local/Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/Godot_v4.8-stable_win64.exe"
FF=ffmpeg
frames=$(python -c "print(round(($to-$from)*30))")
tmp=C:/Users/usuario/rtx_lab/out/aud_$$.avi
cd /c/Users/usuario/rtx_lab/walk_ref
"$GE" --path . --resolution 320x180 --write-movie $tmp --fixed-fps 30 --quit-after $frames res://scenes/cinematics/house_walk.tscn -- --from=$from --once --shells=1 > /c/Users/usuario/rtx_lab/audio_walk.log 2>&1
$FF -v error -y -i $tmp -vn -ar 48000 -ac 2 -c:a pcm_s16le "$wav"
rm -f $tmp
grep -E "ERROR|SCRIPT" /c/Users/usuario/rtx_lab/audio_walk.log | grep -vE "leaked|Unreferenced|Pages in use|still in use at exit" || true
echo "AUDIO_OK $wav frames=$frames"
