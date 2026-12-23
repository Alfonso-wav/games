BL="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
HB=./art/source/3d/characters/tiny_human_v3d_head.blend
SC=./art/source/3d/characters/_scripts/T-630.5e2
for v in base sss0 sssfix prem; do
  E2_HOOK=$SC/m1_hook.py E2_VAR=$v "$BL" -b --python $SC/e_render.py -- $HB C:/Users/usuario/humano_lab/t5e2/m1_$v REST lclose 48 600 "outfit_,equip_,hair_strands,beard_strands,brow_strands" 2>&1 | grep -E "^\[M\]|Error|render"
done
E2_KMUL=0.5 E2_HOOK=$SC/m1_hook.py E2_VAR=base "$BL" -b --python $SC/e_render.py -- $HB C:/Users/usuario/humano_lab/t5e2/m1_half REST lclose 48 600 "outfit_,equip_,hair_strands,beard_strands,brow_strands" 2>&1 | grep -E "Error|render"
echo DONE
