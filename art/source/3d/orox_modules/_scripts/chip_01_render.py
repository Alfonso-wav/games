# T-273.1 vistas del chip. blender -b chip_01.blend --python chip_01_render.py -- <outdir>
# conector: camara en -Y mirando a +Y desde arriba-izq, para ver el conector y no la cara de contacto.
import bpy, sys, math
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]; scn = bpy.context.scene
mm = .001
bpy.data.objects["chip_01_LOD1"].hide_render = True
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
    t = Vector(tgt); loc = Vector(loc)
    d = (loc - t).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < .99 else Vector((1, 0, 0))
    area(t + d * .35 + side * .25 + Vector((0, 0, .25)), t, 14, (.92, .95, 1), .2)   # key lateral
    area(t + d * .3 - side * .3 + Vector((0, 0, .1)), t, 9, (.45, .72, 1), .2)      # rim frio
    cd = bpy.data.cameras.new("c"); cd.lens = lens; cd.clip_start = .001
    co = bpy.data.objects.new("c", cd); scn.collection.objects.link(co); co.location = loc
    co.rotation_euler = (t - loc).to_track_quat("-Z", "Y").to_euler(); scn.camera = co
    scn.render.filepath = f"{out}/chip_01_{name}.png"; bpy.ops.render.render(write_still=True)
c = Vector((0, 7.5 * mm, 0))
shot("top", (0, 7.5 * mm, .30), (0, 7.5 * mm, 0), 70)
shot("side", (.35, 7.5 * mm, 0), (0, 7.5 * mm, 0), 70)
shot("front34", (.16, .12, .22), (0, 7.5 * mm, 0), 60)
# conector: desde -Y, algo arriba y a un lado
shot("conector", (.10, -.20, .09), (0, -3 * mm, 0), 60)
