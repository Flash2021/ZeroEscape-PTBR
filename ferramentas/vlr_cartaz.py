r"""Troca de textos dentro das imagens do VLR: limpa o fundo juntando a imagem inglesa com a japonesa e escreve em português,
medindo no texto inglês o tamanho, a largura, a grossura, a nitidez e a cor (o texto inglês redesenhado tem que bater com o original)."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_letra import *
from PIL import ImageFont
import cv2
FL=RAIZ+'/fontes_livres/'
CLA=(FL+'classico/URWClassico-Regular.otf',None);CLB=(FL+'classico/URWClassico-Bold.otf',None);BAS=(FL+'Baskervville_wght.ttf',[500]);NOT=(FL+'NotoSansJP.ttf',[850])
S=6;_C={}
def ft(f,tam):
    k=(f[0],str(f[1]),tam)
    if k not in _C:
        F=ImageFont.truetype(f[0],tam)
        if f[1]:F.set_variation_by_axes(f[1])
        _C[k]=F
    return _C[k]
def risca(txt,f,tam,eng=0,esp=0):
    """máscara grande (S vezes) e caixa: (arr, x da origem, linha de base)"""
    F=ft(f,tam);m=tam;sw=int(round(eng));w=int(F.getlength(txt)+abs(esp)*len(txt))+2*m;im=Image.new('L',(w,tam*2),0);d=ImageDraw.Draw(im)
    if not esp:d.text((m,int(tam*1.35)),txt,font=F,fill=255,anchor='ls',stroke_width=sw)
    else:
        x=m
        for c in txt:d.text((x,int(tam*1.35)),c,font=F,fill=255,anchor='ls',stroke_width=sw);x+=F.getlength(c)+esp
    return np.asarray(im,np.float32)/255,m,int(tam*1.35)
def caixa(M,l=.5):
    y,x=np.where(M>l);return x.min(),y.min(),x.max()+1,y.max()+1
def poe_masc(H,W,G,ox,by,x,y,sx,sy,sig):
    """leva a máscara grande para a tela HxW: origem (ox,by) da máscara cai em (x,y)"""
    A=np.float32([[sx,0,x-ox*sx],[0,sy,y-by*sy]]);k=4;A2=A*k;A2[0,2]+=.5*sx*k-.5;A2[1,2]+=.5*sy*k-.5;R=cv2.warpAffine(G,A2,(W*k,H*k),flags=cv2.INTER_AREA if min(sx,sy)*k<1 else cv2.INTER_LINEAR)
    R=cv2.resize(R,(W,H),interpolation=cv2.INTER_AREA);return cv2.GaussianBlur(R,(0,0),sig) if sig>.05 else R
def tinta(I,B):
    d=I[...,:3]-B[...,:3];e=np.abs(d).max(-1);return e
def fundo(I,J,cx,claro,listras=True,lim=.07):
    """caixa cx=(x0,y0,x1,y1): onde a japonesa não tem texto usa ela; onde as duas têm, completa pela linha (listras) ou pinta por perto"""
    x0,y0,x1,y1=cx;s=(slice(y0,y1),slice(x0,x1));a=I[s][...,:3];b=J[s][...,:3];P=np.minimum(a,b) if claro else np.maximum(a,b)
    if listras:ref=np.percentile(P,35,1,keepdims=True)
    else:ref=cv2.medianBlur((P*255).astype(np.uint8),31).astype(np.float32)/255
    m=(P-ref).max(-1)>lim if claro else (ref-P).max(-1)>lim
    m=nd.binary_dilation(m,iterations=2);R=P.copy()
    if listras:
        xs=np.arange(P.shape[1])
        for y in range(P.shape[0]):
            g=~m[y]
            if g.sum()<3:R[y]=ref[y];continue
            if m[y].any():
                for c in range(3):R[y,:,c][m[y]]=np.interp(xs[m[y]],xs[g],P[y,:,c][g])
    else:R=cv2.inpaint((P*255).astype(np.uint8),m.astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)/255
    B=I.copy();B[s]=np.concatenate([R,I[s][...,3:]],-1);return B
class Medida:pass
def mede(I,B,cx,en,f,claro=True,esp=0,tam=120,engs=(0,1,2,3,4,5,6,7),sigs=(.35,.5,.65,.85,1.1)):
    x0,y0,x1,y1=cx;e=tinta(I,B)[y0:y1,x0:x1];top=np.percentile(e[e>e.max()*.5],85);M=np.clip(e/top,0,1);m=Medida()
    q=M>.85;m.cor=np.median(I[y0:y1,x0:x1][q],0);M=cob(I[y0:y1,x0:x1],B[y0:y1,x0:x1],m.cor);M=np.where(M<.12,0,M);xa,ya,xb,yb=caixa(M,.5);m.cx=(xa+x0,ya+y0,xb+x0,yb+y0);best=None
    def lim(M,ax):   # borda com fração de pixel
        v=M.max(ax);i=np.where(v>.5)[0];a,b=i[0],i[-1];return a-(v[a-1] if a else 0),b+1+(v[b+1] if b+1<len(v) else 0)
    X=lim(M,0);Y=lim(M,1)
    for g in engs:
        G,ox,by=risca(en,f,tam,g,esp);a,b,c,d=caixa(G)
        for enc in(0,.4,.8):
            sx=(X[1]-X[0]-enc)/(c-a);sy=(Y[1]-Y[0]-enc)/(d-b);x=X[0]+enc/2-(a-ox)*sx;y=Y[0]+enc/2-(b-by)*sy
            for s in sigs:
                R=poe_masc(y1-y0,x1-x0,G,ox,by,x,y,sx,sy,s);er=abs(R.sum()/M.sum()-1)+1.5*abs((R**2).sum()/(M**2).sum()-1)+.02*np.abs(R-M).mean()/M.mean()
                if best is None or er<best[0]:best=(er,g,s,sx,sy,x+x0,y+y0)
    m.er,m.eng,m.sig,m.sx,m.sy,m.x,m.y=best;m.f=f;m.tam=tam;m.esp=esp;m.meio=(m.cx[0]+m.cx[2])/2;return m
def escreve(B,m,pt,x=None,y=None,al='c',mx=None,sx=None,sy=None,cor=None,opac=1.):
    """al: c centro, e esquerda (x = borda da tinta), d direita"""
    G,ox,by=risca(pt,m.f,m.tam,m.eng,m.esp);a,b,c,d=caixa(G);sx=sx or m.sx;sy=sy or m.sy;w=(c-a)*sx
    if mx and w>mx:sx*=mx/w;w=mx
    x=m.meio if x is None else x;x=x-w/2 if al=='c' else x-w if al=='d' else x;y=m.y if y is None else y
    R=poe_masc(B.shape[0],B.shape[1],G,ox,by,x-(a-ox)*sx,y,sx,sy,m.sig)*opac;c=m.cor if cor is None else np.asarray(cor,np.float32)
    a=R[...,None];o=B.copy();o[...,:3]=B[...,:3]*(1-a)+c[:3]*a
    if B.shape[-1]==4:o[...,3]=np.maximum(B[...,3],B[...,3]*(1-R)+(c[3] if len(c)>3 else 1)*R)
    m.sai=(x,y,w,sx/m.sx);return o
def troca(I,J,cx,en,pt,f,claro=True,listras=True,engs=(1,2,3),sigs=(.35,.5,.65),al='c',mx=None,lim=.07,base=None,fala=True,**k):
    """uma legenda só: limpa, mede e escreve em cima de 'base' (padrão: a própria imagem)"""
    F=fundo(I,J,cx,claro,listras,lim);m=mede(I,F,cx,en,f,claro,engs=(2,) if f is CLA else engs,sigs=(.45,) if f is CLA else sigs);x0,y0,x1,y1=cx;B=(I if base is None else base).copy();B[y0:y1,x0:x1]=F[y0:y1,x0:x1]
    x=None if al=='c' else(m.cx[0] if al=='e' else m.cx[2]);B=escreve(B,m,pt,x=k.pop('x',x),al=al,mx=mx,**k)
    if fala:print(f'{en!r:28}->{pt!r:28} erro {m.er:.2f} eng {m.eng} nit {m.sig} larg/alt {m.sx/m.sy:.2f} aperto {m.sai[3]:.2f}')
    return B
def par(n):
    return abre(EN+f'{n:05d}.dds'),abre(JP+f'{n:05d}.dds')
def solta(n,a):grava(EN+f'{n:05d}.dds',a,SAI+f'soltas/{n:05d}.dds')
def grupos(I,J,claro=True,dx=9,dy=2,lim=.12,minimo=20):
    """caixas (x0,y0,x1,y1) dos textos ingleses que mudam entre as versões"""
    d=(I-J)[...,:3];d=(d if claro else -d).max(-1)>lim;g=cv2.dilate(d.astype(np.uint8),np.ones((2*dy+1,2*dx+1),np.uint8));n,k=nd.label(g);o=[]
    for i,q in enumerate(nd.find_objects(n)):
        y,x=np.where(d[q]&(n[q]==i+1))
        if len(x)>=minimo:o.append((int(x.min()+q[1].start),int(y.min()+q[0].start),int(x.max()+1+q[1].start),int(y.max()+1+q[0].start)))
    return sorted(o,key=lambda b:(b[1]//12,b[0]))
def achados(I,claro=True,dx=9,dy=2,lim=.3,minimo=20,lh=60,lv=34):
    """textos de uma imagem só: tira as linhas compridas da tabela e agrupa o resto"""
    a=I[...,:3];r=np.median(a,1,keepdims=True);d=((a-r) if claro else (r-a)).max(-1)>lim;u=d.astype(np.uint8)
    L=cv2.morphologyEx(u,cv2.MORPH_OPEN,np.ones((1,lh),np.uint8))|cv2.morphologyEx(u,cv2.MORPH_OPEN,np.ones((lv,1),np.uint8));u=u&(1-cv2.dilate(L,np.ones((3,3),np.uint8)))
    g=cv2.dilate(u,np.ones((2*dy+1,2*dx+1),np.uint8));n,k=nd.label(g);o=[]
    for i,q in enumerate(nd.find_objects(n)):
        y,x=np.where(u[q].astype(bool)&(n[q]==i+1))
        if len(x)>=minimo:o.append((int(x.min()+q[1].start),int(y.min()+q[0].start),int(x.max()+1+q[1].start),int(y.max()+1+q[0].start)))
    return sorted(o,key=lambda b:(b[1]//10,b[0]))
