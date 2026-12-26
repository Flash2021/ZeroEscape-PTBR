import sys
sys.path.insert(0,'ferramentas');from cenas import *;import fonte
Q=set(map(int,sys.argv[1:]));ir=lambda i:not Q or i in Q
FJ={}
def jogo(shape,tx,x,base,cap,larg=None,qual='40641',dir=False,S=4):
    """texto com a fonte dos dialogos do proprio jogo"""
    if qual not in FJ: h,G=fonte.abre(open(glob.glob(f'saida/fontes/{qual}_*')[0],'rb').read());FJ[qual]={g[0]:g for g in G}
    G=FJ[qual];H=G[ord('H')];hy=np.flatnonzero(H[3].max(1)>60);bl=H[2]+hy[-1]+1;ch=hy[-1]+1-hy[0];X=0;L=[]
    for c in tx:
        if c==' ': X+=ch*.36;continue
        g=G[fonte.COD[c] if c in fonte.COD else (ord(c) if ord(c)<256 else int.from_bytes(c.encode('cp932'),'big'))];a=g[3];xs=np.flatnonzero(a.max(0)>60);a=a[:,max(0,xs[0]-1):xs[-1]+2];L.append((X,g[2]-bl,a));X+=a.shape[1]-2+ch*.105
    W_=int(X)+4;top=min(t for _,t,_ in L);bot=max(t+a.shape[0] for _,t,a in L);o=np.zeros((bot-top,W_+4),np.uint8)
    for u,t,a in L: u=int(round(u));v=o[t-top:t-top+a.shape[0],u:u+a.shape[1]];np.maximum(v,a[:,:v.shape[1]],out=v)
    k=cap/ch;kx=min(k,(larg or 9e9)/W_)
    if dir: x=x-W_*kx/2
    M=np.array([[kx*S,0,x*S],[0,k*S,(base+top*k)*S]]);r=cv2.warpAffine(o,M,(shape[1]*S,shape[0]*S),flags=cv2.INTER_CUBIC);return cv2.resize(r,(shape[1],shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def pre2(i): a=np.asarray(abre(i)).astype(np.float32)/255;a[...,:3]*=a[...,3:];return a
def grava_a(i,O):
    a=O[...,3:];o=O.copy();o[...,:3]=np.where(a>0,o[...,:3]/np.maximum(a,1e-6),0);s=io.BytesIO();Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8')).save(s,'PNG')
    for j in COPIAS[str(i)]: open(nome(j,'png'),'wb').write(s.getvalue())
    print(i,'ok')
for i,t in((23803,'Este número não pode ser usado.'),(23815,'Ainda restam números.'),(23821,'Esta combinação não abre a porta.')):
    if ir(i):
        A=rgb(i);z=A.copy();y,x=np.mgrid[0:A.shape[0],0:A.shape[1]];verm=np.median(A[14:60,14:640].reshape(-1,3)[A[14:60,14:640].reshape(-1,3)[:,0]>200],0);ys=np.where(A[:,300,0]>150)[0];z[max(ys[0],8)+2:ys[-1]-1,12:668]=verm
        F=jogo(A.shape[:2],t,343,52,27,620,dir=True);grava(i,pinta_em(z,F,(0,0,0),1))
if ir(42904):
    A=pre2(42904);F=jogo(A.shape[:2],'Passos',46,31,20,84,qual='40663',dir=True);D=cv2.dilate(F,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));D=cv2.GaussianBlur(D,(0,0),.6);D=np.clip(D*1.25,0,1);O=np.zeros_like(A);O[...,3]=np.maximum(D,F);O[...,:3]=F[...,None];grava_a(42904,O)
# teclas da calculadora: letra gravada (escura, brilho embaixo a direita)
def tecla(A,cx,tx,base,cap,cor,luz,larg,med):
    x0,y0,x1,y1=cx;B=A.copy();g=A[y0:y1,x0:x1];H=y1-y0
    t=np.linspace(0,1,H)[:,None,None];top=A[y0-3:y0,x0:x1].mean((0));bot=A[y1:y1+3,x0:x1].mean(0);f=lambda q:cv2.GaussianBlur(q[None].astype(np.float32),(0,0),12)[0]
    B[y0:y1,x0:x1]=f(top)[None]*(1-t)+f(bot)[None]*t+rng.normal(0,1.3,(H,x1-x0,1))
    F=jogo(A.shape[:2],tx,(x0+x1)/2,base,cap,larg,dir=True,qual='40641');s=lambda d:nd.shift(F,(d,d),order=1)
    O=pinta_em(B,np.clip(s(1.3)-F*.3,0,1),luz,.6);O=pinta_em(O,F,cor,.72);return pinta_em(O,np.clip(F-s(1.),0,1),[c*.55 for c in cor],.75)
if ir(4525): grava(4525,tecla(rgb(4525),(9,17,197,52),'RAIZ DIGITAL',50,29,(15,150,175),(130,250,255),176,0))
if ir(4527): grava(4527,tecla(rgb(4527),(508,472,700,508),'RAIZ DIGITAL',504,29,(70,110,145),(165,210,235),180,0))
if ir(51643):
    A=rgb(51643);m=np.zeros(A.shape[:2],np.uint8);g=(A.mean(2)<205)
    for x0,y0,x1,y1 in((185,70,640,97),(155,412,835,440),(155,450,660,474)): z=np.zeros_like(m);z[y0:y1,x0:x1]=1;m|=cv2.dilate((g&(z>0)).astype(np.uint8),np.ones((5,5)))
    B=apaga(A,m,4);F=np.zeros(A.shape[:2],np.float32)
    for t,x,b,c,l in(('Quebra-cabeça de 9 painéis (rascunho)',197,90,17.5,480),('1. Some os números alinhados na horizontal e na vertical.',166,432,17,660),('2. As casas pintadas não entram na conta.',166,467.5,15.5,640)): F=np.maximum(F,jogo(F.shape,t,x,b,c,l))
    grava(51643,pinta_em(B,F,(18,18,18),1))
def manual():
    A=rgb(42880);m=np.zeros(A.shape[:2],np.uint8);cor=(197,185,156);papel=np.median(A[95:108,260:560].reshape(-1,3),0);B=A.copy()
    for x0,y0,x1,y1 in((250,8,578,186),(18,232,200,290),(238,320,578,426)): B[y0:y1,x0:x1]=papel
    P_=np.zeros(A.shape[:2],np.float32);V=P_.copy()
    for t,x,b in(('Anda em linha reta nas quatro',258,29),('direções. Não consegue andar',258,54),('na diagonal.',258,79),('Se o Empurrãozinho andar mais',258,118),('casas do que a bateria permite,',258,143),('ele é reiniciado.',258,168),('Reiniciar',240,338),('Refaz os comandos',330,338),('Voltar',240,376),('Interrompe os comandos',330,376),('Alavanca',240,414),('Retoma os comandos',330,414)): P_=np.maximum(P_,jogo(P_.shape,t,x,b,15,578-x if x>250 else 84))
    for t,x,b in(('*Não carrega',20,255),('  cargas pesadas.',20,280)): V=np.maximum(V,jogo(V.shape,t,x,b,15,185))
    return A,pinta_em(pinta_em(B,P_,(20,18,15),1),V,(205,20,20),1)
if ir(42880) or ir(51608):
    A,N=manual()
    if ir(42880): grava(42880,N)
    if ir(51608):
        G=rgb(51608);best=None;g=G.mean(2).astype(np.uint8);a=A[4:430,4:575].mean(2).astype(np.uint8)
        for k in np.arange(.70,1.02,.005):
            t=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
            if t.shape[0]>=g.shape[0] or t.shape[1]>=g.shape[1]: continue
            r=cv2.matchTemplate(g,t,cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(r)
            if best is None or v>best[0]: best=(v,k,p)
        v,k,p=best;print('manual encaixa',best);M=np.array([[k,0,p[0]-4*k],[0,k,p[1]-4*k]]);wa=lambda q:cv2.warpAffine(cv2.GaussianBlur(q,(0,0),.45),M,(960,544),flags=cv2.INTER_LINEAR)
        ch=(np.abs(N-A).max(2)>2).astype(np.float32);ch=cv2.dilate(ch,np.ones((3,3)));c=cv2.warpAffine(ch,M,(960,544))>.02;O=G.copy();O[c]=wa(N)[c];grava(51608,O)

# telas grandes com botoes embutidos: cola o botao ja redesenhado
def cola_botao(A,i,cx):
    a=np.asarray(abre(i)).astype(np.float32);n=np.asarray(Image.open(nome(i,'png')).convert('RGBA')).astype(np.float32);al=a[...,3]>250;x0,y0,x1,y1=cx;best=None;ys,xs=np.where(al);ys,xs=ys[::7],xs[::7]
    P_=np.pad(A,((100,100),(200,200),(0,0)),constant_values=-999)
    for y in range(y0,y1):
        for x in range(x0,x1):
            q=P_[ys+y+100,xs+x+200];v=q[:,0]>-1
            if v.sum()<len(ys)*.6: continue
            e=np.abs(q[v]-a[ys[v],xs[v],:3]).mean()
            if best is None or e<best[0]: best=(e,x,y)
    e,x,y=best;print('botao',i,'em',x,y,'erro',round(float(e),2));O=A.copy();d=(np.abs(n-a).max(2)>2)&(a[...,3]>200)&(n[...,3]>200)
    for Y,X in zip(*np.where(d)):
        if 0<=Y+y<A.shape[0] and 0<=X+x<A.shape[1]: O[Y+y,X+x]=n[Y,X,:3]
    return O
if ir(3439):
    A=rgb(3439);A=cola_botao(A,23807,(715,205,745,235));A=cola_botao(A,23811,(715,315,745,350));A=cola_botao(A,1645,(765,455,800,490));grava(3439,A)
if ir(51661):
    A=rgb(51661);A=cola_botao(A,22340,(-25,-15,5,15));A=cola_botao(A,89,(765,-15,800,15));grava(51661,A)
if ir(41132):
    A=pre2(41132)[::-1,::-1].copy();PX={'R':'1111.|1...1|1...1|1...1|1111.|1.1..|1..1.|1...1|1...1','e':'.111.|1...1|11111|1....|1...1|.111.','i':'1|.|1|1|1|1|1|1','n':'1.11.|11..1|1...1|1...1|1...1|1...1','c':'.111.|1...1|1....|1....|1...1|.111.','a':'.111.|....1|.1111|1...1|1..11|.11.1','r':'1.1|11.|1..|1..|1..|1..'}
    x=9;M=np.zeros((32,64),np.float32)
    for c in 'Reiniciar':
        L_=PX[c].split('|');
        for k,l in enumerate(L_):
            for q,v in enumerate(l):
                if v=='1': M[25-len(L_)+1+k,x+q]=1
        x+=len(L_[0])+1
    for y in range(12,29): A[y,3:50]=np.where((A[y,3:50,:3].min(1,keepdims=True)>.8)|(A[y,3:50,:3].max(1,keepdims=True)<.25),np.median(A[y,50:60],0),A[y,3:50])
    ol=cv2.dilate(M,np.ones((3,3)))[...,None];A=A*(1-ol)+ol*np.array([.12,.16,.22,1]);A=A*(1-M[...,None])+M[...,None];grava_a(41132,A[::-1,::-1])
if ir(51593):
    from fino import linha;from faz_menus_img import aplica,bota
    TX={'A':[('Procurem a saída...',92,0),('Procurem a porta com o [9].',127,2)],'B':[('Que pena.',80,0),('Resposta errada.',108,1),('Eu sou... o Santa.',137,2)]}
    for l,(br,sel) in {'A':(51593,51589),'B':(51597,51601)}.items():
        P0=pre2(br);f=np.zeros(P0.shape[:2]);f[240:]=np.clip((P0[240:,:,:3].min(2)-.05)/.9,0,1);m,b=linha('Prévia '+l,19.6);F1=bota(f.shape,m,b,193-m.shape[1]//2,266)
        T_=np.zeros(f.shape,np.float32)
        for t,b_,k in TX[l]:
            if k==2: T_=np.maximum(T_,jogo(f.shape,t,192,b_,15.5,330,dir=True))
            else:
                q=ImageFont.truetype(L+'Baskervville_wght.ttf',200);w=500+200*k;q.set_variation_by_axes([w]);wd=q.getlength(t)*15/(-q.getbbox('H',anchor='ls')[1]);T_=np.maximum(T_,mascara(f.shape,t,L+'Baskervville_wght.ttf',(192-wd/2,b_),(194+wd/2,b_),(0,-15),var=w))
        g=cv2.blur(T_,(13,1));g=g*(.75+.5*cv2.GaussianBlur(rng.random((288,1)).astype(np.float32),(1,3),.6));T_=np.maximum(T_*.97,np.clip(g*.75,0,1))
        for i in(br,sel):
            Q_=pre2(i);O=Q_.copy();bg=np.median(Q_[20:60,40:340].reshape(-1,4),0);O[60:160,8:376]=bg;O=O*(1-T_[...,None])+T_[...,None]
            O[232:]=aplica(Q_,np.zeros_like(Q_),f,F1,8)[232:];grava_a(i,O)
if ir(51412):
    for i in(51412,51402):
        A=rgb(i)[::2,::2];h,w=A.shape[:2];vd=(A[...,1]>200)&(A[...,0]<60)&(A[...,2]<60);sub=next(y for y in range(h-1,0,-1) if (~vd[y]).sum()>w*.5);topo=min(y for y in range(h//2,h) if (~vd[y]).sum()>w*.8)
        O=A.copy();O[:topo]=(0,255,0);dx=0 if i==51412 else 3;F=mascara((h,w),'Procure a saída!',W+'trebucbi.ttf',(5+dx,38 if i==51412 else 36),(w-6+dx-3,38 if i==51412 else 36),(5,-27),negrito=3,encaixa=True)[:topo]
        fil=F>.42;gr=[A[y][(~vd[y])&(A[y].min(1)>60)] for y in range(topo)];cl=np.zeros(topo)
        ok=[y for y in range(topo) if len(gr[y])>3]
        ol=cv2.dilate(fil.astype(np.uint8),np.ones((3,3)))>0
        if i==51412: cl=np.interp(range(topo),ok,[np.percentile(gr[y].mean(1),70) for y in ok]);O[:topo][ol]=(12,8,12);O[:topo][fil]=np.repeat(cl[:,None],w,1)[fil][:,None]
        else: O[:topo][ol]=0
        grava(i,np.repeat(np.repeat(O,2,0),2,1))
