import sys,os,numpy as np,cv2
S=os.path.dirname(os.path.abspath(__file__));A=np.load(f'{S}/en_us.npy',mmap_mode='r');J=np.load(f'{S}/jpr.npy',mmap_mode='r');OFF=np.load('saida/vlr_f/off.npy');W,H=960,544
def d(q):return 0   # o vídeo japonês é o mesmo, só 1,3% menor (já alinhado em jpr.npy)
def mn(q):return np.minimum(A[q],J[q+min(0,d(q))]).astype(np.float32)/255
# cena: (primeiro, último nítido, camadas [(escala/quadro, dx, dy)], caixas de texto, inclinação do feixe)
CEN={6:(686,763,[(1,0,-1.2),(1,-.27,0),(1,.27,0)],(0,90,800,400)),7:(775,860,[(1,0,1.23),(1,-.27,0),(1,.27,0)],(180,270,W,H)),
15:(1769,1838,[(1,-1.52,.02)],(0,300,900,H)),16:(1857,1930,[(.9983,-.08,.1)],(120,30,W,270)),17:(1951,2025,[(1,0,1.52)],(40,320,W,520)),18:(2034,2069,[(1,0,-1.52)],(40,50,600,200)),
19:(2331,2466,[(.99805,.0,0),(.99845,-.015,0),(.9987,-.012,0),(.9976,0,0)],(0,215,W,340))}
def M(L,n):
    s,dx,dy=L;n=int(n);s=float(s)**n;return np.float32([[s,0,480*(1-s)+dx*n],[0,s,272*(1-s)+dy*n]])
def refs(q,a,b,n=18,R=70):
    lo,hi=max(a,q-R),min(b,q+R);return sorted({int(round(x)) for x in np.linspace(lo,hi,n)}-{q})
def linhas(C,V,sl=0):
    """correção interpolada ao longo de cada linha entre os pixels válidos dos dois lados"""
    V=V.astype(np.float32);x=np.arange(W,dtype=np.float32);o=np.empty_like(C)
    C3=cv2.blur(C*V[...,None],(5,1));V3=cv2.blur(V,(5,1));Cs=C3/np.maximum(V3,1e-3)[...,None]
    for y in np.where(V.min(1)<1)[0]:
        g=V[y]>0
        if g.sum()<2:o[y]=0;continue
        for c in range(3):o[y,:,c]=np.interp(x,x[g],Cs[y,g,c])
    return o
def limpa(q,k,full=False):
    a,b,LS,(x0,y0,x1,y1)=CEN[k];m=mn(q);rs=refs(q,a,b,R=110 if k==19 else 60);Ps=[]
    fr=[mn(r) for r in rs]
    for L in LS:
        st=np.stack([cv2.warpAffine(f,M(L,q-r),(W,H),flags=cv2.INTER_LINEAR,borderValue=(9,9,9)) for f,r in zip(fr,rs)]);g=st.sum(-1);i=np.argsort(g,0)[1:4];P=np.take_along_axis(st,i[...,None],0);P=np.where(P>5,np.nan,P)
        with np.errstate(all='ignore'):P=np.nanmean(P,0)
        Ps.append(np.where(np.isnan(P),m,P).astype(np.float32))
    box=np.zeros((H,W),bool);box[y0:y1,x0:x1]=1;w=m.min(-1)
    # texto: quase branco e mais claro que o fundo previsto em todas as camadas; feixe (linha fina) fica
    ex=np.min([ (m-P).min(-1) for P in Ps],0);t=((w>.62)&(ex>.10)&box).astype(np.uint8)
    lz=cv2.morphologyEx(t,cv2.MORPH_OPEN,np.ones((1,45),np.uint8));gr=cv2.dilate(cv2.morphologyEx(t,cv2.MORPH_OPEN,np.ones((13,5),np.uint8)),np.ones((7,7),np.uint8));t[(cv2.dilate(lz,np.ones((5,3),np.uint8))>0)&(gr==0)]=0
    t=cv2.morphologyEx(t,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));K=cv2.dilate(t,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))>0
    V=~K;Cs=[];E=[]
    for P in Ps:
        C=linhas(m-P,V);C=np.where(np.isfinite(C),C,0);D=np.abs(m-P-cv2.blur((m-P)*V[...,None],(41,3))/np.maximum(cv2.blur(V.astype(np.float32),(41,3)),1e-3)[...,None]).max(-1)*V
        E.append(cv2.GaussianBlur(D,(0,0),7)/np.maximum(cv2.GaussianBlur(V.astype(np.float32),(0,0),7),1e-3));Cs.append(np.clip(P+C,0,1))
    i=np.argmin(E,0);F=np.take_along_axis(np.stack(Cs),i[None,...,None],0)[0];al=cv2.GaussianBlur(K.astype(np.float32),(0,0),1.)[...,None];al=np.maximum(al,cv2.erode(K.astype(np.uint8),np.ones((3,3)))[...,None]);o=m*(1-al)+F*al
    return (o,K,m) if full else o
if __name__=='__main__':
    cv2.setNumThreads(4);R=[]
    for z in sys.argv[2:]:
        k,q=map(int,z.split(':'));o,K,m=limpa(q,k,True);n=m.copy();n[K]=n[K]*.4+np.array([0,0,.6]);r=np.concatenate([n,o],1);r=(r*255).astype(np.uint8);cv2.putText(r,z,(4,20),0,.6,(0,255,255),1);R.append(r)
    cv2.imwrite(f'{S}/{sys.argv[1]}.png',np.concatenate(R))
