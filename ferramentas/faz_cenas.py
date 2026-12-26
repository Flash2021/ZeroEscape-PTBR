import sys
sys.path.insert(0,'ferramentas');from cenas import *
Q=set(map(int,sys.argv[1:]));ir=lambda i:not Q or i in Q
# bilhete amassado
if ir(51612):
    A=rgb(51612);m=tinta(A,[(270,85),(480,110),(705,55),(745,225),(745,290),(520,372),(290,385)],14,med=45,cresce=5);B=apaga(A,m,4);F=np.zeros(A.shape[:2],np.float32)
    for tx,p0,p1,u in [('A verdade se foi,',(276,122),(476,152),(-4,-38)),('a verdade se foi,',(499,147),(700,90),(4,-36)),('e a verdade',(288,198),(462,216),(0,-34)),('se foi.',(504,212),(585,192),(4,-32)),('Ah, agora a verdade',(293,287),(494,286),(2,-37)),('dorme na escuridão',(513,281),(735,212),(3,-36)),('da mão',(345,360),(455,354),(1,-31)),('sinistra.',(537,340),(660,304),(3,-31))]:
        F=np.maximum(F,mascara(F.shape,tx,L+'ShadowsIntoLight.ttf',p0,p1,u,negrito=2))
    grava(51612,pinta_em(B,F,(112,112,110),.95))
if ir(51630):
    A=rgb(51630);pol=[(95,52),(380,68),(640,92),(885,165),(885,208),(660,196),(380,172),(88,144)];m=tinta(A,pol,16,med=61,cresce=7);B=apaga(A,m,5)
    n=rng.normal(0,1,A.shape[:2]).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),.7);B+=np.where(m>0,n*13,0)[...,None]
    F=np.maximum(mascara(A.shape[:2],'DESAPARECIDOS!',W+'timesbd.ttf',(100,97),(575,137),(13,-43)),mascara(A.shape[:2],'Onde estão estes 16 meninos e meninas?',W+'timesbd.ttf',(96,138),(862,200),(8,-30)))
    O=pinta_em(B,F,(48,48,46),.93,borra=.6);O+=np.where(F>.3,n*6,0)[...,None];grava(51630,O)
if ir(51609):
    A=rgb(51609);b=(318,196,652,280);m=np.zeros(A.shape[:2],np.uint8);t=tinta(A,b,20,med=75,cresce=7)|tinta(A,b,20,claro=True,med=75,cresce=5);B=A.copy()
    for x in range(b[0],b[2]):
        v=np.where(t[b[1]:b[3],x]>0)[0]+b[1];ok=np.array([y for y in list(range(197,210))+list(range(266,279)) if not t[y,x]] or [199,200,201,202,275,276,277])
        if len(v): B[v,x]=A[ok[rng.integers(0,len(ok),len(v))],x]*.5+A[ok,x].mean(0)*.5
    q=mascara(A.shape[:2],'Cabine do Capitão',L+'Besley_wght.ttf',(328,258),(646,258),(0,-43),var=700)
    f=lambda dx,dy:nd.shift(q,(dy,dx),order=1)
    O=pinta_em(B,f(1.2,1.2),(255,250,190),.8);O=pinta_em(O,f(-.8,-.8),(120,95,20),.7);O=pinta_em(O,q,(12,20,16),1);O=pinta_em(O,np.clip(q-f(-1.2,-1.2),0,1),(70,95,88),.6);grava(51609,O)
if ir(51654):
    A=rgb(51654);pol=[(420,112),(440,108),(598,146),(604,160),(596,204),(580,204),(418,164)];pol=[(422,116),(596,150),(601,164),(594,201),(418,164)]
    m=tinta(A,pol,12,med=61,cresce=5);B=apaga(A,m,5);n=cv2.GaussianBlur(rng.normal(0,1,A.shape[:2]).astype(np.float32),(0,0),.8);B+=np.where(m>0,n*9,0)[...,None]
    F=mascara(A.shape[:2],'Diário de Bordo',W+'timesbd.ttf',(418,152),(592,183),(5,-27));grava(51654,pinta_em(B,F,(58,47,24),.93,borra=.4))
for i in (51639,51667,51691,51705):
    if not ir(i): continue
    A=rgb(i);F=np.zeros(A.shape[:2],np.float32);g=A.min(2);M=np.zeros(A.shape[:2],np.uint8)
    for (x,y),x1,t in [((206,203),312,'Convés A'),((206,260),312,'Convés B'),((206,317),312,'Convés C'),((206,376),312,'Convés E'),((206,434),388,'Convés do Fundo')]:
        dy=-(x1-x)*.333;cv2.fillPoly(M,[np.array([(x-3,y+5),(x-3,y-27),(x1+3,y-31+dy),(x1+3,y+4+dy)],np.int32)],1)
        F=np.maximum(F,mascara(F.shape,t,W+'bahnschrift.ttf',(x+1,y),(x1+(14 if t[-1]!='o' else 0),y+dy*(1+(14/(x1-x) if t[-1]!='o' else 0))),(3,-20.5),negrito=4))
    bg=cv2.medianBlur(g.astype(np.uint8),21);m=cv2.dilate(((g>150)&(g>bg+28.)&(M>0)).astype(np.uint8),np.ones((5,5)));B=apaga(A,m,4);grava(i,pinta_em(B,F,(250,252,252),1))
if ir(51688):
    A=rgb(51688);C=[(322,45,585,125),(374,308,580,384),(665,262,820,335)];m=np.zeros(A.shape[:2],np.uint8)
    for c in C: m|=tinta(A,c,30,med=31,cresce=5)|((A.mean(2)<170)[...]*0).astype(np.uint8)
    g=(A.mean(2)<205)&(A.max(2)<215);r=np.zeros_like(m)
    for x0,y0,x1,y1 in C: r[y0:y1,x0:x1]=1
    m=cv2.dilate((g&(r>0)).astype(np.uint8),np.ones((5,5)));B=apaga_linhas(A,m);F=np.zeros(A.shape[:2],np.float32)
    for t,p0,p1,h in [('Convés C',(325,117),(600,115),-42),('Convés E',(366,376),(574,374),-40),('Mar',(690,321),(810,318),-46)]: F=np.maximum(F,mascara(F.shape,t,L+'ComingSoon-Regular.ttf',p0,p1,(1,h),negrito=6))
    grava(51688,pinta_em(B,F,(8,8,8),1))
if ir(51720):
    A=rgb(51720);m=tinta(A,[(268,440),(840,335),(850,420),(560,515),(290,543),(268,500)],18,med=41,cresce=5);B=apaga(A,m,4);F=np.zeros(A.shape[:2],np.float32)
    for t,p0,p1 in [('Rezando pelo sucesso do Projeto Nonário',(276,472),(828,372)),('com Nijisaki, Kubota e Musashidou...',(300,527),(832,430))]: F=np.maximum(F,mascara(F.shape,t,L+'ReenieBeanie.ttf',p0,p1,(0,-25),negrito=4,encaixa=True))
    grava(51720,pinta_em(B,F,(78,45,30),.95))
def restos(i,base,escuro=None):
    """'Remaining' -> 'Restam' na pauta; versoes escuras: aplica a razao de luz medida no papel"""
    A=rgb(base);m=np.zeros(A.shape[:2],np.uint8);F=np.zeros(A.shape[:2],np.float32)
    J=[(178,y+12,'Restam . . .',(172,y-22,428,y+26),26) for y in(63,179,296,414,518,634,753,868)] if base==51732 else [(214,55,'Restam . . .',(208,21,460,69),26),(285,352,'Resta . . .',(278,298,650,372),46)]
    g=(A.max(2)<200)|(A.mean(2)<195);
    for x,b,t,c,h in J:
        z=np.zeros_like(m);z[c[1]:c[3],c[0]:c[2]]=1;m|=cv2.dilate((g&(z>0)).astype(np.uint8),np.ones((5,5)));F=np.maximum(F,mascara(F.shape,t,L+'ComingSoon-Regular.ttf',(x,b),(c[2]-4,b),(1,-h),negrito=7))
    return A,m,F
if ir(51732): A,m,F=restos(51732,51732);grava(51732,pinta_em(apaga_linhas(A,m),F,(50,50,50),1,grao=.4))
if ir(51636):
    A,m,F=restos(51636,51636);N=pinta_em(apaga_linhas(A,m),F,(22,22,22),1,grao=.4);grava(51636,N)
    D=rgb(51664);k=np.minimum(A,N).mean(2);r=D.mean(2)/np.maximum(A.mean(2),1);ink=cv2.dilate((A.mean(2)<225).astype(np.uint8),np.ones((5,5)));r=cv2.inpaint(np.clip(r*255,0,255).astype(np.uint8),ink,3,cv2.INPAINT_TELEA)/255.
    
    lum=A.mean(2)
    for y in range(296,374):
        v=np.where(np.abs(lum[y,585:640]-np.median(lum[y,700:900]))<8)[0]+585;r[y,585:640]=np.where(np.abs(lum[y,585:640]-np.median(lum[y,700:900]))<8,D.mean(2)[y,585:640]/np.maximum(lum[y,585:640],1),r[y,585:640])
        if len(v): r[y,285:650]=np.median(r[y,v])
    ch=np.abs(N-A).max(2)>1;ch[296:374,285:650]=True;O=D.copy();O[ch]=(N*r[...,None])[ch];grava(51664,O)
PORTAS=[(82,1),(174,2),(265,3),(353,4)]
def portas(A):
    m=np.zeros(A.shape[:2],np.uint8);F=np.zeros(A.shape[:2],np.float32);g=A.mean(2)<195
    for y,n in PORTAS:
        z=np.zeros_like(m);z[y-12:y+15,232:368]=1
        if n==4: z[y-9:y+13,391:408]=1
        m|=cv2.dilate((g&(z>0)).astype(np.uint8),np.ones((5,5)));F=np.maximum(F,mascara(F.shape,f'{n}ª porta',L+'KleeOne-Regular.ttf',(238,y+11),(366,y+11),(0,-21),negrito=3))
        if n==4: F=np.maximum(F,mascara(F.shape,'9',L+'KleeOne-Regular.ttf',(392,y+11),(410,y+11),(0,-20),negrito=5))
    return pinta_em(apaga_linhas(A,m),F,(12,12,12),1)
for i in(51670,51694,51708):
    if ir(i): grava(i,portas(rgb(i)))
for i in(51633,51729):
    if ir(i):
        A=rgb(51708);N=portas(A);D=rgb(i);r=D.mean(2)/np.maximum(A.mean(2),1);ink=cv2.dilate((A.mean(2)<225).astype(np.uint8),np.ones((5,5)));r=cv2.inpaint(np.clip(r*255,0,255).astype(np.uint8),ink,3,cv2.INPAINT_TELEA)/255.
        ch=np.abs(N-A).max(2)>1;O=D.copy();O[ch]=(N*r[...,None])[ch];grava(i,O)
for i in(3388,3392):
    if ir(i):
        A=rgb(i);m=tinta(A,[(558,412),(724,406),(742,440),(742,492),(570,502)],7,med=21,cresce=3);B=apaga(A,m,3);F=np.zeros(A.shape[:2],np.float32)
        for t,p0,p1 in [('Ferro=1',(562,431),(600,429)),('Dióxido de carbono=?',(620,428),(726,422)),('Sal=2',(570,461),(608,459)),('Amônia=?',(634,458),(698,454)),('Água=3',(576,494),(628,491)),('Etanol=?',(642,489),(700,484))]: F=np.maximum(F,mascara(F.shape,t,L+'Handlee-Regular.ttf',p0,p1,(-1.5,-9),negrito=5))
        grava(i,pinta_em(B,F,(66,46,28),.75))
if ir(51644):
    A=rgb(51644);O=np.zeros_like(A);q=ImageFont.truetype(L+'Baskervville_wght.ttf',200);q.set_variation_by_axes([600]);l=q.getlength('Fim... será mesmo?')*36/(-q.getbbox('H',anchor='ls')[1]);g=A.mean(2);ys,xs=np.where(g>128);print('fim: caixa',xs.min(),xs.max(),ys.min(),ys.max())
    F=mascara(A.shape[:2],'Fim... será mesmo?',L+'Baskervville_wght.ttf',(xs.max()-l,ys.max()-1),(xs.max()+2,ys.max()-1),(0,-36),var=600);grava(51644,pinta_em(O,F,(255,255,255),1))
if ir(43974):
    A=rgb(43974);O=np.zeros_like(A);q=ImageFont.truetype(L+'Baskervville_wght.ttf',200);q.set_variation_by_axes([600]);g=A.mean(2);ys,xs=np.where(g>128);h=ys.max()-ys.min();l=q.getlength('FIM')*h/(-q.getbbox('H',anchor='ls')[1]);print('end: caixa',xs.min(),xs.max(),ys.min(),ys.max())
    F=mascara(A.shape[:2],'FIM',L+'Baskervville_wght.ttf',(xs.max()-l,ys.max()),(xs.max()+1,ys.max()),(0,-h),var=600);grava(43974,pinta_em(O,F,(255,255,255),1))
