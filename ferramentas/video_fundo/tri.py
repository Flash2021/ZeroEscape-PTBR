import sys,os;sys.path.insert(0,'ferramentas');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vlr_video as v;from tf import *
R=[]
for q in map(int,sys.argv[2:]):
    a=A[q].astype(np.float32)/255;b=J[q+min(0,d(q))].astype(np.float32)/255;o=v.quadro(q,a,b);r=np.concatenate([cv2.resize(x,(640,363),interpolation=cv2.INTER_AREA) for x in(a,b,o)],1);r=(np.clip(r,0,1)*255).astype(np.uint8);cv2.putText(r,str(q),(4,20),0,.6,(0,255,255),1);R.append(r)
cv2.imwrite(f'{S}/{sys.argv[1]}.png',np.concatenate(R))
