"""T-209.5c: mide en una captura de juego los ojos emisivos de Orox (pareja, núcleo, halo, anillo).
Uso: python measure_eyes.py <png> [x0 y0 x1 y1]   (recorte de busqueda; por defecto toda la imagen)
Busca los picos de luminancia (L* >= 70) en el recorte y agrupa en 2 manchas (L/R)."""
import sys, numpy as np
from PIL import Image
from collections import deque
im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float64)/255.0
if len(sys.argv) >= 6:
    x0,y0,x1,y1 = map(int, sys.argv[2:6])
else:
    x0,y0,x1,y1 = 0,0,im.shape[1],im.shape[0]
def lin(c): return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def lstar(rgb):
    l=lin(rgb); y=0.2126*l[...,0]+0.7152*l[...,1]+0.0722*l[...,2]
    return np.where(y>216/24389, 116*np.cbrt(y)-16, y*24389/27)
L = lstar(im)
sub = L[y0:y1, x0:x1]
thr = float(sys.argv[6]) if len(sys.argv)>6 else 60.0
mask = sub >= thr
seen = np.zeros_like(mask); blobs=[]
H,W = mask.shape
for yy in range(H):
    for xx in range(W):
        if mask[yy,xx] and not seen[yy,xx]:
            q=deque([(yy,xx)]); seen[yy,xx]=True; pts=[]
            while q:
                a,b=q.popleft(); pts.append((a,b))
                for da,db in((1,0),(-1,0),(0,1),(0,-1)):
                    na,nb=a+da,b+db
                    if 0<=na<H and 0<=nb<W and mask[na,nb] and not seen[na,nb]:
                        seen[na,nb]=True; q.append((na,nb))
            blobs.append(pts)
blobs.sort(key=len, reverse=True)
print("blobs>=%g: %d" % (thr, len(blobs)))
res=[]
for pts in blobs[:4]:
    ys=np.array([p[0] for p in pts]); xs=np.array([p[1] for p in pts])
    w=L[y0:y1,x0:x1][ys,xs]
    cx=(xs*w).sum()/w.sum()+x0; cy=(ys*w).sum()/w.sum()+y0
    res.append((cx,cy,len(pts),w.max()))
    print("blob px=%d centro=(%.1f,%.1f) Lmax=%.1f" % (len(pts),cx,cy,w.max()))
if len(res)>=2:
    a,b=res[0],res[1]
    print("separacion pareja = %.1f px" % np.hypot(a[0]-b[0],a[1]-b[1]))
    # halo: radio donde L* cae a 25 sobre el entorno desde el centro del ojo mas brillante
    for cx,cy,n,lm in res[:2]:
        prof=[]
        for r in range(0,24):
            ring=[]
            for t in np.linspace(0,2*np.pi,48,endpoint=False):
                xx=int(round(cx+r*np.cos(t))); yy=int(round(cy+r*np.sin(t)))
                if 0<=xx<im.shape[1] and 0<=yy<im.shape[0]: ring.append(L[yy,xx])
            prof.append(np.mean(ring))
        print("perfil L* r=0..23:", " ".join("%.0f"%v for v in prof))
        # color del anillo (tono/sat) en el pixel mas azul cercano
        bx0,by0=int(cx)-8,int(cy)-8
        patch=im[by0:by0+17,bx0:bx0+17].reshape(-1,3)
        import colorsys
        best=None
        for p in patch:
            h,s,v=colorsys.rgb_to_hsv(*p)
            if v>0.35 and (best is None or s>best[1]): best=(h*360,s,v)
        print("anillo tono/sat/v mas saturado:", best)
