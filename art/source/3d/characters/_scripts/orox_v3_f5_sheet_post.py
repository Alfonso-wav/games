# T-209.4 f5: anota el perfil (plomada + eje a 13.3 deg), analiza el moire (1x vs 4x) y monta la hoja.
import numpy as np, json, math, subprocess, sys
from PIL import Image, ImageDraw
PV="./art/source/3d/_previews/"
im=Image.open(PV+"_f5_side.png").convert("RGB"); d=ImageDraw.Draw(im)
hx,hy=300,540; d.line([(hx,hy+90),(hx,150)],fill=(80,200,80),width=2)           # plomada
a=math.radians(13.3); ln=150; d.line([(hx,hy),(hx-ln*math.sin(a),hy-ln*math.cos(a))],fill=(230,70,70),width=2)  # eje 13.3 (indicativo)
d.text((20,20),"plomada (verde) / eje torso 13.3 deg (rojo, indicativo)",fill=(230,230,230)); im.save(PV+"_f5_side_annot.png")
def lin(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def Lstar(p):
    a=np.asarray(Image.open(p).convert("RGB"),float)/255; Y=lin(a)@np.array([.2126,.7152,.0722])
    return np.where(Y>216/24389,116*np.cbrt(Y)-16,Y*24389/27)
out={}
for dist in("2.4","4.5"):
    A=Lstar(PV+"_f5_moire_%s_1x.png"%dist); B=Lstar(PV+"_f5_moire_%s_4x.png"%dist)
    B=B.reshape(720,4,1280,4).mean(axis=(1,3))
    m=B>3  # solo pixeles con personaje/luz
    # compara en la caja del personaje (columna central)
    ys,xs=np.where(B>6); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    a=A[y0:y1,x0:x1]; b=B[y0:y1,x0:x1]
    diff=a-b
    # energia de alta frecuencia (> 1/4 Nyquist) del residuo 1x-4x vs de la propia imagen
    def hf(x):
        F=np.abs(np.fft.fft2(x-x.mean()))**2; fy=np.fft.fftfreq(x.shape[0])[:,None]; fx=np.fft.fftfreq(x.shape[1])[None,:]
        r=np.hypot(fx,fy); return float(F[(r>.12)&(r<.5)].sum()/F.sum())
    out[dist]={"caja":[int(x0),int(y0),int(x1),int(y1)],"rms_dL_1x_vs_4x":round(float(np.sqrt((diff**2).mean())),3),"p99_abs_dL":round(float(np.percentile(np.abs(diff),99)),2),
      "hf_frac_1x":round(hf(a),4),"hf_frac_4x_a_1x":round(hf(b),4),"hf_frac_residuo":round(hf(diff),4)}
    Image.fromarray(np.clip(a*2.55,0,255).astype('uint8')).save(PV+"_f5_moire_%s_crop.png"%dist)
print(json.dumps(out,indent=1)); json.dump(out,open("./art/source/3d/characters/_scripts/orox_v3_f5_moire_render.json","w"),indent=1)
