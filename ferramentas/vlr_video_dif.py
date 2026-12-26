"""compara os vídeos de abertura EN e JP quadro a quadro: python vlr_video_dif.py <início> <fim>"""
import sys,cv2,numpy as np
a,b=int(sys.argv[1]),int(sys.argv[2]);C=[cv2.VideoCapture(f'extraido/video/{l}.avi') for l in('en_us','jp')]
for c in C:
    for _ in range(a):c.grab()
o=[]
for i in range(a,b):
    f=[c.read()[1] for c in C];d=cv2.absdiff(*f).max(-1);m=cv2.boxFilter((d>40).astype(np.float32),-1,(9,9))>.25;ys,xs=np.where(m)
    o.append((i,int(m.sum()),*( (xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else (0,0,0,0))))
np.save(f'saida/vlr_f/dif_{a:05d}.npy',np.array(o))
