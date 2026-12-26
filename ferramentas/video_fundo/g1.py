# cenas sem movimento: 9, 12, 14 (letra branca) e 55, 8, 10 (letra com brilho azul)
import sys,os,functools,warnings;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tf import *
warnings.filterwarnings('ignore')
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n));f32=lambda X,q:X[q].astype(np.float32)/255
th=lambda x,n:x-cv2.morphologyEx(x,cv2.MORPH_OPEN,el(n))
CX={9:(0,180,W,345),12:(90,130,930,430),14:(90,130,930,430),55:(0,200,W,345),8:(150,160,810,365),10:(30,90,860,450)}
@functools.lru_cache(None)
def fixo(j):
    """texto da cena 12 fica parado enquanto a imagem troca três vezes: o que é sempre branco é letra"""
    return np.min([f32((A,J)[j],q).min(-1) for q in(1541,1543,1545,1556,1558,1572,1575,1577)],0)
def branco(q,k):
    a,b=f32(A,q),f32(J,q);m=np.minimum(a,b);x0,y0,x1,y1=CX[k];z=np.zeros((H,W),bool);z[y0:y1,x0:x1]=1;w=m.min(-1)
    if k==14 and q<1696:      # clarão: a posição das letras vem do quadro já escuro
        c=branco(1700,14)[0];n=~z;P=np.zeros_like(m)      # curva de exposição medida fora do texto
        lua=((np.hypot(np.arange(W)[None]-480,np.arange(H)[:,None]-268)<150)&(~cv2.dilate((np.abs(a-b).max(-1)>.1).astype(np.uint8),el(9)).astype(bool)))
        for i in range(3):
            X=np.r_[c[...,i][n][::3],c[...,i][lua]];Y=np.r_[m[...,i][n][::3],m[...,i][lua]];bi=np.clip((X*40).astype(int),0,39);xs=[];ys=[]
            for u in range(40):
                g=bi==u
                if g.sum()>40:xs.append(float(X[g].mean()));ys.append(float(np.median(Y[g])))
            ys=np.maximum.accumulate(ys);P[...,i]=np.interp(c[...,i],xs,ys)
        lo=cv2.GaussianBlur(np.where(z,0,1).astype(np.float32),(0,0),25);est=th(c.max(-1),17)>.10
        K=((m-P).max(-1)>.13)&z&~est;K|=(m.min(-1)>P.min(-1)+.25)&z;K=cv2.morphologyEx(K.astype(np.uint8),cv2.MORPH_OPEN,el(3));K=cv2.dilate(K,el(9));s=np.maximum(cv2.GaussianBlur(K.astype(np.float32),(0,0),1.5),K)[...,None];return m*(1-s)+P*s,K>0
    if k==12:
        F=[(fixo(j)>.6)|(th(f32((A,J)[j],q).min(-1),45)>.3)&(f32((A,J)[j],q).min(-1)>.8) for j in(0,1)];t=F[0]&F[1]&(w>.45)
    else:
        t=(th(w,31)>.22)&(w>.4);d=cv2.dilate((np.abs(a-b).max(-1)>.25).astype(np.uint8),el(15))>0;t&=d
        if k==14:
            n,L,s,_=cv2.connectedComponentsWithStats(t.astype(np.uint8));c=np.abs(a-b).max(-1)>.3;c=cv2.dilate(c.astype(np.uint8),el(5))>0
            for i in range(1,n):
                if not c[L==i].any():t[L==i]=0
        else:
            u=t.astype(np.uint8);lz=cv2.morphologyEx(u,cv2.MORPH_OPEN,np.ones((1,41),np.uint8));t&=~((cv2.dilate(lz,np.ones((5,3),np.uint8))>0)&(cv2.morphologyEx(u,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))==0))
    K=cv2.dilate((t&z).astype(np.uint8),el(7));return cv2.inpaint((m*255+.5).astype(np.uint8),K,3,cv2.INPAINT_TELEA).astype(np.float32)/255,K>0
def brilho(q,k):
    """tira o miolo branco das letras; o brilho em volta fica, porque a frase nova brilha na mesma linha"""
    a,b=f32(A,q),f32(J,q);m=np.minimum(a,b);x0,y0,x1,y1=CX[k];z=np.zeros((H,W),np.uint8);z[y0:y1,x0:x1]=1
    if k==8:m=np.minimum(m,m[:,::-1])      # relógio e caveira são simétricos: o lado sem letra completa o outro
    R=m[...,2];az=np.minimum(m[...,0],m[...,1])-R;perto=cv2.dilate(((az>.28)&(z>0)).astype(np.uint8),el(9))>0
    core=(th(R,{55:13,8:15,10:21}[k])>.07)&perto&(z>0)
    if k==55:e=1+(q-635)*.00066;core[:,int(480-172*e):int(480+136*e)]=0
    if k==8:core[266:278]=0
    Kc=cv2.dilate(core.astype(np.uint8),el(5));o=cv2.inpaint((m*255+.5).astype(np.uint8),Kc,4,cv2.INPAINT_TELEA).astype(np.float32)/255
    s=cv2.GaussianBlur(cv2.dilate(Kc,el(9)).astype(np.float32),(0,0),2.5)[...,None]*{55:1,8:.8,10:.8}[k]
    o=o*(1-s)+cv2.GaussianBlur(o,(0,0),4)*s
    if k in(55,8):      # sobre o rosto claro e a caveira: apaga só o que é mais claro que a volta
        u=(o*255+.5).astype(np.uint8);n=cv2.medianBlur(u,31).astype(np.float32)/255;w=np.zeros((H,W),np.float32)
        if k==55:w[238:312,392:588]=1
        else:w[180:262]=1;w[286:360]=1;w*=((R>.25)&(m[...,1]<R+.25)).astype(np.float32) if 0 else cv2.dilate(((np.minimum(m[...,0],R)>.55)&(z>0)).astype(np.uint8),el(9))
        w=cv2.GaussianBlur(w,(0,0),2)[...,None];o=o*(1-w)+np.minimum(o,n+.01)*w
    if k in(8,10):
        e=cv2.GaussianBlur(np.maximum(np.minimum(o[...,0],o[...,1])-o[...,2]-.14,0),(0,0),2)[...,None]*z[...,None];o[...,:2]=np.maximum(o[...,:2]-e*(.9 if k==10 else .55),0)
    return o,Kc>0
fundo=lambda q,k:(branco if k in(9,12,14) else brilho)(q,k)
if __name__=='__main__':
    cv2.setNumThreads(3);R=[]
    for z in sys.argv[2:]:
        k,q=map(int,z.split(':'));o,K=fundo(q,k);r=(np.clip(o,0,1)*255).astype(np.uint8);cv2.putText(r,z,(4,20),0,.6,(0,255,255),1);R.append(r)
    if len(R)%2:R.append(R[0]*0)
    cv2.imwrite(f'{S}/{sys.argv[1]}.png',np.concatenate([np.concatenate(R[i:i+2],1) for i in range(0,len(R),2)]))
