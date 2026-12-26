import cv2,os,sys,numpy as np
S=os.environ['S']+'/zv';sys.path[:0]=[S,'ferramentas']
from tf import A
from vlr_video import CENAS
c=cv2.VideoCapture('saida/video_novo/abertura.avi');n=0;V={};R=[]
qs=[30,150,265,425,470,575,612,640,712,727,740,764,789,796,803,812,830,930,1012,1035,1248,1270,1300,1400,1513,1529,1548,1590,1690,1706,1759,1790,1812,1881,1900,1960,1984,2049,2350,2460,2488,2685]
while 1:
    ok,x=c.read()
    if not ok:break
    q=max(0,n-2);n+=1
    if q>=len(A):print('sobra',q);continue
    if not any(a<=q<b for a,b in CENAS) and q%3==0:
        d=float(np.abs(x[::4,::4].astype(int)-A[q][::4,::4]).mean())
        if d>4:R.append((q,round(d,1)))
    if q in qs:
        y=np.concatenate([cv2.resize(z,(320,181),interpolation=cv2.INTER_AREA) for z in(A[q],x)]);cv2.putText(y,str(q),(3,14),0,.5,(0,255,255),1);V[q]=y
print('quadros',n,'fora das cenas com diferença:',R)
L=[V[q] for q in qs];cv2.imwrite(S+'/o1.png',np.concatenate([np.concatenate(L[i:i+6],1) for i in range(0,42,6)]))
