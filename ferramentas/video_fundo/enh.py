import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from t2 import *
sys.path.insert(0,'ferramentas');from vlr_video_mov import molde,YG
k=int(sys.argv[1]);B=104
# texto: (x esq, topo, base, x dir, topo, base) no quadro f1
L={19:((('So, what\'s it going to be?',(84,238,293,877,238,293)),),(('さあ、どうする……',(177,237,307,785,237,307)),)),6:((('Where is',(62,143,237,525,122,222)),('this place...?',(30,253,345,745,245,362))),(('どこなんだ、',(62,140,235,532,120,222)),('ここは……？',(110,258,348,652,250,364)))),
7:((('Why did',(330,309,404,738,304,382)),('I know that...',(243,426,523,870,397,475))),(('わからないが……',(150,311,406,850,303,377)),('知ってるんだ……',(215,431,526,890,386,460))))}[k]
o={};R=[]
for j,X in((0,A),(1,J)):
    f1=CEN[k][4][1];G=cv2.GaussianBlur(texto(k)[j].astype(np.float32),(0,0),2);im=X[f1].copy();Z=np.zeros((H,W),np.float32)
    for n,(t,(x0,t0,b0,x1,t1,b1)) in enumerate(L[j]):
        T=molde(t,YG);ys,xs=np.where(T>.4);xa,xb=xs.min(),xs.max()
        if j==0:c=np.where((T>.4)[:B+2].any(1))[0].min();yt,yb=c,B
        else:g=T[:,xa:xa+62]>.4;yy=np.where(g.any(1))[0];yt,yb=yy.min(),yy.max()
        M0=cv2.getPerspectiveTransform(np.float32([[xa,yt],[xa,yb],[xb,yt],[xb,yb]]),np.float32([[x0,t0],[x0,b0],[x1,t1],[x1,b1]]));m=M0.astype(np.float32)
        w=cv2.dilate((cv2.warpPerspective(T,M0,(W,H))>.3).astype(np.uint8),np.ones((41,41),np.uint8)).astype(np.float32);g=G*w;c=0
        for s,it in((13,80),(7,80),(3,60)):
            try:c,m=cv2.findTransformECC(T,g,m,cv2.MOTION_HOMOGRAPHY,(3,it,1e-6),None,s)
            except cv2.error as e:print('falhou',t,s);break
        print(k,t,round(float(c),3));z=cv2.warpPerspective(T,m,(W,H));o[f'M{j}_{n}']=m;o[f'L{j}_{n}']=z;Z=np.maximum(Z,z)
    o[f'Z{j}']=Z;c=cv2.findContours((Z>.5).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0];cv2.drawContours(im,c,-1,(0,0,255),1);R.append(im)
np.savez(f'{S}/enc{k}.npz',**o);cv2.imwrite(f'{S}/enc{k}.png',np.concatenate(R,1))
