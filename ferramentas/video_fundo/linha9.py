import cv2,os,sys,numpy as np
S=os.environ['S']+'/zv';sys.path.insert(0,S)
from tf import A,J
os.makedirs(S+'/orig9',exist_ok=True);D='saida/video_fundo/';r=[]
for q in range(1002,1040):
    f=f'{S}/orig9/{q}.png'
    if not os.path.exists(f):cv2.imwrite(f,cv2.imread(D+f'{q}.png'))
    o=cv2.imread(f).astype(np.float32);m=np.minimum(A[q],J[q]).astype(np.float32)
    k=((m[...,0]-m[...,2]>95)&(m[...,0]>170)).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((2,9),np.uint8));k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,15),np.uint8));k[:60]=0;k[480:]=0
    w=cv2.GaussianBlur(cv2.dilate(k,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),1.2)[...,None];o=o*(1-w)+m*w
    # risco claro do meio (y~272): atrás das letras vale o que os dois vídeos mostram, limitado ao tom do risco
    if q>=1009:
        z=np.zeros(k.shape,np.float32);z[266:279,300:]=1;z=cv2.GaussianBlur(z,(0,0),1)[...,None];n=cv2.dilate(np.array(o,np.float32),np.ones((1,31)));cap=np.minimum(n,np.array([190,195,180],np.float32));o=o*(1-z)+np.maximum(o,np.minimum(m,cap))*z
    o=(o+.5).astype(np.uint8);cv2.imwrite(D+f'{q}.png',o)
    if q in(1006,1009,1012,1018,1028,1036):r.append(np.concatenate([x[240:350,300:960] for x in(A[q],o)],1))
cv2.imwrite(S+'/o1.png',np.concatenate(r))
