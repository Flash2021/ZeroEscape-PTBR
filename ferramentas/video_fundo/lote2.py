import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g1 import *
cv2.setNumThreads(1);k,a,b=map(int,sys.argv[1:4]);R=set(range(1546,1552))|set(range(1562,1566))|set(range(1527,1531))
for q in range(a,b):
    if k==12 and q in R:continue
    cv2.imwrite(f'saida/video_fundo/{q}.png',(np.clip(fundo(q,k)[0],0,1)*255+.5).astype(np.uint8))
