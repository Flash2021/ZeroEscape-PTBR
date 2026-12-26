"""ver.py <saida.png> <largura> <colunas> i i i a-b ..."""
import sys,io
sys.path.insert(0,'ferramentas');from ze_bin import Pacote
from PIL import Image,ImageDraw
pk=Pacote('C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/ze1_data.bin')
T={int(l.split('\t')[0]):l.split('\t')[1:4] for l in open('dados/imgs.tsv')}
def abre(i): return Image.open(io.BytesIO(pk.le(pk.ent[i]))).convert('RGBA')
if __name__=='__main__':
    L=[];g=int(sys.argv[2]);c=int(sys.argv[3])
    for a in sys.argv[4:]:
        if '-' in a: x,y=map(int,a.split('-'));L+=[i for i in range(x,y+1) if i in T and int(T[i][1])>=300 and int(T[i][2])>=200]
        else: L.append(int(a))
    P=[];
    for i in L:
        im=abre(i);z=g/im.width;im=im.resize((g,max(1,int(im.height*z))));f=Image.new('RGBA',im.size,(70,90,70,255));f.alpha_composite(im);P.append((i,f))
    h=max(p.height for _,p in P)+12 if len(P)<2 else sorted(p.height for _,p in P)[len(P)*9//10]+12
    o=Image.new('RGB',(c*(g+4),h*-(-len(P)//c)));d=ImageDraw.Draw(o)
    for k,(i,f) in enumerate(P): x,y=k%c*(g+4),k//c*h;o.paste(f.convert('RGB').crop((0,0,g,h-12)),(x,y+12));d.text((x,y),f'{i} {"x".join(T[i][1:])}',fill=(255,255,0))
    o.save(sys.argv[1]);print(len(L),o.size)
