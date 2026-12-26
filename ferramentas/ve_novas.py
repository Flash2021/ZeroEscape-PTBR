import sys,glob
from PIL import Image,ImageDraw
w=int(sys.argv[2]);c=int(sys.argv[3]);o=None;x=y=lh=0;P=[]
for i in sys.argv[4:]:
    m=Image.open(glob.glob(f'saida/imagens/{int(i):05d}_*')[0]).convert('RGBA');f=Image.new('RGBA',m.size,(70,90,70,255));f.alpha_composite(m);m=f.convert('RGB');m=m.resize((w,m.height*w//m.width),1)
    if x+w>c*(w+4): x=0;y+=lh+4;lh=0
    P.append((m,x,y));x+=w+4;lh=max(lh,m.height)
o=Image.new('RGB',(c*(w+4),y+lh));[o.paste(m,(x,y)) for m,x,y in P];o.save(sys.argv[1]);print(o.size)
