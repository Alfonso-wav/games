#!/bin/bash
# Une los PNG de una seccion y su WAV en un MP4 (h264 yuv420p, 30 fps, 1920x1080, aac).
# Uso: mux_walk.sh <carpeta_png> <from_s> <to_s> <audio.wav> <salida.mp4>
set -e
dir=$1; from=$2; to=$3; wav=$4; out=$5
f0=$(python -c "print(round($from*30))"); n=$(python -c "print(round(($to-$from)*30))")
ffmpeg -v error -y -framerate 30 -start_number $f0 -i "$dir/%08d.png" -i "$wav" \
  -vf "pad=1920:1080:0:0:black,format=yuv420p" -frames:v $n -r 30 \
  -c:v libx264 -preset slow -crf 14 -c:a aac -b:a 192k -shortest "$out"
ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames,duration -of compact "$out"
