"""Redesenha os botoes em portugues com as letras do proprio jogo -> saida/imagens"""
import sys,io,os,hashlib
sys.path.insert(0,'ferramentas');from ver import abre,pk,T
from letras import preench,comps
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
# ---------- alfabeto: (imagem, letras na ordem, linha de base)
FONTE=[(62,'search',50),(75,'of_',50),(1645,'back',54),(42890,'cl___',51),(41940,'_pin!',51),(89,'___t',51),(22160,'m__',58),(22238,'__v_',58),(41965,'qu__',58),(1638,'C-d___',33),(1675,'B-____',33),(1665,'A-____',33),(1651,'E-____',33)]
AL={}
def junta(L):
    o=[]
    for a in L:
        if o and a[0]>=o[-1][0]-1 and a[0]<o[-1][1]-3 and (a[3]-a[2]<9 or o[-1][3]-o[-1][2]<9) and a[2]!=o[-1][2]: p=o[-1];o[-1]=[min(p[0],a[0]),max(p[1],a[1]),min(p[2],a[2]),max(p[3],a[3]),p[4]+[a[4]]]
        else: o.append([*a[:4],[a[4]]])
    return o
def poe(ch,g,topo): AL.setdefault(ch,(g,topo))   # topo = linha do 1o pixel relativa a base
for i,s,base in FONTE:
    f=preench(i);lab,L=comps(f);L=junta(L)
    if i==1651: L=[[7,30,5,33,[1]]]+L[2:] if L[0][1]<=30 and L[1][0]<30 else L
    for ch,(x0,x1,y0,y1,ks) in zip(s,L):
        if ch=='_': continue
        x0-=1;x1+=1;y0-=1;y1+=1
        m=nd.binary_dilation(np.isin(lab,ks),iterations=1,structure=np.ones((3,3)))|(f>0)&(ch=='E')
        poe(ch,(f*m)[y0:y1,x0:x1],y0-base)
INC=0.175 # inclinacao: px por linha
def poli(ps,w,h,S=8):
    im=Image.new('L',(w*S,h*S));d=ImageDraw.Draw(im)
    for p in ps: d.polygon([(x*S,y*S) for x,y in p],fill=255)
    return np.asarray(im.resize((w,h),Image.BOX))/255.
def cisalha(g,k):
    h,w=g.shape;ys,xs=np.mgrid[0:h,0:w].astype(float);return nd.map_coordinates(np.pad(g,((0,0),(8,8))),[ys,xs+8+k*(ys-h/2)],order=1)
def cola(a,ta,b,tb,dx):
    """junta b sobre a (dx a partir da esquerda de a)"""
    t=min(ta,tb);x=min(0,dx);h=max(ta+a.shape[0],tb+b.shape[0])-t;w=max(a.shape[1],dx+b.shape[1])-x;o=np.zeros((h,w))
    for g,tt,xx in ((a,ta,0),(b,tb,dx)): v=o[tt-t:tt-t+g.shape[0],xx-x:xx-x+g.shape[1]];np.maximum(v,g,out=v)
    return o,t
def sl(y): return -INC*y
def par(x0,x1,y0,y1): return [(x0+sl(y0),y0),(x1+sl(y0),y0),(x1+sl(y1),y1),(x0+sl(y1),y1)]
AL['z']=(poli([par(5.6,20.6,1,5),[(14.6,5),(19.9,5),(9.5,16),(4.2,16)],par(4.6,20.2,16,20)],22,21),-20)
q,t=AL['q'];h=q.shape[0]
AL['g']=cola(q,t,poli([par(5,18.5,h-6,h-1)],q.shape[1],h),t,0)
H=21;W=24
AL['x']=(poli([[(4.6,1),(10.6,1),(17.4,20),(11.4,20)],[(15.6,1),(21.4,1),(7,20),(1.2,20)]],W,H),-20)
def acento(ch,base,ps,w,h,topo,dx): g,t=AL[base];AL[ch]=cola(g,t,poli(ps,w,h),topo,dx)
acento('é','e',[[(5,1),(11.5,1),(6,6.5),(1.5,6.5)]],13,8,-29,8)
acento('ã','a',[[(1.6,6.5),(2.6,2),(4,1),(8,1),(11,3),(12.6,3),(13,1),(16.4,1),(15.4,5.2),(14,6.4),(10,6.4),(7,4.4),(5.4,4.4),(5,6.5)]],18,8,-29,5)
acento('ç','c',[[(5.5,0),(10,0),(9.4,2),(11.2,2),(10,8),(2.6,8),(3.2,5),(6.6,5),(6.9,4),(4.6,4)]],13,9,-1,2)
def palavra(tx,sx=1,sy=1,larg=None,gap=0):
    """mascara (float) da palavra e linha da base"""
    S=[];x=0
    for ch in tx:
        if ch==' ': x+=9;continue
        g,t=AL[ch];S.append((x,g,t));x+=g.shape[1]+gap+(-1 if ch in 'rt' else 0)
    top=min(t for _,_,t in S);bot=max(t+g.shape[0] for _,g,t in S);o=np.zeros((bot-top,x+2))
    for X,g,t in S: v=o[t-top:t-top+g.shape[0],X:X+g.shape[1]];np.maximum(v,g,out=v)
    c=np.where(o.max(0)>.3)[0];o=o[:,c[0]:c[-1]+1]
    if larg and o.shape[1]*sx>larg: sx=larg/o.shape[1]
    if sx!=1 or sy!=1:
        n=(max(1,round(o.shape[1]*sx)),max(1,round(o.shape[0]*sy)));o=np.asarray(Image.fromarray((o*255).astype('uint8')).resize(n,Image.LANCZOS))/255.
    return o,round(-top*sy)
def pre(i):
    a=np.asarray(abre(i)).astype(float)/255;a[...,:3]*=a[...,3:];return a
def fundo(P,m):
    """refaz as linhas tapadas pela mascara (escovado e' horizontal)"""
    B=P.copy();h,w=m.shape
    for y in range(h):
        lab,n=nd.label(m[y])
        for (s,) in nd.find_objects(lab):
            a,b=s.start,s.stop
            l=P[y,max(0,a-4):a].mean(0) if a>0 else None;r=P[y,b:b+4].mean(0) if b<w else None
            if l is None: l=r
            if r is None: r=l
            if l is None: continue
            t=((np.arange(a,b)-a+.5)/(b-a))[:,None];B[y,a:b]=l*(1-t)+r*t
    return B
from estilo import dist,compoe,mede
ERR={}
def desenha(P,B,F0,F1,R,brilho=None,ok=None):
    """mede contorno, sombra e brilho em (P,B,F0) e desenha F1 com eles"""
    D0=dist(F0);c=np.median(P[F0>.97][:,:3],0)
    if brilho is None and R>10: brilho=(0.,.985,1.)
    e,st=mede(P,B,F0,D0,brilho,ok);ERR[len(ERR)]=(round(float(e),3),st['sy'],st['sx'],st['A'])
    D1=dist(F1);O=compoe(B,F1,D1,st);return np.clip(O,0,1),D1<=R
def salva(O,i,copias=True):
    O=O.copy();a=O[...,3:];O[...,:3]=np.where(a>0,O[...,:3]/np.maximum(a,1e-6),0)
    im=Image.fromarray((np.clip(O,0,1)*255+.5).astype('uint8'));b=io.BytesIO();im.save(b,'PNG')
    for j in COP[hashlib.md5(pk.le(pk.ent[i])).hexdigest()] if copias else [i]:
        open(f"saida/imagens/{j:05d}_{pk.ent[j]['id']:08x}.png",'wb').write(b.getvalue())
    FEITAS.append(i)
COP={};FEITAS=[]
def copias(ids):
    for i in ids: COP.setdefault(hashlib.md5(pk.le(pk.ent[i])).hexdigest(),[]).append(i)
