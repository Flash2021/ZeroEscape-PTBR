r"""Base das imagens do VLR: lê/grava DDS sem compressão, recorta as letras do próprio jogo (cobertura 0..1) e escreve palavras novas com elas."""
import os,sys,struct
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T=RAIZ+'/extraido/ze2_todas/';EN=RAIZ+'/extraido/ze2_img/en/';JP=RAIZ+'/extraido/ze2_img/jp/';SAI=RAIZ+'/saida/vlr_img/'
def abre(p):return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)/255
def grava(orig,a,sai):
    d=open(orig,'rb').read();h,w=struct.unpack_from('<II',d,12);m=struct.unpack_from('<IIII',d,92);bits=struct.unpack_from('<I',d,88)[0];mip=struct.unpack_from('<I',d,28)[0]
    n=bits//8;assert bits in(24,32) and mip in(0,1) and len(d)==128+w*h*n and a.shape==(h,w,4),(orig,bits,mip,len(d),a.shape)
    b=np.clip(np.rint(a*255),0,255).astype(np.uint8);o=np.frombuffer(d,np.uint8,offset=128).reshape(h,w,n).copy()
    for c in range(4):
        if m[c] and not(n==3 and c==3):o[...,{0xff:0,0xff00:1,0xff0000:2,0xff000000:3}[m[c]]]=b[...,c]
    os.makedirs(os.path.dirname(sai),exist_ok=True);r=d[:128]+o.tobytes();open(sai,'wb').write(r)
    # só mexe onde mudou: o resto sai byte a byte igual
    return r
def cob(I,B,cor):
    """cobertura da letra de cor 'cor' sobre o fundo B (opaco)"""
    d=np.asarray(cor)[:3]-B[...,:3];return np.clip(((I[...,:3]-B[...,:3])*d).sum(-1)/np.maximum((d*d).sum(-1),1e-4),0,1)
def linhas(I,x0,x1,m=6):
    """fundo: cada linha interpolada entre as colunas logo antes de x0 e logo depois de x1"""
    B=I.copy();a=np.median(I[:,x0-m:x0],1);b=np.median(I[:,x1:x1+m],1);t=np.linspace(0,1,x1-x0)[None,:,None];B[:,x0:x1]=a[:,None]*(1-t)+b[:,None]*t;return B
class Alfa:
    """letras: c -> (cobertura recortada, esquerda, direita); base comum = linhas y0:y1"""
    def __init__(s):s.L={}
    def poe(s,M,txt,y0,y1,x0=0,x1=None,lim=.12,junta=1):
        """separa a faixa em letras por colunas vazias"""
        F=M[y0:y1,x0:x1];c=F.max(0)>lim;n,k=nd.label(c);S=[q[0] for q in nd.find_objects(n)]
        assert len(S)==len(txt.replace(' ','')),(txt,len(S),[(q.start+x0,q.stop+x0) for q in S])
        for ch,q in zip(txt.replace(' ',''),S):
            if ch not in s.L:s.L[ch]=F[:,max(0,q.start-1):q.stop+1].copy()
        return [(q.start+x0,q.stop+x0) for q in S]
    def alt(s):return next(iter(s.L.values())).shape[0]
def tracos(h,w,L,t,S=8):
    """desenha traços de ponta redonda: L=[(x0,y0,x1,y1)...], grossura t"""
    im=Image.new('L',(w*S,h*S));d=ImageDraw.Draw(im);r=t*S/2
    for x0,y0,x1,y1 in L:
        d.line([(x0*S,y0*S),(x1*S,y1*S)],fill=255,width=int(round(2*r)))
        for x,y in((x0,y0),(x1,y1)):d.ellipse((x*S-r,y*S-r,x*S+r,y*S+r),fill=255)
    return np.asarray(im.resize((w,h),Image.BOX),np.float32)/255
def esc(a,w,h):return np.clip(np.asarray(Image.fromarray(a.astype(np.float32)).resize((max(1,int(round(w))),max(1,int(round(h)))),Image.LANCZOS if w>=a.shape[1] or h>=a.shape[0] else Image.BICUBIC)),0,1)
def palavra(A,txt,esp,espaco=None,pares={}):
    """junta as letras com 'esp' px entre elas (pares: ajuste por dupla)"""
    h=max(v.shape[0] for v in A.values());xs=[];x=0.;ant=None
    for ch in txt:
        if ch==' ':x+=espaco or h*.3;ant=None;continue
        if ant:x+=esp+pares.get(ant+ch,0)
        xs.append((ch,x));x+=A[ch].shape[1]-2;ant=ch
    o=np.zeros((h,int(np.ceil(x))+3),np.float32)
    for ch,x in xs:
        g=A[ch];i=int(round(x));o[:g.shape[0],i:i+g.shape[1]]=np.maximum(o[:g.shape[0],i:i+g.shape[1]],g[:,:o.shape[1]-i])
    return o
def cola(B,M,y,x,cor):
    """pinta a máscara M na cor (opaca) sobre B em (y,x) (x pode ser quebrado)"""
    y=int(round(y));x=int(round(x));h,w=M.shape;a=M[...,None];c=np.append(np.asarray(cor,np.float32)[:3],1.);r=B[y:y+h,x:x+w];ar=r[...,3:];
    al=a+ar*(1-a);rgb=np.where(al>1e-6,(c[:3]*a+r[...,:3]*ar*(1-a))/np.maximum(al,1e-6),r[...,:3]);B[y:y+h,x:x+w]=np.concatenate([rgb,al],-1);return B
