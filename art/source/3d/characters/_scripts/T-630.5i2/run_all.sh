B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"; L=C:/Users/usuario/humano_lab/t5i2; export KMUL=0.5
"$B" -b --python old_repoint.py > $L/old_repoint.log 2>&1
"$B" -b --python i2_render.py -- ./art/source/3d/characters/tiny_human_v3d_clothes3.blend $L/new relaxed_pose_outfit front,front3,side,sleeveL,kneeL,legs,elbowL,kneeB 64 > $L/rn.log 2>&1
"$B" -b --python i2_render.py -- $L/old/old2.blend $L/oldr relaxed_pose_outfit front,front3,side,sleeveL,kneeL,legs 64 > $L/ro.log 2>&1
"$B" -b --python i2_render.py -- ./art/source/3d/characters/tiny_human_v3d_clothes3.blend $L/newrake relaxed_pose_outfit kneeL,thigh 48 "" rake > $L/rr.log 2>&1
echo done > $L/run_all.done
