#!/bin/bash
cd "./art/source/3d/characters/_scripts/T-630.6b2"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
for v in "$@"; do
  timeout 1200 "$B" -b --python c60_all.py -- $v > C:/tmp/log60_$v.txt 2>&1
done
echo done
