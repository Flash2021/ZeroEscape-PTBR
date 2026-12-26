# cenas 6, 7 e 19: letra visível decidida por letra inteira e pela ordem de digitação; camada decidida no conjunto da cena
import sys,os,warnings;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import t5
from t5 import *
warnings.filterwarnings('ignore')
FIMREF={6:761,7:855,19:2466}
TETO={(6,1,0):700,(7,1,0):797}
DIL={6:13,7:13,19:11}
jx=lambda q:q+min(0,d(q))
@functools.lru_cache(24)
def wm(j,q):return f32((A,J)[j],q if j==0 else jx(q)).min(-1)
@functools.lru_cache(None)
def letras(k):
    """para cada idioma: lista (máscara da letra no quadro f1, primeiro quadro em que ela aparece)"""
    a,b,f1,D=CEN[k][0],CEN[k][1],CEN[k][4][1],CEN[k][5];z=np.load(f'{S}/enc{k}.npz');o=[]
    for j in(0,1):
        R=[]
        for n in range(2):
            if f'L{j}_{n}' not in z:continue
            Z=(z[f'L{j}_{n}']>.5).astype(np.uint8);c,L,s,_=cv2.connectedComponentsWithStats(Z);I=sorted((i for i in range(1,c) if s[i,4]>12),key=lambda i:s[i,0]);v=[]
            wf=cv2.warpAffine(wm(j,f1-2),M(D,2),(W,H));idx=[L==i for i in I]
            for q in range(a,f1+1):
                w=cv2.warpAffine(wm(j,q),M(D,f1-q),(W,H));v.append([np.mean(w[m]>.8*wf[m])>.8 for m in idx])
            v=np.array(v).astype(int);n_=len(v);ts=[]
            for m in range(len(I)):
                e=[v[:t,m].sum()+(1-v[t:,m]).sum() for t in range(n_)];ts.append(int(np.argmin(e)))
            for m in range(len(I)-2,-1,-1):ts[m]=min(ts[m],ts[m+1])
            ts=[min(t,TETO.get((k,j,n),9999)-a) for t in ts]
            if k==19:
                # hora de cada letra pela posição medida do cursor
                XQ=(([565,580,654,668,737,754,792,866],[2341,2342,2347,2350,2354,2357,2360,2366]),([325,488,559,703,783],[2341,2347,2350,2356,2357]))[j]
                sl=(XQ[0][2]-XQ[0][0])/(XQ[1][2]-XQ[1][0]);xr=[s[i,0]+s[i,2]*.5 for i in I]
                ts=[int((np.interp(x,*XQ) if x>XQ[0][0] else XQ[1][0]-(XQ[0][0]-x)/sl)-a)-1 for x in xr]
            if __name__=='__main__':print(k,'EN' if j==0 else 'JP',n,[a+t for t in ts])
            for m,t in zip(idx,ts):R.append((m.astype(np.uint8),a+t))
        # contorno real: o que é claro neste idioma e não no outro em todos os quadros parados, mais o claro fixo perto do molde
        f0=CEN[k][4][0];qs=np.linspace(f0,f1,10).astype(int);g=lambda j_,q:cv2.warpAffine(wm(j_,q),M(D,f1-q),(W,H),borderMode=cv2.BORDER_REPLICATE)
        dif=np.min([g(j,q)-g(1-j,q) for q in qs],0);U=np.max([z_ for z_,_ in R],0).astype(np.uint8);viz=lambda n:cv2.dilate(U,el(n))
        X=((dif>.05)&(viz(41)>0))|((t2.texto(k)[j]>0)&(viz(5 if k==19 else 19 if j else 9)>0))|(U>0)
        dist=np.stack([cv2.distanceTransform(1-z_,cv2.DIST_L2,3) for z_,_ in R]);lab=np.argmin(dist,0)
        R=[((X&(lab==m)).astype(np.uint8),t_) for m,(_,t_) in enumerate(R)]
        o.append(R)
    return o
def curs(j,q,k):
    w=wm(j,q);u=wm(1-j,q);O=lambda h,l:cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((h,l)));g=O(57,23);h=np.maximum(O(25,96),O(180,23));c=((g>.6)&(g-h>.08)).astype(np.uint8)
    y0=CEN[k][3][1];c[:y0]=0;c[CEN[k][3][3]:]=0;n,L,s,_=cv2.connectedComponentsWithStats(c);o=np.zeros_like(c)
    for i in range(1,n):
        m=L==i;x,y,l,al,ar=s[i]
        if 20<=l<=95 and al>=50 and ar>.65*l*al and np.mean((w-u)[m]>.06)>.1:o[m]=1
    if k==6:      # cursor em cima da letra do outro idioma: colunas inteiras brancas
        for y0,y1 in((125,215),(250,350)):
            c=(np.mean(w[y0:y1]>.80,0)>.97).astype(np.uint8)[None];c=cv2.morphologyEx(c,cv2.MORPH_OPEN,np.ones((1,45),np.uint8))[0]
            if c.any():o[y0-18:y1+18,c>0]=1
    return cv2.dilate(o,np.ones((15,19),np.uint8))
@functools.lru_cache(120)
def msk(j,q,k):
    t=np.zeros((H,W),np.uint8)
    for z,t0 in letras(k)[j]:
        if q>=t0-3:t|=z
    t=cv2.warpAffine(t,M(CEN[k][5],q-CEN[k][4][1]),(W,H),flags=cv2.INTER_NEAREST);return (cv2.dilate(t,el(DIL[k]))|curs(j,q,k))>0
@functools.lru_cache(52)
def comp(q,k):
    a=f32(A,q);b=f32(J,jx(q));E=msk(0,q,k);G=msk(1,q,k);we=np.maximum(cv2.GaussianBlur((E&~G).astype(np.float32),(0,0),1),E&~G)[...,None];o=a*(1-we)+b*we;zo=cv2.GaussianBlur((cv2.dilate((E|G).astype(np.uint8),el(25))&~(E|G)).astype(np.float32),(0,0),1)[...,None];o=o*(1-zo)+np.minimum(o,np.minimum(a,b))*zo;return o,E&G,E,G 
def larga(D,v,k,sl=0):
    """correção de luz: média larga na linha, estreita na altura"""
    vf=v.astype(np.float32);N=0;Q=0
    if sl:
        mt=np.float32([[1,0,0],[-sl,1,sl*480]]);r=larga(cv2.warpAffine(D*vf[...,None],mt,(W,H))/np.maximum(cv2.warpAffine(vf,mt,(W,H)),1e-3)[...,None],cv2.warpAffine(vf,mt,(W,H)),k);return cv2.warpAffine(r,np.float32([[1,0,0],[sl,1,-sl*480]]),(W,H))
    for sx,p in((9,1.),(30,.05),(120,.002)):
        N=N+p*cv2.GaussianBlur(D*vf[...,None],(0,0),sigmaX=sx,sigmaY=.8);Q=Q+p*cv2.GaussianBlur(vf,(0,0),sigmaX=sx,sigmaY=.8)
    return N/np.maximum(Q,1e-5)[...,None]
def rapida(D,v):
    vf=v.astype(np.float32);N=0;Q=0;D=D*vf[...,None]
    for s,p in(((25,3),1.),((91,3),.05),((301,5),.003)):N=N+p*cv2.blur(D,s);Q=Q+p*cv2.blur(vf,s)
    return N/np.maximum(Q,1e-5)[...,None]
def ganho(m,w,v):
    vf=v.astype(np.float32);a=(m[...,:2].sum(-1)*vf);b=(w[...,:2].sum(-1)*vf);N=0;Q=0
    for s,p in(((41,9),1.),((121,15),.03),((301,25),.002)):N=N+p*cv2.blur(a,s);Q=Q+p*cv2.blur(b,s)
    return np.clip((N+3e-5)/(Q+3e-5),.3,3)[...,None]
@functools.lru_cache(None)
def luz(k):
    """luz fixa na tela (escurece nas bordas): fundo do quadro = desenho que anda x luz parada"""
    fn=f'{S}/luz{k}.npy'
    if os.path.exists(fn):return np.load(fn)
    a,b=CEN[k][0]+2,FIMREF[k];L=CEN[k][2][1];qm=(a+b)//2;I=[]
    for q in np.linspace(a,b,18).astype(int):
        c,Kr,_,_=comp(q,k);x=cv2.blur(c[...,:2].mean(-1),(9,9))+.01;v=(~Kr)&(cv2.erode(camadas(q,k),el(15))>0);x=np.where(v,x,np.nan).astype(np.float32);I.append((int(q),x))
    Y,X=np.mgrid[0:H,0:W].astype(np.float32);fx=lambda x,y:np.stack([(x/480-1)**p*(y/272-1)**r for p in range(6) for r in range(3) if p+r],-1)
    yy,xx=np.mgrid[4:H:8,4:W:8];AA=[];BB=[];LOG=[(q,np.log(x)) for q,x in I]
    for n,(q,x) in enumerate(LOG):
        for q2,x2 in LOG[n+2:]:
            z=cv2.warpAffine(x2,M(L,q-q2),(W,H),borderValue=np.nan);dv=(x-z)[4:H:8,4:W:8];ok=np.isfinite(dv);xs=xx[ok].astype(np.float32);ys=yy[ok].astype(np.float32);AA.append(fx(xs,ys)-fx(xs-L[1]*(q-q2),ys-L[2]*(q-q2)));BB.append(dv[ok])
    AA=np.concatenate(AA);BB=np.concatenate(BB);w=np.ones(len(BB),np.float32)
    for _ in range(12):
        c=np.linalg.solve((AA*w[:,None]).T@AA+np.eye(AA.shape[1])*1.,(AA*w[:,None]).T@BB);e=np.abs(BB-AA@c);w=1/np.maximum(e,.03)
    if __name__=='__main__':print('luz',k,'erro mediano antes',np.median(np.abs(BB)),'depois',np.median(e))
    F=np.exp(fx(X.ravel(),Y.ravel())@c).reshape(H,W).astype(np.float32);F/=np.median(F)
    F=np.clip(F,.05,5);np.save(fn,F);return F
def incl(D,v):
    """inclinação do feixe de luz neste quadro"""
    d=np.where(v,D.mean(-1),0).astype(np.float32);vf=v.astype(np.float32);best=(0,0)
    for s in np.arange(-.12,.121,.01):
        mt=np.float32([[1,0,0],[-s,1,s*480]]);a=cv2.warpAffine(d,mt,(W,H)).sum(1);n=cv2.warpAffine(vf,mt,(W,H)).sum(1);p=np.where(n>200,a/np.maximum(n,1),0);h=(p-cv2.blur(p[:,None],(1,15))[:,0]).max()
        if h>best[0]:best=(h,s)
    return best[1] if best[0]>.05 else 0
def prev(q,k,nr=22,sep=False,cheio=0):
    a,b,LS=CEN[k][:3];m,K,E,G=comp(q,k);b=FIMREF[k];rs=sorted((set(refs(min(q,b),a,b,n=nr,R=120))|set(range(a,a+16,3)))-{q});rs.sort(key=lambda r:abs(r-q));V=~K;o=[];i0=camadas(q,k) if sep else None
    yy,xx=np.where(cv2.dilate(K.astype(np.uint8),np.ones((41,161),np.uint8))>0) if sep or cheio==0 else np.where(np.ones((H,W),bool))
    C=[comp(r,k)[:2] for r in rs]
    cm={r:camadas(r,k) for r in rs} if sep else {}
    for nl,L in enumerate(LS):
        st=[]
        for r,(c,Kr) in zip(rs,C):
            if sep:Kr=Kr|(cv2.dilate((cm[r]!=nl).astype(np.uint8),el(9 if nl else 3))>0)
            if sep and nl:Kr=Kr|(cv2.dilate((c[...,2]>.06+.3*c[...,1]).astype(np.uint8),np.ones((19,9),np.uint8))>0)
            mt=M(L,q-r);w=cv2.warpAffine(c,mt,(W,H));v=cv2.warpAffine((~Kr).astype(np.float32),mt,(W,H));ok=v>=.99
            if sep:w=w*np.clip(luz(k)/np.maximum(cv2.warpAffine(luz(k),mt,(W,H),borderMode=cv2.BORDER_REPLICATE),.05),.2,5)[...,None] if nl else w+rapida(m-w,ok&V&(i0==nl))
            w[~ok]=np.nan;st.append(w[yy,xx])
        st=np.stack(st);val=~np.isnan(st[...,0])
        if sep:n_=np.cumsum(val,0);val&=n_<=(5 if nl else 9);st[~val]=np.nan
        nv=val.sum(0);so=np.sort(st,0);ix=np.arange(st.shape[1]);md=(so[np.maximum((nv-1)//2,0),ix]+so[np.maximum(nv//2-(nv==0),0),ix])/2   # NaN vai para o fim
        P=m.copy();bad=np.ones((H,W),bool);P[yy,xx]=np.where(np.isnan(md),0,md);bad[yy,xx]=nv<(3 if sep else 1);P[bad]=m[bad]
        if sep and nl:
            g=(~bad).astype(np.float32);P=np.where(bad[...,None],P,cv2.GaussianBlur(np.nan_to_num(P)*g[...,None],(0,0),sigmaX=4,sigmaY=.7)/np.maximum(cv2.GaussianBlur(g,(0,0),sigmaX=4,sigmaY=.7),1e-3)[...,None]).astype(np.float32)
        vv=V&~bad;D=m-P;c=larga(D,vv,k);e=np.abs(D-c).max(-1);o.append((P,c,bad,e,vv))
    return m,K,E,G,o
@functools.lru_cache(None)
def camada(k):
    """erro médio de cada camada no quadro f1, seguindo o personagem"""
    f=f'{S}/cam{k}.npy'
    if os.path.exists(f):return np.load(f)
    a,b,LS=CEN[k][:3];f1=CEN[k][4][1];Z=np.zeros((len(LS),H,W),np.float32);N=np.zeros_like(Z)
    for q in np.linspace(a+3,b-3,14).astype(int):
        *_,o=prev(q,k,12,cheio=1)
        for i,(P,c,bad,e,vv) in enumerate(o):
            mt=M(LS[0],f1-q);v=cv2.warpAffine(vv.astype(np.float32),mt,(W,H));Z[i]+=cv2.warpAffine(np.minimum(e,.3)*vv,mt,(W,H));N[i]+=v
    E=np.stack([cv2.GaussianBlur(z,(0,0),2)/np.maximum(cv2.GaussianBlur(n,(0,0),2),1e-3) for z,n in zip(Z,N)]);np.save(f,E);return E
POL={6:[(640,-60),(572,60),(563,130),(576,200),(596,215),(601,238),(585,270),(520,325),(455,385),(432,470),(430,700),(1100,700),(1100,330),(960,290),(880,270),(800,240),(752,225),(765,170),(795,110),(800,30),(760,-60)],
7:[(-10,-200),(370,-200),(378,110),(352,180),(335,245),(345,285),(380,305),(398,350),(412,400),(420,440),(440,480),(456,620),(458,800),(-10,800)]}
@functools.lru_cache(None)
def mapa(k):
    E=camada(k);i=np.argmin(np.stack([cv2.GaussianBlur(e,(0,0),3) for e in E]),0)
    v=np.stack([cv2.blur((i==n).astype(np.float32),(25,45)) for n in range(len(E))]);return np.argmax(v,0).astype(np.uint8)
def camadas(q,k):
    f1=CEN[k][4][1];mt=M(CEN[k][2][0],q-f1)
    if k==19:return cv2.warpAffine(mapa(k),mt,(W,H),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
    p=np.array(POL[k],np.float32);p=(p@mt[:,:2].T+mt[:,2]).round().astype(np.int32);c=np.zeros((H,W),np.uint8);cv2.fillPoly(c,[p],1)
    b=(cv2.dilate(c,el(27))>0)&(cv2.erode(c,el(27))==0);E=[cv2.warpAffine(cv2.GaussianBlur(e,(0,0),1.5),mt,(W,H),borderMode=cv2.BORDER_REPLICATE) for e in camada(k)]
    z=np.where(b,E[0]<E[1],c>0).astype(np.uint8);z=cv2.medianBlur(z*255,7);z=cv2.morphologyEx(cv2.morphologyEx(z,cv2.MORPH_CLOSE,el(25)),cv2.MORPH_OPEN,el(15))>0;return (~z).astype(np.uint8)
def limpa(q,k):
    if k not in DIL:return t5.limpa(q,k)
    m,K,E,G,o=prev(q,k,44 if k!=19 else 22,k!=19)
    if not K.any():return m,K,E|G
    i=camadas(q,k);V_=~K
    sl=0
    if k!=19:
        Pm=np.where((i==0)[...,None],o[0][0],o[1][0]);sl=incl(m-Pm,V_&~np.where(i==0,o[0][2],o[1][2]))
    F=0;T=0;bad=np.zeros((H,W),bool)
    for n,(P,c,bd,e,vv) in enumerate(o):
        w=cv2.GaussianBlur((i==n).astype(np.float32),(0,0),.8)[...,None];vn=vv&(i==n);c=larga(m-P,vn,k,sl) if vn.sum()>2000 else c;F=F+w*np.clip(P+c,0,1);bad|=bd&(i==n)
    al=np.maximum(cv2.GaussianBlur(K.astype(np.float32),(0,0),1.2),K)[...,None];r=m*(1-al)+F*al;N=(bad&K).astype(np.uint8)
    if N.any():r=cv2.inpaint((r*255+.5).astype(np.uint8),cv2.dilate(N,np.ones((3,3),np.uint8)),3,cv2.INPAINT_TELEA).astype(np.float32)/255
    return r,K,E|G
if __name__=='__main__':
    cv2.setNumThreads(3);R=[]
    for z in sys.argv[2:]:
        k,q=map(int,z.split(':'));o,K,T=limpa(q,k);n=f32(A,q);n[K]=n[K]*.4+np.array([0,0,.6]);r=np.concatenate([n,o],1);r=(r*255).astype(np.uint8);cv2.putText(r,z,(4,20),0,.6,(0,255,255),1);R.append(r)
        print(z,'sem referencia',int((K).sum()))
    cv2.imwrite(f'{S}/{sys.argv[1]}.png',np.concatenate(R))
