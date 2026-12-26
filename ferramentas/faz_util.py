import glob
from PIL import Image,ImageDraw
from ver import abre
def folha(ids,arq,z=1,W=1560):
    x=y=lh=0;pos=[]
    for i in ids:
        m=abre(i);w,h=m.width*z,m.height*z
        if x+w>W: x=0;y+=lh;lh=0
        pos.append((i,m,x,y));x+=w+4;lh=max(lh,h*2+12)
    o=Image.new('RGB',(W,y+lh),(110,60,60));d=ImageDraw.Draw(o)
    for i,m,x,y in pos:
        n=Image.open(glob.glob(f'saida/imagens/{i:05d}_*.png')[0]).convert('RGBA')
        a,b=[q.resize((q.width*z,q.height*z),0) if z>=1 else q.resize((int(q.width*z),int(q.height*z)),1) for q in(m,n)]
        o.paste(a,(int(x),int(y)+11),a);o.paste(b,(int(x),int(y)+11+a.height),b);d.text((x,y),str(i),fill=(255,255,0))
    o.save(arq);print(o.size)
