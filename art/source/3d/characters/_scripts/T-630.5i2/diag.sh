B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"; L=C:/Users/usuario/humano_lab/t5i2; BL=./art/source/3d/characters/tiny_human_v3d_clothes3.blend; cd "$(dirname "$0")"
KMUL=0.5 "$B" -b --python i2_render.py -- $BL $L/d0 relaxed_pose_outfit kneeL,sleeveL,side 48 "" std > $L/d0.log 2>&1
KMUL=0.5 "$B" -b --python i2_render.py -- $BL $L/d1 relaxed_pose_outfit kneeL,sleeveL 48 "" nonormal > $L/d1.log 2>&1
KMUL=0.5 "$B" -b --python i2_render.py -- $BL $L/d2 relaxed_pose_outfit kneeL 48 "" rake > $L/d2.log 2>&1
echo done > $L/d.done
