r"""Acrescenta as letras acentuadas do português às 12 fontes usadas pelo inglês no VLR.
Grave e agudo = o ` do próprio jogo (agudo espelhado); circunflexo = os dois juntos; til = o ~ do jogo em tamanho de acento; cedilha em curva com o traço da letra.
Uso: vlr_acentos.py <pasta de saída>"""
import sys,os,copy,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import vlr_fonte as F
import numpy as np
from PIL import Image,ImageDraw
REG=(1547,1554,1560,1550,1557,1556);NEG=(1552,1559,1544);ITA=(1558,1546,1551)
LETRAS='áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇªº'
def arr(f,c):
    M=dict(f.mapa);g=f.gl[M[ord(c)]-1]
    return g,np.frombuffer(g.pix(),np.uint8).reshape(g.lin,g.passo)[:,:g.larg].astype(np.float32) if g.lin*g.passo else None
def escala(a,w,h):
    """reamostra por área/Lanczos para w x h"""
    return np.clip(np.asarray(Image.fromarray(a).resize((max(1,w),max(1,h)),Image.BOX if w<a.shape[1]/2 else Image.LANCZOS)),0,255)
def inclina(a,k):
    """itálico: desloca cada linha k px por linha para a direita (de baixo para cima)"""
    h,w=a.shape;e=int(np.ceil(k*(h-1)));o=np.zeros((h,w+e+1),np.float32)
    for y in range(h):
        d=k*(h-1-y);i=int(d);r=d-i;o[y,i:i+w]+=a[y]*(1-r);o[y,i+1:i+1+w]+=a[y]*r
    return corta(o)
def corta(a,l=12):
    ys=np.flatnonzero(a.max(1)>l);xs=np.flatnonzero(a.max(0)>l);return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def engrossa(a,k):
    """alarga o traço na horizontal em k px"""
    h,w=a.shape;S=8;b=np.asarray(Image.fromarray(a).resize((w*S,h),Image.BILINEAR));n=int(round(k*S));o=np.zeros((h,w*S+n),np.float32)
    for i in range(n+1):o[:,i:i+w*S]=np.maximum(o[:,i:i+w*S],b)
    W=int(np.ceil(o.shape[1]/S));p=np.zeros((h,W*S),np.float32);p[:,:o.shape[1]]=o;return p.reshape(h,W,S).mean(2)
def cedilha(px,t,k=0):
    """curva desenhada em 16x e reduzida; t = grossura do traço; devolve desenho cuja 1a linha encosta na base da letra"""
    S=16;e=px/26;W=int(9*e*S)+S;H=int(7*e*S)+S;im=Image.new('L',(W,H));d=ImageDraw.Draw(im);cx=4.2*e*S
    P=[(0.3,0),(0,1.4),(1.0,1.55),(1.75,2.2),(1.9,3.2),(1.35,4.1),(0.2,4.55),(-1.1,4.5),(-2.1,4.15)]
    def curva(P):
        o=[]
        for i in range(len(P)-1):
            p0=P[max(0,i-1)];p1=P[i];p2=P[i+1];p3=P[min(len(P)-1,i+2)]
            for s in range(12):
                u=s/12;o.append(tuple(.5*((2*p1[j])+(-p0[j]+p2[j])*u+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*u*u+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*u**3) for j in(0,1)))
        return o+[P[-1]]
    r=t*S/2
    for i,(x,y) in enumerate(curva(P)):
        X=cx+x*e*S+(-k*y*e*S);Y=y*e*S;q=r*(1 if y>.9 else .8);d.ellipse((X-q,Y-q,X+q,Y+q),fill=255)
    a=np.asarray(im,np.float32);h,w=a.shape;h-=h%S;w-=w%S;return corta(a[:h,:w].reshape(h//S,S,w//S,S).mean((1,3)))
def junta(base,topo_b,esq_b,ac,topo_a,esq_a):
    """une dois desenhos posicionados (topo/esq em px relativos à linha de base) -> desenho, topo, esq"""
    T=max(topo_b,topo_a);B=min(topo_b-base.shape[0],topo_a-ac.shape[0]);E=min(esq_b,esq_a);D=max(esq_b+base.shape[1],esq_a+ac.shape[1]);o=np.zeros((T-B,D-E),np.float32)
    for a,t,e in((base,topo_b,esq_b),(ac,topo_a,esq_a)):
        s=o[T-t:T-t+a.shape[0],e-E:e-E+a.shape[1]];np.maximum(s,a,out=s)
    return o,T,E
def acentos(f,tipo,mestre,ita):
    """desenhos do acento para esta fonte: dict marca -> (minúscula, maiúscula)"""
    px=f.px;gm=arr(mestre,'`')[1];tm=arr(mestre,'~')[1];g=None
    if tipo!='i':
        g=arr(f,'`')[1] if ord('`') in dict(f.mapa) else None
    if g is None:g=corta(escala(gm,round(gm.shape[1]*px/48+.4),max(3,round(gm.shape[0]*px/48+.3))))
    if tipo=='n':g=corta(engrossa(g,px*.045))
    ag=g[:,::-1];h,w=g.shape;s=max(1,round(w*.38)) if tipo!='n' else max(2,round(w*.48));c=np.zeros((h,2*w-s),np.float32);c[:,:w]=ag;c[:,w-s:]=np.maximum(c[:,w-s:],g)
    if tipo=='i':ti=arr(f,'~')[1]
    else:
        tw=round(px*(.375 if tipo=='r' else .42));th=max(3,round(px*(.145 if tipo=='r' else .18)));ti=corta(escala(tm,tw,th))
        ti=np.clip(ti*255/max(1,ti.max()),0,255)
    _,pt=arr(f,'.');pt=corta(pt);v=max(2,round(px*.1));dw=pt.shape[1];tr=np.zeros((min(pt.shape[0],round(px*.12)+1),2*dw+v),np.float32);tr[:,:dw]=pt[:tr.shape[0]];tr[:,dw+v:]=pt[:tr.shape[0]]
    A={'\u0300':g,'\u0301':ag,'\u0302':c,'\u0303':ti,'\u0308':tr}
    if tipo=='i':
        for m in('\u0300','\u0301','\u0302'):A[m]=inclina(A[m],.2)
        A['\u0300']=arr(f,'`')[1]
    return {m:(a,escala(a,a.shape[1],max(3,round(a.shape[0]*.8))) if a.shape[0]>3 else a) for m,a in A.items()}
def acentua(f,tipo,mestre,ita,neg):
    A=acentos(f,tipo,mestre,ita);k=.2 if tipo=='i' else 0;gx,ax=arr(f,'x');gH,aH=arr(f,'H');xh=gx.topo;cap=gH.topo;gl,al=arr(f,'l');tr=(al.sum(1)/255).max()
    novos=[]
    for c in LETRAS:
        if ord(c) in dict(f.mapa):continue
        if c in 'ªº':
            fb=neg;gb,b=arr(fb,'a' if c=='ª' else 'o');e=f.px/fb.px*.6;a=escala(b,max(4,round(b.shape[1]*e)),max(5,round(b.shape[0]*e)))
            if tipo=='i':a=inclina(a,k)
            topo=cap;esq=1;av=a.shape[1]+2;gb0=arr(f,'o')[0]
        else:
            bs,m=unicodedata.normalize('NFD',c);gb0,b=arr(f,bs);topo,esq,av=gb0.topo,gb0.esq,gb0.avx/64;mai=bs.isupper()
            if bs=='i':b=b[topo-(xh+1):] if topo>xh+1 else b;topo=min(topo,xh+1);
            if bs=='i':
                z=np.flatnonzero(b.max(1)>40)[0];b=b[z:];topo-=z
            if m=='\u0327':
                ce=cedilha(f.px,max(1.5,tr*(.72 if tipo!='n' else .6)),k)
                X=np.flatnonzero(b[-3:].max(0)>40);cx=esq+(X[0]+X[-1]+1)/2;larg0=ce.shape[1]
                a,topo,esq=junta(b,topo,esq,ce,1,int(round(cx-larg0*.5)))
            else:
                ac=A[m][1 if mai else 0];ref=cap if mai else xh;gap=1 if mai or f.px<30 else round(f.px*.05)
                if not mai and m in('\u0300','\u0301','\u0302'):gap=max(1,round(f.px*.075))
                if not mai and m in('\u0303','\u0308'):gap=max(1,round(f.px*.11))
                ta=ref+gap+ac.shape[0]
                lin=b[:max(2,b.shape[0]//2)] if bs not in 'Aa' else b
                X=np.flatnonzero(b.max(0)>40);cx=esq+(X[0]+X[-1]+1)/2
                if tipo=='i':
                    n=b.shape[0]-1;meio=[(np.flatnonzero(r>40)[0]+np.flatnonzero(r>40)[-1]+1)/2 for r in b if r.max()>40];cx=esq+float(np.mean(meio))+k*((ref+gap+ac.shape[0]/2)-(topo-b.shape[0]/2))
                a,topo,esq=junta(b,topo,esq,ac,ta,int(np.floor(cx-ac.shape[1]/2+.5)))
        g=F.Glifo();g.gris,g.modo,g.avy=256,2,0;a=np.clip(np.rint(a),0,255).astype(np.uint8);g.lin,g.larg=a.shape;g.passo=g.larg;g.topo,g.esq=int(topo),int(esq);g.avx=int(round(av))*64
        g.dados=F.comprime(a.tobytes());assert len(g.dados)<65536 and g.pix()==a.tobytes();novos.append((c,g))
    # traços e reticências que faltam ou são vazios na fonte (no negrito do jogo o "-" e o "—" não têm desenho)
    M=dict(f.mapa);vazio=lambda c:ord(c) not in M or not f.gl[M[ord(c)]-1].lin
    y=round(xh*.42);t=max(2,round(tr*.85)) if tipo=='n' else None
    if t is None:gh,ah=arr(f,'-');fx=ah.max(1);y=gh.topo
    else:fx=np.full(t,255.,np.float32);y=round(xh*.5+t/2)
    for c,L,av in(('-',round(f.px*.3),round(f.px*.42)),('—',f.px-2,f.px)):
        if vazio(c):
            a=np.repeat(fx[:,None],L,1);g=F.Glifo();g.gris,g.modo,g.avy=256,2,0;g.lin,g.larg=a.shape;g.passo,g.topo,g.esq,g.avx=L,y,(av-L)//2,av*64
            g.dados=F.comprime(a.astype(np.uint8).tobytes());novos.append((c,g))
    for c,g in [n for n in novos if ord(n[0]) in M]:f.gl[M[ord(c)]-1]=g
    nomes=[c for c,_ in novos];novos=[n for n in novos if ord(n[0]) not in M]
    for c,g in novos:f.gl.append(g);f.mapa.append((ord(c),len(f.gl)))
    return nomes
def todas():
    me=F.abre(1556);n30=F.abre(1544);o={}
    for tipo,L in(('r',REG),('n',NEG),('i',ITA)):
        for i in L:f=F.abre(i);acentua(f,tipo,me,None,n30);o[i]=f
    return o
if __name__=='__main__':
    p=sys.argv[1];os.makedirs(p,exist_ok=True)
    for i,f in todas().items():
        d=F.grava(f);q=F.le(d);assert F.grava(q)==d and len(q.mapa)==len(q.gl);open(f'{p}/{i:05d}_{i:08x}.bin','wb').write(d);print(i,len(q.gl),len(d))
