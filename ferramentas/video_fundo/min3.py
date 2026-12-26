# contato: EN em cima, PT embaixo, 6 por linha
import sys,os;sys.path[:0]=['ferramentas',os.environ['S']+'/zv']
import vlr_video as v,numpy as np,cv2
from tf import A,J,S
cv2.setNumThreads(2);R=[]
for q in map(int,sys.argv[2:]):
    a=A[q].astype(np.float32)/255;b=J[q].astype(np.float32)/255;o=(np.clip(v.quadro(q,a,b),0,1)*255).astype(np.uint8);x=np.concatenate([cv2.resize(z,(384,218),interpolation=cv2.INTER_AREA) for z in(A[q],o)]);cv2.putText(x,str(q),(4,16),0,.5,(0,255,255),1);R.append(x)
while len(R)%5:R.append(R[0]*0)
cv2.imwrite(f'{S}/{sys.argv[1]}.png',np.concatenate([np.concatenate(R[i:i+5],1) for i in range(0,len(R),5)]))
