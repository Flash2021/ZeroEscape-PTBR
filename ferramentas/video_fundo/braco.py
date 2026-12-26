# cena 7: a beira do braço só aparece limpa no quadro japonês 778; leva esse pedaço para os outros quadros
import sys,os;Z=os.environ['S']+'/zv';sys.path.insert(0,Z)
import cv2,numpy as np
from t6 import *
os.makedirs(Z+'/orig7',exist_ok=True);D='saida/video_fundo/'
X0,X1,Y0,Y1=385,462,292,388;src=f32(J,778);L=CEN[7][2][0]
arm=np.zeros((H,W),np.uint8);r=(src[...,2]>.35).astype(np.uint8);arm[Y0:Y1,X0:X1]=r[Y0:Y1,X0:X1];n,la,s,_=cv2.connectedComponentsWithStats(arm);arm=(la==1+np.argmax(s[1:,4])).astype(np.uint8);arm=cv2.morphologyEx(arm,cv2.MORPH_CLOSE,np.ones((5,5)))
def faz(q):
    f=f'{Z}/orig7/{q}.png'
    if not os.path.exists(f):cv2.imwrite(f,cv2.imread(D+f'{q}.png'))
    m=cv2.imread(f).astype(np.float32)/255;mt=M(L,q-778);p=cv2.warpAffine(src,mt,(W,H));a=cv2.warpAffine(arm*1.,mt,(W,H)).astype(np.float32);o=m.copy();A_=a>.5;ys=np.where(A_.any(1))[0];g=np.ones((H,1,3),np.float32)
    for y in ys:g[y,0]=np.median(m[y][A_[y]],0)/np.maximum(np.median(p[y][A_[y]],0),.05)
    g[...,:2]=np.maximum(g[...,:2],g[...,2:]*.97)
    g[ys]=cv2.blur(cv2.medianBlur(g[ys].reshape(-1,1,3),5).reshape(-1,1,3),(1,3)).reshape(-1,1,3);p=np.clip(p*g,0,1)
    for y in list(ys[2:])+[ys[-1]+n for n in range(1,9)]:      # fundo atrás da beira do braço: cor do fundo logo à direita
        e=np.where(A_[y])[0].max() if y<=ys[-1] else e+1;x=e+45;c=m[y-1:y+2,x:x+8].mean((0,1));k=np.linspace(0,1,45)[:,None];w=np.clip((1-k)*(4 if q<783 else 1.8),0,1);o[y,e+1:e+46]=c*w+m[y,e+1:e+46]*(1-w)
    d=cv2.dilate(cv2.warpAffine(arm,mt,(W,H),flags=cv2.INTER_NEAREST),np.ones((1,5),np.uint8)).astype(np.float32);d[:,:int(X0+mt[0,2])]=0;d=cv2.GaussianBlur(d,(0,0),.8);d[:ys[0]+3]=0;d[ys[-1]-2:]=0;d=cv2.blur(d,(1,5))[...,None]
    return o*(1-d)+p*d
if __name__=='__main__':
    V=[777,780,784,789,795,800,810,820,835,850];r=[]
    for q in range(777,859):
        n=(np.clip(faz(q),0,1)*255+.5).astype(np.uint8);cv2.imwrite(D+f'{q}.png',n)
        if q in V:r.append(np.concatenate([x[280:410,340:660] for x in(J[q],cv2.imread(f'{Z}/orig7/{q}.png'),n)],1));cv2.putText(r[-1],str(q),(3,14),0,.5,(0,0,255),1)
    cv2.imwrite(Z+'/o1.png',np.concatenate([np.concatenate(r[:5]),np.concatenate(r[5:])],1))
