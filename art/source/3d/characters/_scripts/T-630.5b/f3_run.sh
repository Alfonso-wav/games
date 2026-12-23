#!/bin/bash
D=/c/Users/usuario/games/art/source/3d/characters/_scripts/T-630.5b; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; T=C:/Users/usuario/humano_lab/t5b; L=/c/Users/usuario/humano_lab/t5b; V=./art/source/3d/characters/tiny_human_v3c.blend
rm -f $L/run6_done.txt
"$B" -b --python $D/f2_check_glb.py > $L/log_g.txt 2>&1
"$B" -b --python $D/b2_head_render.py -- $V $T/fH REST front,l34,r34,lprof,rprof,nape 96 900 outfit_,equip_ > $L/log_fh.txt 2>&1
"$B" -b --python $D/d2_render.py -- $V $T/fB relaxed_pose_outfit front,side,back,front3,hem,jF,jS,btn 64 > $L/log_fb.txt 2>&1
echo done > $L/run6_done.txt
