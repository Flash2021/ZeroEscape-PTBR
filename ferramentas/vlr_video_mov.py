"""Mede posição, tamanho e inclinação de cada frase inglesa do vídeo de abertura, quadro a quadro -> saida/vlr_f/mov_<cena>.npz"""
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
YG=('C:/Windows/Fonts/YuGothB.ttc',0);MG=('C:/Windows/Fonts/msgothic.ttc',0);TAM=64;MA=40
def molde(txt,f=YG):
    """texto branco em TAM px, linha de base em y=MA+TAM, começo da tinta em x=MA"""
    t=ImageFont.truetype(f[0],TAM,index=f[1]);b=t.getbbox(txt,anchor='ls');im=Image.new('L',(b[2]-b[0]+2*MA,TAM+2*MA));ImageDraw.Draw(im).text((MA-b[0],MA+TAM),txt,font=t,fill=255,anchor='ls');return np.asarray(im,np.float32)/255
# cena: (início, fim, quadro de referência, fonte, [(texto, caixa aproximada da tinta x0,y0,x1,y1)])
C={1:(40,108,88,YG,[('Why do people...',(228,240,732,310))]),2:(172,238,220,YG,[('...betray each other?',(190,240,770,310))]),3:(322,366,352,YG,[("If you can't trust anyone...",(88,240,870,310))]),
4:(456,524,506,YG,[('...then everyone should DIE.',(50,240,916,300))]),5:(585,604,600,MG,[('Welcome to my kingdom!',(45,240,912,315))]),55:(636,672,655,MG,[('Welcome to my kingdom!',(28,240,935,315))]),
6:(700,764,755,YG,[('Where is',(60,120,525,235)),('this place...?',(35,235,745,370))]),7:(790,868,858,YG,[('Why did',(330,310,742,420)),('I know that...',(240,400,875,500))]),
8:(940,985,975,MG,[('Nonary Game:',(270,185,670,250)),('Ambidex Edition',(245,275,715,345))]),9:(1010,1048,1034,YG,[("So it's a game of betrayal, then?",(68,205,920,320))]),
10:(1262,1312,1276,MG,[('Remember you will die',(44,120,915,210)),('if the nineth lion',(44,230,790,320)),('ate the sun',(44,335,500,420))]),
12:(1515,1558,1542,YG,[("We're partners.",(125,135,702,215)),('That means',(125,230,502,300)),('we share a destiny.',(125,325,845,400))]),
14:(1695,1754,1738,YG,[('Choices you make',(135,130,825,220)),('in the future',(135,232,605,300)),('influence the past',(135,328,815,410))]),
15:(1800,1840,1826,YG,[('You...you promised...',(40,380,780,480))]),16:(1885,1932,1914,YG,[("I can't trust anyone now.",(170,50,930,180)),('Never again...',(190,115,620,210))]),
17:(1985,2026,2010,YG,[('Thank you, Sigma.',(155,350,745,460))]),18:(2055,2084,2068,YG,[('Grandpa...',(95,70,480,160))]),
19:(2376,2478,2420,YG,[("So, what's it going to be?",(35,230,825,320))]),20:(2560,2650,2620,YG,[('Will you choose to ally?',(145,190,815,260)),('...Or to betray?',(145,285,580,350))])}
def ecc(T,G,M,it=60,s=5):
    try:
        c,M=cv2.findTransformECC(T,G,M.astype(np.float32),cv2.MOTION_AFFINE,(3,it,1e-5),None,s);return c,M
    except cv2.error:return 0,M
def mede(k):
    a,b,ref,fo,L=C[k];cap=cv2.VideoCapture('extraido/video/en_us.avi');[cap.grab() for _ in range(a)];G=[]
    for i in range(a,b):f=cap.read()[1].min(-1).astype(np.float32)/255;G.append(np.clip((f-.35)*1.6,0,1))
    o={}
    for n,(t,(x0,y0,x1,y1)) in enumerate(L):
        T=molde(t,fo);ys,xs=np.where(T>.4);sx=(x1-x0)/(xs.max()-xs.min());sy=(y1-y0)/(ys.max()-ys.min());best=(0,None)
        # começo: caixa aproximada, com e sem inclinação
        for g in(-.13,-.08,0,.08,.13):
            sy_=min(sy,sx*1.35) if g==0 else sx*1.1;cy=(y0+y1)/2-(ys.min()+ys.max())/2*sy_-g*(x1-x0)/2;M=np.array([[sx,0,x0-xs.min()*sx],[g*sx,sy_,cy-g*sx*xs.min()]],np.float32)
            c,m=ecc(T,G[ref-a],M,80,15);c,m=ecc(T,G[ref-a],m,80,5)
            if c>best[0]:best=(c,m)
        R={ref:best}
        for rg in(range(ref+1,b),range(ref-1,a-1,-1)):
            m=best[1]
            if m is None:break
            for i in rg:
                c,q=ecc(T,G[i-a],m,25);R[i]=(c,q)
                if c>.5:m=q
        fr=sorted(R);o[f'c{n}']=np.array([R[i][0] for i in fr]);o[f'm{n}']=np.array([R[i][1] if R[i][1] is not None else np.zeros((2,3)) for i in fr]);o[f'f{n}']=np.array(fr)
        for i in(fr[0],ref,fr[-1]):
            q=R[i];print(k,t[:14],i,round(float(q[0]),2),np.round(q[1],3).tolist() if q[1] is not None else '')
    np.savez(f'saida/vlr_f/mov_{k}.npz',**o)
if __name__=='__main__':
    cv2.setNumThreads(2)
    for k in sys.argv[1:]:mede(int(k))
