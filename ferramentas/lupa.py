"""lupa.py saida.png zoom largura_max ids... : imagens inteiras ampliadas, sem suavizar"""
import sys
sys.path.insert(0,'ferramentas');from ver import abre
from PIL import Image,ImageDraw
z=int(sys.argv[2]);W=int(sys.argv[3]);P=[(i,abre(int(i))) for i in sys.argv[4:]]
x=y=lh=0;pos=[]
for i,m in P:
    w,h=m.width*z,m.height*z
    if x+w>W and x: x=0;y+=lh;lh=0
    pos.append((x,y));x+=w+4;lh=max(lh,h+12)
o=Image.new('RGB',(W,y+lh),(110,60,60));d=ImageDraw.Draw(o)
for (i,m),(x,y) in zip(P,pos): m=m.resize((m.width*z,m.height*z),0);o.paste(m,(x,y+11),m);d.text((x,y),f'{i} {m.width//z}x{m.height//z}',fill=(255,255,0))
o.save(sys.argv[1]);print(o.size)
