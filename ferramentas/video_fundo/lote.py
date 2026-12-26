import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import t6;from t6 import *
cv2.setNumThreads(1);k,i,n=map(int,sys.argv[1:4]);a,b=(CEN[k][0],FIMREF.get(k,CEN[k][1]))
qs=list(range(a,b+1+(2 if k==19 else 0)));m=len(qs);qs=qs[m*i//n:m*(i+1)//n]
for q in qs:
    if not os.path.exists(f'saida/video_fundo/{q}.png'):cv2.imwrite(f'saida/video_fundo/{q}.png',(np.clip(limpa(q,k)[0],0,1)*255+.5).astype(np.uint8))
