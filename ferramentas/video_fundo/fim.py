# finais de cena desfocados: último quadro limpo, com o mesmo desfoque e a mesma luz do original
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g1 import *
from t2 import CEN
FIM={6:(761,767),7:(855,859),15:(1838,1849),16:(1930,1939),17:(2025,2029),18:(2068,2074)}
CXF={6:(0,80,800,420),7:(180,260,W,H),15:(0,300,900,H),16:(100,20,W,270),17:(40,300,W,520),18:(30,30,620,210)}
def fim(q,k):
    q0,q1=FIM[k];c=cv2.imread(f'saida/video_fundo/{q0}.png').astype(np.float32)/255;a,b=f32(A,q),f32(J,q);m=np.minimum(a,b);x0,y0,x1,y1=CXF[k];z=np.zeros((H,W),np.float32);z[y0:y1,x0:x1]=1;v=z<.5
    L=CEN[k][2][0];c=cv2.warpAffine(c,M(L,q-q0),(W,H),borderMode=cv2.BORDER_REPLICATE);best=None
    for s in(0,.6,1,1.5,2,3,4,5.5,7,9,12,16,20):
        p=cv2.GaussianBlur(c,(0,0),s) if s else c;P=np.zeros_like(p);
        for i in range(3):
            X=np.stack([p[...,i][v],np.ones(v.sum(),np.float32)],1)[::7];w=np.linalg.lstsq(X,m[...,i][v][::7],rcond=None)[0];P[...,i]=p[...,i]*w[0]+w[1]
        e=float(np.abs(P-m)[v].mean())
        if best is None or e<best[0]:best=(e,s,P)
    # onde os dois vídeos concordam e não há letra, fica o original
    e,s,P=best;d=cv2.dilate((np.abs(a-b).max(-1)>.04).astype(np.uint8),el(31 if k==18 else 61)).astype(np.float32)*z;d=cv2.GaussianBlur(d,(0,0),6 if k==18 else 12)[...,None];return np.clip(m*(1-d)+np.minimum(P,m+.02)*d,0,1),e,s
if __name__=='__main__':
    k=int(sys.argv[1])
    for q in range(FIM[k][0]+1,FIM[k][1]):
        o,e,s=fim(q,k);print(k,q,'erro',round(e*255,1),'desfoque',s);cv2.imwrite(f'saida/video_fundo/{q}.png',(o*255+.5).astype(np.uint8))
