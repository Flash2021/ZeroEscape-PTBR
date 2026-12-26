import sys,glob,struct,os
sys.path.insert(0,'ferramentas');import fonte,numpy as np
from PIL import Image
novas={os.path.basename(p)[:5] for p in glob.glob('saida/fontes/*')}
L=[]
for f in sorted(glob.glob('extraido/ze1/*.sir1')):
    i=os.path.basename(f)[:5]
    if not(4400<int(i)<4600 or 40600<int(i)<40680): continue
    b=open(f,'rb').read()
    try: h,G=fonte.abre(b); assert 10<len(G)<20000 and 5<h<100
    except Exception: continue
    al=[x for x in G if x[0]>255]
    print(i,'NOVA' if i in novas else '','h',h,'n',len(G),'altos',len(al),[hex(x[0]) for x in al[:4]],'...',hex(al[-1][0]) if al else '','a xy',[(x[1],x[2],x[3].shape) for x in G if x[0]==97],'84a1',[(x[1],x[2],x[3].shape) for x in G if x[0]==0x84a1])
    if i in novas:
        H,N=fonte.abre(open(glob.glob(f'saida/fontes/{i}_*')[0],'rb').read())
        for GG in (G,N):
            im=Image.new('L',(1500,60));x=0
            for g in GG:
                if g[0]>255 and x<1450: im.paste(Image.fromarray(np.ascontiguousarray(g[3])),(x,0));x+=g[3].shape[1]+4
            L.append(im)
o=Image.new('L',(1500,60*len(L)));[o.paste(m,(0,60*k)) for k,m in enumerate(L)];o.save(sys.argv[1])
