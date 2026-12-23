# T-273.1 vistas del gancho. blender -b pawn_hook.blend --python pawn_hook_render.py -- <outdir>
import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]; scn = bpy.context.scene
scn.render.engine = "CYCLES"; scn.cycles.samples = 48; scn.cycles.use_denoising = True; scn.cycles.device = "CPU"
try: scn.view_settings.view_transform = "AgX"
except TypeError: pass
scn.render.resolution_x = scn.render.resolution_y = 640
w = bpy.data.worlds.new("w"); w.use_nodes = True; scn.world = w
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (.012, .012, .014, 1)
def area(loc, tgt, e, col, size):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.color = col; l.size = size
    o = bpy.data.objects.new("l", l); scn.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def shot(name, loc, tgt, lens=60):
    for o in [o for o in scn.objects if o.type in ("LIGHT", "CAMERA")]: bpy.data.objects.remove(o)
    t = Vector(tgt); loc = Vector(loc); d = (loc - t).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    area(t + d * .5 + side * .35 + Vector((0, 0, .3)), t, 30, (.92, .95, 1), .3)
    area(t + d * .4 - side * .4 + Vector((0, 0, .1)), t, 18, (.45, .72, 1), .3)
    cd = bpy.data.cameras.new("c"); cd.lens = lens; cd.clip_start = .001
    co = bpy.data.objects.new("c", cd); scn.collection.objects.link(co); co.location = loc
    co.rotation_euler = (t - loc).to_track_quat("-Z", "Y").to_euler(); scn.camera = co
    scn.render.filepath = f"{out}/pawn_hook_{name}.png"; bpy.ops.render.render(write_still=True)
c = (0, 0, -.14)
shot("front", (0, -.75, -.14), c, 55)
shot("side", (.75, 0, -.14), c, 55)
shot("tres4", (.45, -.5, -.05), (0, 0, -.17), 55)
shot("tapa", (-.2, -.28, -.05), (0, 0, -.24), 60)
