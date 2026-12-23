import bpy, sys, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
EXT = r'.\game\assets\models\buildings\house_exterior.glb'
INT = r'.\game\assets\models\rooms\house_interior.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(path, open_leaf=False):
    before=set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=path)
    obs=[bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    bpy.context.view_layer.update()
    door=[o for o in obs if o.name.startswith('Door_Main')]
    verts=[];polys=[];own=[]
    for ob in obs:
        if ob.type!='MESH': continue
        nm=ob.name
        if any(t in nm for t in ('_high','_lod1','_lod2')) or ob.hide_get() or ob.hide_viewport: continue
        me=ob.data; M=ob.matrix_world.copy()
        if open_leaf and ob.parent and ob.parent.name.startswith('Door_Main'):
            hp=ob.parent.matrix_world.translation
            R=Matrix.Translation(hp)@Matrix.Rotation(math.radians(95),4,'Z')@Matrix.Translation(-hp)
            M=R@M
        b=len(verts)
        verts+=[M@v.co for v in me.vertices]
        for p in me.polygons:
            polys.append([b+i for i in p.vertices]); own.append(nm)
    return verts,polys,own,obs
def tree(v,p): return BVHTree.FromPolygons(v,p)
OPEN = 'open' in sys.argv
vE,pE,oE,obsE=load(EXT,OPEN); vI,pI,oI,obsI=load(INT)
print('empties ext:',[(o.name,tuple(round(c,3) for c in o.matrix_world.translation)) for o in obsE if o.type=='EMPTY'])
bE=tree(vE,pE); bI=tree(vI,pI)
# todo junto
vA=vE+vI; pA=pE+[[i+len(vE) for i in p] for p in pI]; oA=oE+oI
bA=tree(vA,pA)
def box_hit(cx,cy,zb,sx=1.0,sy=1.0,sz=1.76):
    x0,x1,y0,y1,z0,z1=cx-sx/2,cx+sx/2,cy-sy/2,cy+sy/2,zb,zb+sz
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    bb=BVHTree.FromPolygons([Vector(a) for a in v],[list(a) for a in f])
    ov=bA.overlap(bb)
    return sorted({oA[a] for a,b in ov})
def floor_z(x,y,zfrom):
    h=bA.ray_cast(Vector((x,y,zfrom)),Vector((0,0,-1)),6)
    return None if h[0] is None else h[0].z
def lerp_path(pts,step=.05):
    out=[]
    for a,b in zip(pts[:-1],pts[1:]):
        L=math.dist(a[:2],b[:2]); n=max(1,int(L/step))
        for i in range(n): out.append((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,a[2],b[2]))
    out.append((pts[-1][0],pts[-1][1],pts[-1][2],pts[-1][2])); return out
def run(tag,pts,zfloor_hint):
    bad={};prevz=None;maxstep=0;worst=None
    for (x,y,za,zb) in lerp_path(pts):
        zf=floor_z(x,y,zfloor_hint+.9)
        if zf is None: bad['nofloor']=bad.get('nofloor',0)+1; continue
        if prevz is not None:
            st=abs(zf-prevz)
            if st>maxstep: maxstep=st; worst=(round(x,2),round(y,2),round(prevz,3),round(zf,3))
        prevz=zf
        zm=zf
        for ix in (-.5,-.25,0,.25,.5):
            for iy in (-.5,-.25,0,.25,.5):
                z2=floor_z(x+ix,y+iy,zf+.9)
                if z2 is not None and z2<zf+.4: zm=max(zm,z2)
        hit=box_hit(x,y,zm+.02)
        for n in hit: bad.setdefault(n,[]).append((round(x,2),round(y,2)))
    print('PATH',tag,'maxstep %.3f at %s'%(maxstep,worst))
    for k,v in bad.items():
        print('   COLL',k,len(v) if isinstance(v,list) else v, v[:2] if isinstance(v,list) else '')
llegada=[(-1.2,-20.0,0),(-1.2,-7.0,0)]
run('llegada',llegada,0)
run('espera-recibidor',[(-1.2,-7.0,0),(-1.2,-5.25,.6),(-1.2,-3.4,.6)],.6)
A=[(-1.2,-3.4),(-1.0,-1.7),(-1.0,0.6),(-1.1,1.9),(-1.9,2.5),(-2.6,2.2),(-2.6,1.6)]
run('A',[(x,y,.6) for x,y in A],.6)
B=[(-2.6,1.6),(-2.6,0.9),(-1.9,0.35),(-1.0,0.3),(-1.0,-1.2),(0.2,-1.9),(2.4,-2.3),(3.8,-2.9),(3.8,-4.5)]
run('B',[(x,y,.6) for x,y in B],.6)
C=[(0.8,2.1),(0.8,1.2),(0.3,1.06),(-0.5,1.06),(-1.4,1.15)]
run('C',[(x,y,3.9) for x,y in C],3.9)
# cancela: rayos horizontales en x a y=-10.5
for z in (.3,.6,1.0,1.4,1.8):
    hs=[]
    for x0,d in ((-1.2,-1),(-1.2,1)):
        h=bE.ray_cast(Vector((x0,-10.5,z)),Vector((d,0,0)),10)
        hs.append(None if h[0] is None else round(h[0].x,3))
    print('CANCELA z',z,'izq',hs[0],'der',hs[1],'ancho', None if None in hs else round(hs[1]-hs[0],3))
# puerta: ancho libre con hoja abierta en y=-4.25 y y=-4.0 z 1.0 / 2.0
for y in (-4.28,-4.2,-4.15,-4.1):
    for z in (1.0,2.0,2.6):
        hs=[]
        for d in (-1,1):
            h=bA.ray_cast(Vector((-1.2,y,z)),Vector((d,0,0)),3)
            hs.append(None if h[0] is None else (round(h[0].x,3),oA[h[2]]))
        print('PUERTA y',y,'z',z,hs)
# coplanares
ov=bE.overlap(bI); cnt=0; ex=[]
def nrm(v,p):
    a,b,c=[v[i] for i in p[:3]]; return (b-a).cross(c-a).normalized()
tE=[p for p in pE]; 
trisE=[]; 
# polys son n-gons: usar bvh de triangulos del tree: indices de poligono de FromPolygons
for a,b in ov:
    pa,pb=pE[a],pI[b]
    na=nrm(vE,pa); nb=nrm(vI,pb)
    if abs(na.dot(nb))>.999:
        d=abs((vE[pa[0]]-vI[pb[0]]).dot(nb))
        if d<.002:
            cnt+=1
            if len(ex)<40: ex.append((oE[a],oI[b],tuple(round(c,3) for c in vE[pa[0]]),round(d,4)))
print('COPLANAR pairs',cnt); [print('CP',e) for e in ex]

print('PROFILE x=-1.2')
last=None
for i in range(0,80):
    y=-7.5+i*.05
    z=floor_z(-1.2,y,3.0)
    if last is None or abs((z or 0)-(last or 0))>.004: print('  y %.2f z %s'%(y,None if z is None else round(z,3)))
    last=z
print('PROFILE hueco torre x=3.8')
last=None
for i in range(0,60):
    y=-5.5+i*.05
    z=floor_z(3.8,y,3.0)
    if last is None or abs((z or 0)-(last or 0))>.004: print('  y %.2f z %s'%(y,None if z is None else round(z,3)))
    last=z
for z in (1.0,1.8,2.4):
    h=[bA.ray_cast(Vector((3.8,-3.0,z)),Vector((0,-1,0)),4)]
    pts=[];p=Vector((3.8,-3.0,z))
    for k in range(8):
        h=bA.ray_cast(p,Vector((0,-1,0)),6)
        if h[0] is None: break
        pts.append((round(h[0].y,3),oA[h[2]])); p=h[0]+Vector((0,-1e-4,0))
    print('RAYTOWER z',z,pts)
