from PIL import Image, ImageDraw
R="C:/Users/usuario/humano_lab/"; OUT="./art/source/3d/_previews/T-630/tiny_human_v3d_head_sheet.png"
rows=[([("t5e/fin/front","v3d frente"),("t5e/fin/l34","v3d 3/4 izq."),("t5e/fin/r34","v3d 3/4 der."),("t5e/fin/lprof","v3d perfil izq.")],480),
 ([("t5b/fH/front","v3c frente"),("t5b/fH/l34","v3c 3/4 izq."),("t5b/fH/r34","v3c 3/4 der."),("t5b/fH/lprof","v3c perfil izq.")],480),
 ([("t5e/fin/nape","v3d nuca"),("t5e/fin/rprof","v3d perfil der."),("t5e/fin/lclose","v3d primer plano izq."),("t5b/fH/nape","v3c nuca"),("t5b/fH/rprof","v3c perfil der.")],420)]
ims=[]
for r,h in rows:
    row=[]
    for n,l in r:
        im=Image.open(R+n+".png").convert("RGB"); s=h/im.height; im=im.resize((int(im.width*s),h),Image.LANCZOS)
        ImageDraw.Draw(im).text((8,6),l,fill=(255,255,255)); row.append(im)
    ims.append(row)
W=max(sum(i.width for i in r) for r in ims); H=sum(r[0].height for r in ims)
S=Image.new("RGB",(W,H),(14,18,28)); y=0
for r in ims:
    x=0
    for i in r: S.paste(i,(x,y)); x+=i.width
    y+=r[0].height
S.save(OUT); print(S.size)
