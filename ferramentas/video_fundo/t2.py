import sys,os,functools,numpy as np,cv2,warnings;warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tf import A,J,d,M,linhas,refs,W,H,S
f32=lambda X,q:X[q].astype(np.float32)/255
# cena: a,b, camadas, caixa, quadros com texto todo, deriva do texto, inclinação do feixe
CEN={6:(686,763,[(1,0,-1.2),(1,-.27,0)],(0,90,800,400),(746,758),(1,-.27,0),None),7:(776,860,[(1,0,1.23),(1,-.27,0)],(180,270,W,H),(838,853),(1,-.27,0),None),
15:(1769,1838,[(1,-1.52,.02)],(0,300,900,H),(1818,1838),(1,.53,-.05),-.105),16:(1857,1930,[(.9983,-.08,.1)],(120,30,W,270),(1912,1930),(1,-.49,-.044),.089),
17:(1951,2025,[(1,0,1.52)],(40,320,W,520),(2000,2024),(1,-.53,-.047),.09),18:(2034,2069,[(1,0,-1.52)],(40,50,600,200),(2060,2069),(1,.57,-.043),-.098),
19:(2331,2466,[(.99805,.0,0),(.99845,-.015,0),(.9987,-.012,0),(.9976,0,0)],(0,215,W,340),(2375,2465),(1.00038,0,0),None)}
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
@functools.lru_cache(None)
def texto(k):
    a,b,_,(x0,y0,x1,y1),(f0,f1),D,sl=CEN[k];o=[]
    for X,j in((A,0),(J,1)):
        F=[cv2.warpAffine(f32(X,q+(d(q) if j else 0)).min(-1),M(D,f1-q),(W,H),borderMode=cv2.BORDER_REPLICATE) for q in np.linspace(f0,f1,9).astype(int)]
        T=np.min(F,0);t=np.zeros((H,W),np.uint8);Th=T-cv2.morphologyEx(T.astype(np.float32),cv2.MORPH_OPEN,el(25 if k in(6,7,19) else 17));t[y0:y1,x0:x1]=((Th>.09)&(T>.5))[y0:y1,x0:x1];t=cv2.morphologyEx(t,cv2.MORPH_OPEN,np.ones((4,2),np.uint8))
        if sl is not None:
            n=71;K=np.zeros((int(abs(sl)*n)+3,n),np.uint8)
            for x in range(n):K[int(round((x if sl>0 else n-1-x)*abs(sl)))+1,x]=1
            lz=cv2.morphologyEx(t,cv2.MORPH_OPEN,K);t[cv2.dilate(lz,np.ones((5,3),np.uint8))>0]=0
        o.append(t)
    return o
def cursor(w,k):
    if k not in(6,7,19):return np.zeros((H,W),np.uint8)
    x0,y0,x1,y1=CEN[k][3];z=np.zeros_like(w);z[y0:y1,x0:x1]=w[y0:y1,x0:x1];g=cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((45,21)));h=cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((21,61)));h=np.maximum(h,cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((101,21))))
    c=((g>.85)&(g-h>.12)).astype(np.uint8);return cv2.dilate(c,np.ones((9,9),np.uint8))&(z>.6)
def masc(q,k,X,j,n=11):
    a,b,_,(x0,y0,x1,y1),(f0,f1),D,_=CEN[k];t=cv2.warpAffine(texto(k)[j],M(D,q-f1),(W,H),flags=cv2.INTER_NEAREST)
    c=cursor(f32(X,q).min(-1),k)
    return cv2.dilate(t|c,el(n))>0
@functools.lru_cache(40)
def comp(q,k):
    """junta os dois idiomas: cada pixel vem do vídeo que não tem letra ali; devolve também onde os dois têm"""
    a=f32(A,q);jq=q+min(0,d(q));b=f32(J,jq);E=masc(q,k,A,0);G=masc(jq,k,J,1) if d(q)==0 else (cv2.dilate(cv2.warpAffine(texto(k)[1],M(CEN[k][5],q-CEN[k][4][1]),(W,H),flags=cv2.INTER_NEAREST)|cursor(b.min(-1),k),el(11))>0)
    s=lambda z:cv2.GaussianBlur(z.astype(np.float32),(0,0),1)[...,None]
    we=np.maximum(s(E&~G),(E&~G)[...,None]);o=a*(1-we)+b*we;return o,E&G,E,G
def limpa(q,k):
    a,b,LS,_,_,_,_=CEN[k];m,K,E,G=comp(q,k);mi=np.minimum(f32(A,q),f32(J,q+min(0,d(q))));rs=refs(q,a,b,n=16,R=110 if k==19 else 60);Fs=[];Es=[];V=~K
    # fora do texto, 'a' serve; Pn = previsto por camada
    for L in LS:
        st=[]
        for r in rs:
            c,Kr,_,_=comp(r,k);mt=M(L,q-r);w=cv2.warpAffine(c,mt,(W,H));v=cv2.warpAffine((~Kr).astype(np.float32),mt,(W,H));w[v<.99]=np.nan;st.append(w)
        yy,xx=np.where(cv2.dilate(K.astype(np.uint8),np.ones((41,81),np.uint8))>0);P=np.full((H,W,3),np.nan,np.float32);P[yy,xx]=np.nanmedian(np.stack([s[yy,xx] for s in st]),0)
        bad=np.isnan(P).any(-1);P[bad]=mi[bad];C=linhas(m-P,V&~bad);C[bad]=0;e=np.abs(m-P-cv2.blur((m-P)*V[...,None],(31,3))/np.maximum(cv2.blur(V.astype(np.float32),(31,3)),1e-3)[...,None]).max(-1)*V
        Es.append(cv2.GaussianBlur(e,(0,0),6)/np.maximum(cv2.GaussianBlur(V.astype(np.float32),(0,0),6),1e-3)+bad*.0);Fs.append(np.clip(P+np.clip(C,-.6,.6),0,1))
    i=np.argmin(Es,0);F=np.take_along_axis(np.stack(Fs),i[None,...,None],0)[0];al=np.maximum(cv2.GaussianBlur(K.astype(np.float32),(0,0),1),K)[...,None];return m*(1-al)+F*al,K,E|G
if __name__=='__main__':
    cv2.setNumThreads(3);R=[]
    for z in sys.argv[2:]:
        k,q=map(int,z.split(':'));o,K,T=limpa(q,k);n=f32(A,q);n[K]=n[K]*.4+np.array([0,0,.6]);r=np.concatenate([n,o],1);r=(r*255).astype(np.uint8);cv2.putText(r,z,(4,20),0,.6,(0,255,255),1);R.append(r)
    cv2.imwrite(f'{S}/{sys.argv[1]}.png',np.concatenate(R))
