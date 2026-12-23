# Tento v3.1c game mesh (T-037.A9 fase 2) - 06 hair: re-create the 3 particle systems (fur, guard, matted) on Tento_game with the transferred vertex groups. blender -b tento_v31_game.blend --python this
import bpy, time
t0 = time.time()
body = bpy.data.objects['Tento_game']
def setp(o, **kw):
    for k, v in kw.items():
        try: setattr(o, k, v)
        except Exception as e: print('set fail', k, e)
def hair(name, count, length, dens_vg, len_vg, child_n, rad, kink, clump, align_y, seed, mat=2):
    bpy.context.view_layer.objects.active = body
    mod = body.modifiers.new(name, 'PARTICLE_SYSTEM'); ps = body.particle_systems[-1]; st = ps.settings
    setp(st, type='HAIR', count=count, use_advanced_hair=True, emit_from='FACE', use_modifier_stack=False)
    setp(st, factor_random=0.0)
    setp(st, hair_length=length)
    setp(st, object_align_factor=(0.0, st.normal_factor*align_y, 0.0))
    print(name, 'hair_length', st.hair_length, 'normal', st.normal_factor)
    setp(st, child_type='INTERPOLATED', child_percent=child_n, rendered_child_count=child_n, child_length=0.85, child_radius=0.012, child_roundness=0.5)
    setp(st, clump_factor=clump, roughness_1=kink, roughness_1_size=1.0, roughness_endpoint=kink*0.5, roughness_end_shape=1.0)
    setp(st, display_step=2, render_step=2, root_radius=1.0, tip_radius=0.25, radius_scale=rad)
    setp(st, use_hair_bspline=True, material=mat)
    ps.vertex_group_density = dens_vg; ps.vertex_group_length = len_vg
    ps.seed = seed
    return ps
ps1 = hair('fur', 150000, 0.0105, 'fur_dens', 'fur_len', 14, 0.00055, 0.0003, 0.15, 0.3, 3)
ps2 = hair('guard', 4500, 0.019, 'guard_dens', 'fur_len', 4, 0.0006, 0.001, 0.1, 0.4, 11)
ps3 = hair('matted', 3200, 0.013, 'matt_dens', 'fur_len', 8, 0.0009, 0.004, 0.85, 0.3, 17, mat=3)
print('hair ok', time.time() - t0)
bpy.ops.wm.save_as_mainfile(filepath='./art/source/3d/characters/tento_v31_game.blend')
