import sys,os,warnings;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import t2
from t2 import *
CEN[18]=CEN[18][:4]+((2058,2068),)+CEN[18][5:]
for k_,v_ in((6,-2.45),(7,2.5)):CEN[k_]=CEN[k_][:2]+([CEN[k_][2][0],(1,v_,0)],)+CEN[k_][3:]
@functools.lru_cache(None)
def texto(k):
    T=t2.texto(k)
    if k not in(6,7,19):return T
    z=np.load(f'{S}/enc{k}.npz');o=[]
    for j in(0,1):
        Z=(z[f'Z{j}']>.35).astype(np.uint8);o.append(cv2.dilate(Z,el(5)) if k==19 else cv2.dilate(Z,el(3))|(T[j]&cv2.dilate(Z,el(17 if j else 9))))
    return o
def cursor(w,k):
    if k not in(6,7,19):return np.zeros((H,W),np.uint8)
    O=lambda h,l:cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((h,l)))
    g=O(61,25);h=np.maximum(O(25,88),O(170,25));c=((g>.72)&(g-h>.1)).astype(np.uint8)
    n,L,s,_=cv2.connectedComponentsWithStats(c)
    for i in range(1,n):
        if s[i,2]<20 or s[i,3]<50 or s[i,4]<.7*s[i,2]*s[i,3]:c[L==i]=0
    x0,y0,x1,y1=CEN[k][3];z=np.zeros_like(c);z[y0:y1,x0:x1]=1;return cv2.dilate(c,np.ones((13,17),np.uint8))&z
def mascara(X,q,k,j,dt):
    w=f32(X,q).min(-1);t=cv2.warpAffine(texto(k)[j],M(CEN[k][5],dt-CEN[k][4][1]),(W,H),flags=cv2.INTER_NEAREST);t=cv2.dilate(t,el(3))&(cv2.blur(w,(3,3))>.5).astype(np.uint8);return cv2.dilate(t|cursor(w,k),el(11))>0
@functools.lru_cache(70)
def comp(q,k):
    a=f32(A,q);jq=q+min(0,d(q));b=f32(J,jq);E=mascara(A,q,k,0,q);G=mascara(J,jq,k,1,q)
    we=np.maximum(cv2.GaussianBlur((E&~G).astype(np.float32),(0,0),1),E&~G)[...,None];o=a*(1-we)+b*we;zo=cv2.GaussianBlur((cv2.dilate((E|G).astype(np.uint8),el(25))&~(E|G)).astype(np.float32),(0,0),1)[...,None];o=o*(1-zo)+np.minimum(o,np.minimum(a,b))*zo;return o,E&G,E,G
def limpa(q,k):
    a,b,LS,_,_,_,_=CEN[k];m,K,E,G=comp(q,k);rs=refs(q,a,b,n=18,R=120 if k in(6,7,19) else 60);rs=sorted(set(rs)|(set(range(a,a+16,3))-{q} if k in(6,7) else set()));Fs=[];Es=[];V=~K;Vf=V.astype(np.float32);Bd=[]
    if not K.any():return m,K,E|G
    yy,xx=np.where(cv2.dilate(K.astype(np.uint8),np.ones((31,81),np.uint8))>0)
    for L in LS:
        st=[]
        for r in rs:
            c,Kr,_,_=comp(r,k);mt=M(L,q-r);w=cv2.warpAffine(c,mt,(W,H));v=cv2.warpAffine((~Kr).astype(np.float32),mt,(W,H));w[v<.99]=np.nan;st.append(w[yy,xx])
        P=np.full((H,W,3),np.nan,np.float32);P[yy,xx]=np.nanmedian(np.stack(st),0);bad=np.isnan(P).any(-1);P[bad]=m[bad]
        vv=V&~bad;C=linhas(m-P,vv);C=C if k in(15,16,17,18) else cv2.blur(C,(1,3));C[bad]=0;vf=vv.astype(np.float32);Dm=(m-P)*vf[...,None];e=np.abs(m-P-cv2.blur(Dm,(31,3))/np.maximum(cv2.blur(vf,(31,3)),1e-3)[...,None]).max(-1)*vf
        Es.append(cv2.GaussianBlur(e,(0,0),6)/np.maximum(cv2.GaussianBlur(vf,(0,0),6),1e-3));Fs.append(np.clip(P+C,0,1));Bd.append(bad)
    i=np.argmin(Es,0);F=np.take_along_axis(np.stack(Fs),i[None,...,None],0)[0];al=np.maximum(cv2.GaussianBlur(K.astype(np.float32),(0,0),1),K)[...,None];o=m*(1-al)+F*al
    N=(np.take_along_axis(np.stack(Bd),i[None],0)[0]&K).astype(np.uint8)
    if N.any():o=cv2.inpaint((o*255+.5).astype(np.uint8),cv2.dilate(N,np.ones((3,3),np.uint8)),3,cv2.INPAINT_TELEA).astype(np.float32)/255
    return o,K,E|G
if __name__=='__main__':
    cv2.setNumThreads(3);R=[]
    for z in sys.argv[2:]:
        k,q=map(int,z.split(':'));o,K,T=limpa(q,k);n=f32(A,q);n[K]=n[K]*.4+np.array([0,0,.6]);r=np.concatenate([n,o],1);r=(r*255).astype(np.uint8);cv2.putText(r,z,(4,20),0,.6,(0,255,255),1);R.append(r)
    cv2.imwrite(f'{S}/{sys.argv[1]}.png',np.concatenate(R))
