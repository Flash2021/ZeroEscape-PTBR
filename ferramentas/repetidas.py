"""Procura imagens iguais (ou quase) às originais já traduzidas que ficaram sem tradução. Saída: saida/pente/repetidas.txt e folha.png"""
import sys,io,os,warnings,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw
warnings.filterwarnings('ignore');sys.path.insert(0,'ferramentas')
O='C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/ze1_data.bin'
def f(js):
    from ze_bin import Pacote
    pk=Pacote(O);r=[]
    for i in js:
        try: im=Image.open(io.BytesIO(pk.le(pk.ent[i]))).convert('RGBA')
        except Exception: continue
        b=Image.new('RGBA',im.size,(0,0,0,255));b.alpha_composite(im)
        r.append((i,im.size,np.asarray(b.convert('L').resize((64,36),Image.BOX),np.float32),np.asarray(im.getchannel('A').resize((64,36),Image.BOX),np.float32)))
    return r
if __name__=='__main__':
    I=[int(l.split('\t')[0]) for l in open('dados/imgs.tsv')]
    with ProcessPoolExecutor(4) as x: R=[y for z in x.map(f,[I[k::16] for k in range(16)]) for y in z]
    R.sort(key=lambda r:r[0]);F={int(n[:5]) for n in os.listdir('saida/imagens')};print(len(R),len(F))
    M=np.stack([r[2] for r in R]).reshape(len(R),-1);A=np.stack([r[3] for r in R]).reshape(len(R),-1);id_=[r[0] for r in R];V=[]
    for k,r in enumerate(R):
        if r[0] not in F: continue
        d=np.abs(M-M[k]).mean(1)+np.abs(A-A[k]).mean(1)
        s=M[k].std()+A[k].std()
        for j in np.where(d<max(.4,s*.06))[0]:
            if id_[j] not in F and abs(R[j][1][0]/R[j][1][1]-r[1][0]/r[1][1])<.05: V.append((id_[j],r[0],round(float(d[j]),2),R[j][1]))
    B={}
    for v in sorted(V,key=lambda v:v[2]): B.setdefault(v[0],v)
    open('saida/pente/repetidas.txt','w').write('\n'.join(map(str,B.values())));print(len(B));print(list(B.values())[:60])
    from ze_bin import Pacote
    pk=Pacote(O);L=list(B.values())[:80];C=Image.new('RGB',(8*210,((len(L)+7)//8)*130),(60,60,90));d=ImageDraw.Draw(C)
    for n,v in enumerate(L):
        im=Image.open(io.BytesIO(pk.le(pk.ent[v[0]]))).convert('RGBA');im.thumbnail((204,110));C.paste(im,(n%8*210,n//8*130),im);d.text((n%8*210,n//8*130+113),f'{v[0]}~{v[1]} {v[2]}',fill='yellow')
    if L: C.save('saida/pente/folha.png')
