"""letras da fonte dos botoes, recortadas das artes em ingles (estado branco)"""
import sys
sys.path.insert(0,'ferramentas');from ver import abre
import numpy as np
from scipy import ndimage as nd
from PIL import Image
def preench(i):
    """alfa do preenchimento branco"""
    a=np.asarray(abre(i)).astype(float);m=a[...,:3].min(2)*(a[...,3]/255)
    lab,n=nd.label(m>235);ok=np.zeros(m.shape,bool)
    for k,s in enumerate(nd.find_objects(lab),1):
        c=lab[s]==k
        if c.sum()<8: continue
        # so vale se o contorno em volta for escuro (letra), nao o friso claro da placa
        D=nd.binary_dilation(np.pad(c,4),iterations=3)&~nd.binary_dilation(np.pad(c,4),iterations=2)
        y0=s[0].start-4;x0=s[1].start-4;ys,xs=np.where(D);ys+=y0;xs+=x0;g=(ys>=0)&(ys<m.shape[0])&(xs>=0)&(xs<m.shape[1])
        if np.median(m[ys[g],xs[g]])<75: ok|=lab==k
    p=nd.binary_dilation(ok,iterations=1,structure=np.ones((3,3)));f=np.clip((m-35)/215,0,1)*p
    return f
def comps(f):
    lab,n=nd.label(f>.45,structure=np.ones((3,3)));L=[]
    for k,s in enumerate(nd.find_objects(lab),1):
        if (lab[s]==k).sum()>5: L.append((s[1].start,s[1].stop,s[0].start,s[0].stop,k))
    return lab,sorted(L)
if __name__=='__main__':
    W=[]
    for i in map(int,sys.argv[1:]):
        f=preench(i);lab,L=comps(f);print(i,f.shape,[(l[:4]) for l in L]);W.append(f)
    w=max(f.shape[1] for f in W);o=np.zeros((sum(f.shape[0] for f in W),w));y=0
    for f in W: o[y:y+f.shape[0],:f.shape[1]]=f;y+=f.shape[0]
    im=Image.fromarray((o*255).astype('uint8'));im.resize((w*2,im.height*2),0).save('saida/folhas/let.png')
