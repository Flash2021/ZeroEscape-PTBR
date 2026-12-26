import cv2,os,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
Z=os.environ['S']+'/zv';D='saida/video_fundo/';cv2.setNumThreads(1);os.makedirs(Z+'/pico2',exist_ok=True)
C=[(690,758,8,(0,80,800,400),22),(779,856,8,(180,280,960,544),22),(1698,1759,20,(100,100,900,440),18),(1771,1836,10,(0,300,900,544),11),(1865,1928,10,(200,20,960,270),11),(1953,2023,10,(140,300,960,530),11),(2038,2066,10,(30,30,620,215),11)]
def cena(c):
    a,b,n_,(x0,y0,x1,y1),th=c;I={q:cv2.imread(D+f'{q}.png') for q in range(a,b+1)};R=[]
    for q in I:
        m=np.median(np.stack([I[x] for x in sorted((x for x in I if x!=q),key=lambda x:abs(x-q))[:n_]]),0).astype(np.uint8);d=(I[q].astype(int)-m).min(-1);t=(d>th).astype(np.uint8);z=np.zeros_like(t);z[y0:y1,x0:x1]=1;t&=z
        if th==11:
            f=np.maximum(I[q][...,0].astype(int)-I[q][...,2],m[...,0].astype(int)-m[...,2])>120;t[cv2.dilate(f.astype(np.uint8),np.ones((9,9),np.uint8))>0]=0
        k=cv2.morphologyEx(t,cv2.MORPH_OPEN,np.ones((7,4) if th==11 else (9,5),np.uint8));N,L,s,_=cv2.connectedComponentsWithStats(k);P=np.zeros_like(k);u=0
        for i in range(1,N):
            if s[i,2]<70 and s[i,3]>=9 and s[i,4]>45:P[L==i]=1;u+=1
        if u:w=cv2.GaussianBlur(cv2.dilate(P,np.ones((21,21),np.uint8)).astype(np.float32),(0,0),2)[...,None]*cv2.dilate((t|(d>th/2)).astype(np.uint8),np.ones((5,5),np.uint8))[...,None];w=cv2.GaussianBlur(w,(0,0),1)[...,None];R.append((q,(I[q]*(1-w)+m*w+.5).astype(np.uint8)))
    X=[]
    for q,o in R:
        cv2.imwrite(f'{Z}/pico2/{q}.png',I[q]);cv2.imwrite(D+f'{q}.png',o)
    for q,o in R[2::max(1,len(R)//3)][:3]:
        X.append(np.concatenate([cv2.resize(v[y0:y1,x0:x1],(420,150),interpolation=cv2.INTER_AREA) for v in(I[q],o)],1));cv2.putText(X[-1],str(q),(3,14),0,.5,(0,255,255),1)
    while len(X)<3:X.append(np.zeros((150,840,3),np.uint8))
    return [q for q,_ in R],np.concatenate(X)
with T(7) as t:G=list(t.map(cena,C))
print([len(g) for g,_ in G],G[0][0],G[1][0],G[2][0])
P=[x for _,x in G]+[G[0][1]*0];cv2.imwrite(Z+'/o1.png',np.concatenate([np.concatenate(P[:4]),np.concatenate(P[4:])],1))
