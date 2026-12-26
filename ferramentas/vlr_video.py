r"""Refaz em português as frases do vídeo de abertura. Fundo = quadros já limpos de saida/video_fundo (vlr_video_fundo*.py); texto novo segue o movimento medido por vlr_video_mov.py
Uso: vlr_video.py folha <saida.png> <quadros...> | vlr_video.py trecho <ini> <fim> <saida.avi>"""
import sys,os,cv2,glob,functools,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
from vlr_video_mov import YG,MG,TAM,MA
W,H=960,544;V='extraido/video/'
@functools.lru_cache(None)
def molde(txt,f=YG):
    """máscara do texto e posição x de cada letra (base em y=MA+TAM, tinta começa em x=MA)"""
    if f is MG:
        t=ImageFont.truetype(f[0],16,index=0);im=Image.new('1',(8*len(txt)+4,28));d=ImageDraw.Draw(im);d.fontmode='1'
        for i,ch in enumerate(txt):d.text((2+8*i,20),ch,font=t,fill=1,anchor='ls')
        a=np.asarray(im,np.float32).repeat(4,0).repeat(4,1);o=np.zeros((TAM+2*MA,a.shape[1]+2*MA),np.float32);y=MA+TAM-80;a=cv2.dilate(a,np.ones((1,3),np.uint8));o[y:y+a.shape[0],MA-8:MA-8+a.shape[1]]=a[:o.shape[0]-y];return o,[MA+32*i for i in range(len(txt)+1)]
    t=ImageFont.truetype(f[0],TAM,index=f[1]);b=t.getbbox(txt,anchor='ls');im=Image.new('L',(b[2]-b[0]+2*MA+20,TAM+2*MA));ImageDraw.Draw(im).text((MA-b[0],MA+TAM),txt,font=t,fill=255,anchor='ls')
    return np.asarray(im,np.float32)/255,[MA-b[0]+t.getlength(txt[:i]) for i in range(len(txt)+1)]
def linha(txt,f,M,kx=1,anc='e',n=None,cur=False,rev=None):
    """desenha a linha: M leva do molde ao quadro; anc c = centrada em M; n = letras já digitadas; rev = até que fração aparece"""
    m,xs=molde(txt,f);m=m.copy()
    if n is not None:
        m[:,int(xs[min(n,len(txt))]):]=0
        if cur:x=int(xs[min(n,len(txt))])+4;m=np.pad(m,((0,0),(0,60)));m[MA+8:MA+TAM+10,x:x+30]=.93
    if rev is not None:
        x=np.arange(m.shape[1]);e=MA+rev*(xs[-1]-MA+80);m*=np.clip((e-x)/60,0,1)
    M=np.array(M,np.float64);c=xs[-1]/2+MA/2 if anc=='c' else MA
    A=M.copy();A[:,0]=M[:,0]*kx;A[:,2]=M[:,2]+(M[:,0]*MA if anc=='e' else 0)-A[:,0]*c
    s=cv2.INTER_AREA if M[0,0]<.6 else cv2.INTER_LINEAR
    return cv2.warpAffine(m,A,(W,H),flags=s)
# ---- fundo
def le(cap):return cap.read()[1].astype(np.float32)/255
@functools.lru_cache(None)
def claro(q):
    r=[]
    for l in('en_us','jp'):c=cv2.VideoCapture(V+l+'.avi');[c.grab() for _ in range(q)];r.append(le(c))
    return cv2.GaussianBlur((r[0]+r[1])/2,(0,0),.8)
def fundo_brilho(a,b,q=286):
    """fundo de brilho parado: quadro limpo x ganho medido fora da faixa do texto"""
    T=claro(q);m=np.minimum(a,b);y=np.r_[0:150,400:544];k=[float((m[y,:,c]*T[y,:,c]).sum()/(T[y,:,c]**2).sum()) for c in range(3)]
    if q==287:T=claro(286);y=np.r_[0:20,524:544];k=[float(np.percentile(m[y,:,c],30)/max(T[y,:,c].mean(),1e-3)) for c in range(3)];k=[min(z,1.7) for z in k]
    o=np.clip(T*np.array(k,np.float32),0,1);o[...,2]=np.maximum(o[...,2],np.interp(o[...,1],[0,.39,.51,.65,.8,.98],[0,.0,.07,.2,.35,.68]).astype(np.float32));return o      # centro do clarão é branco
def fundo(q,a,b):
    """quadro sem letras, preparado antes; sem ele, a parte comum dos dois vídeos"""
    p=f'saida/video_fundo/{q}.png';return cv2.imread(p).astype(np.float32)/255 if os.path.exists(p) else np.minimum(a,b)
def fundo_ruido(a,b):
    """trechos de chuvisco: só a área das letras usa a parte comum, para não apagar o chuvisco"""
    d=cv2.GaussianBlur(np.abs(a-b).max(-1),(0,0),5);w=cv2.GaussianBlur((cv2.dilate((d>.16).astype(np.uint8),np.ones((15,15),np.uint8))).astype(np.float32),(0,0),4)[...,None];return a*(1-w)+np.minimum(a,b)*w
# ---- efeitos
def blocos(L,p,cena,lado=13,some=False):
    """aparece/some em quadradinhos, como no original"""
    if p>=1:return L
    r=np.random.default_rng(cena).random((H//lado+1,W//lado+1)).astype(np.float32);ink=cv2.resize(L,(W//lado+1,H//lado+1),interpolation=cv2.INTER_AREA)
    s=(r<p);b=(~s)&(r<p+.16*min(1,p*6))&(ink>.12);U=lambda q:q.astype(np.float32).repeat(lado,0).repeat(lado,1)[:H,:W]
    if some:return L*U(s)
    return np.maximum(L*U(s),U(b)*.8)
def rasga(L,amp,q,dy=0):
    r=np.random.default_rng(q);o=np.zeros_like(L);d=np.repeat(r.normal(0,amp,H//4+1),4)[:H]
    for y in range(H):
        s=y-int(dy)
        if 0<=s<H:o[y]=np.roll(L[s],int(d[y]))
    return o
def pinta(B,L,luz=0,cor=(.99,1,.985),s=7):
    if luz:
        D=cv2.dilate(L,np.ones((5,5),np.uint8));g=np.clip(cv2.GaussianBlur(D,(0,0),s*.8)*luz*1.7+cv2.GaussianBlur(D,(0,0),s*.35)*luz*.6,0,1)[...,None];B=1-(1-B)*(1-g*np.array([.95,.82,.22],np.float32))
    return B*(1-L[...,None])+np.array(cor,np.float32)*L[...,None]
MOV={};MJ=np.float32([[.98681,0,6.32],[0,.98681,3.595]])      # o vídeo japonês é o mesmo, só 1,3% menor
CENAS=((26,141),(161,276),(296,411),(431,603),(605,673),(684,771),(774,859),(918,990),(1006,1039),(1247,1310),(1399,1444),(1579,1624),(1506,1579),(1684,1759),(1768,1849),(1855,1939),(1950,2029),(2033,2074),(2331,2469),(2476,2690))
def mov(k,n,q,ini,fim):
    """matriz medida, com reta ajustada nos quadros bons"""
    c=(k,n)
    if c not in MOV:
        z=np.load(f'saida/vlr_f/mov_{k}.npz');f,m,s=z[f'f{n}'],z[f'm{n}'],z[f'c{n}'];g=s>s.max()*.93;MOV[c]=[np.polyfit(f[g],m[g][:,i,j],1 if g.sum()>6 else 0) for i in(0,1) for j in(0,1,2)]
    return np.array([np.polyval(p,q) for p in MOV[c]]).reshape(2,3)
rampa=lambda q,a,b:float(np.clip((q-a)/(b-a),0,1))
def dig(q,a,b,ls):
    """máquina de escrever: letras visíveis de cada linha e em qual está o cursor"""
    tot=sum(map(len,ls));n=int(rampa(q,a,b)*tot);r=[];cur=None
    for i,l in enumerate(ls):
        k=min(n,len(l));r.append(k);n-=k
        if cur is None and (k<len(l) or i==len(ls)-1):cur=i
    return r,cur,(q<b or (q-b)//8%2==1)
def digita(q,a,b,ls,Ms,kx,f=YG,ks=None):
    n,c,on=ks or dig(q,a,b,ls);L=np.zeros((H,W),np.float32)
    for i,(t,M) in enumerate(zip(ls,Ms)):
        if n[i] or i==c:L=np.maximum(L,linha(t,f,M,kx[i],'e',n[i],on and i==c))
    return L
def centro(k,q,x=480):
    """frase centrada com zoom: escala medida e base na mesma linha"""
    M=mov(k,0,q,0,0);y=M[1,2]+M[1,1]*(MA+TAM);return [[M[0,0],0,x],[0,M[1,1],y-M[1,1]*(MA+TAM)]]
# nuvens de palavras: (inglês, português, x0, x1, base, brilho, alinhamento)
N1=[('Manned Expedition','Missão tripulada',52,635,83,.8),('pandemic','pandemia',410,868,138,1),('Chinese Room','Quarto chinês',325,730,183,.45),('antimatter bomb','bomba de antimatéria',14,522,218,.95),('GLTM-KM506','GTM-CM-G-OLM',505,905,260,.55),("prisoner's dilemma",'dilema do prisioneiro',148,810,300,1),('Tu fui, ego eris','Tu fui, ego eris',390,780,364,.6),('Axelavir','Axelavir',205,500,404,.92),('General-purpose','Máquina eletrônica',40,260,422,.6),('Autonomous-Control','autônoma de trabalho',40,395,471,.6),('Labor Electronic Machine','de uso geral',40,465,519,.6),('AB Project','Projeto AB',440,895,479,1)]
N2=[('Ambidex Room','Sala Ambidex',175,560,63,.6),('Ice9','Ice9',708,876,91,.8),('antimatter reactor','reator de antimatéria',10,790,142,1),('Department of Defense','Departamento de Defesa',425,790,181,.5),('Special Office of Internal Security','Escritório Especial de Segurança Interna',425,955,225,.5),('Rhizome_9','Rizoma 9',252,710,286,1),("Schrödinger's cat",'gato de Schrödinger',40,575,330,.7),('Radical-6','Radical-6',516,875,396,1),('Three Laws of Robotics','Três Leis da Robótica',255,930,426,.5),('Myrmidons','Myrmidons',124,515,478,.95),('bloody moon','lua de sangue',440,790,508,.75)]
@functools.lru_cache(None)
def nuvem(k,pt):
    A=np.zeros((H,W),np.float32)
    for e,p,x0,x1,b,br in(N1,N2)[k]:
        m,xs=molde(e);w=np.where(m.max(0)>.4)[0];s=(x1-x0)/(w[-1]-w[0]);sy=min(s,1.25) if s>.6 else s*1.25;t=p if pt else e;m2,_=molde(t);w2=np.where(m2.max(0)>.4)[0];kx=1
        if pt:
            lar=(w2[-1]-w2[0])*s;kx=min(1,(x1-x0)*1.12/lar)
            if x0+lar*kx>950:kx*=(950-x0)/(lar*kx)
        l=linha(t,YG,[[s,0,x0-s*MA],[0,sy,b-sy*(MA+TAM)]],kx)*br;A=A*(1-l)+l*l if 0 else np.maximum(A,l)
    return A
def zn(q,k):
    a=(1398,1579)[k];return 1+3.2*np.exp(-(q-a)/(1.5,1.35)[k])+ (q-a)*-.0009
C6=('Que lugar','é este...?');C7=('Não sei por quê...','mas eu sei...')
def quadro(q,a,b):
    """a,b = quadro inglês e japonês (0..1)"""
    igual=not any(x<=q<y for x,y in CENAS)
    if q<603:
        if q<26 or igual:return a
        for k,t,i in((1,'Por que as pessoas...',26),(2,'...traem umas às outras?',161),(3,'Se é assim, todo mundo...',296),(4,'...devia morrer.',431),(5,'Bem-vindos ao meu reino!',562)):
            fi=(141,276,411,562,603)[k-1]
            if i<=q<fi:
                B=fundo_brilho(a,b);M=centro(k,q);L=linha(t,MG if k==5 else YG,M,.86 if k==5 else 1,'c');p=min(rampa(q,i-1,i+(28 if k==5 else 15)),1 if k==5 else 1-rampa(q,fi-46,fi-1));return pinta(B,blocos(L,p,k,some=q>fi-47),.75)
        return a
    if q<673:
        if q<605 or igual:return a
        M=centro(55,max(q,627));L=linha('Bem-vindos ao meu reino!',MG,M,.86,'c')
        if q<627:
            y=np.interp(q,[605,611,612,618,619,626],[420,555,-20,56,272,272])-272;L=rasga(L,9 if q<622 else 5,q,y);B=fundo_ruido(a,b)
        else:B=fundo(q,a,b)
        return pinta(B,L,.75)
    if 684<=q<770:
        if igual or q<687 or q==769:return a
        x=-.27*(q-755);M=[[[1.62,-.1,30+x+6],[-.075,1.78,54]],[[1.62,0,24+x],[0,1.85,345-1.85*(MA+TAM)]]];M[0][1][2]=232-1.78*(MA+TAM)+3;M[0][0][2]+=.1*(MA+TAM)
        L=digita(q,686,748,C6,M,(1,1));
        if q>765:L=cv2.blur(np.roll(L,-int((q-764)**2*7),1),(1+(q-764)*18,1))
        return pinta(fundo(q,a,b),L)
    if 772<=q<874:
        if igual or q<777:return a
        x=-.27*(q-850);M=[[[1.45,0,205+x],[-.055,1.7,392-1.7*(MA+TAM)]],[[1.45,0,300+x],[-.055,1.6,486-1.6*(MA+TAM)]]]
        return pinta(fundo(q,a,b),digita(q,776,838,C7,M,(.86,.86)))
    if 916<=q<990:
        if igual:return a
        L=np.zeros((H,W),np.float32)
        for n,(t,i) in enumerate((('Jogo Nonário:',918),('Edição Ambidex',926))):
            M=mov(8,0,max(q,936),0,0);sy=M[1,1];y=(238 if n==0 else 332)+(q-975)*(-.05 if n==0 else .12);L=np.maximum(L,blocos(linha(t,MG,[[M[0,0],0,480],[0,sy,y-sy*(MA+TAM)]],1,'c'),rampa(q,i,i+20),80+n))
        if q>984:L=cv2.GaussianBlur(L,(0,0),(q-984)*2.)
        return pinta(fundo(q,a,b),L,.6)
    if 1002<=q<1044:
        if igual:return a
        M=mov(9,0,q,0,0);t='Resumindo, é um jogo de traição...';L=linha(t,YG,M,.93)
        if q<1010:d=(1010-q)*60;L=cv2.blur(np.roll(L,d,1),(1+d,1));L[:,:min(W,d)]=0
        return pinta(fundo(q,a,b),L)
    if 1246<=q<1310:
        if igual or q>=1309:return a
        if q<1264:
            s=1-(q-1249)*.0036 if q>=1249 else 1+(1249-q)*.35;L=linha('Lembre-se da morte',MG,[[s,0,480],[0,s*1.1,300-s*1.1*(MA+TAM)]],1,'c')
            if q<1249:L=cv2.blur(L,(1+(1249-q)*12,1))
        elif q<1274:
            z=1-(q-1264)*.0036;L=np.zeros((H,W),np.float32)
            for t,y in(('Lembre-se da morte',251),('Se o nono leão',347)):s=1.165*z;L=np.maximum(L,linha(t,MG,[[s,0,480+(92-480)*z-s*MA],[0,1.29*z,272+(y-272)*z-1.29*z*(MA+TAM)]]))
        else:
            M=mov(10,0,q,0,0);L=np.zeros((H,W),np.float32)
            for n,t in enumerate(('Lembre-se da morte','Se o nono leão','comesse o sol')):
                s=M[0,0]/1.308;y=272+(M10[n]-272)*s;x=480+(42-480)*s;sy=1.45*s;L=np.maximum(L,linha(t,MG,[[M[0,0],0,x-M[0,0]*MA],[0,sy,y-sy*(MA+TAM)]]))
        return pinta(np.zeros_like(a) if 1249<=q<1294 else fundo(q,a,b),L,.7 if q>=1249 else 0)
    if 1397<=q<1446 or 1579<=q<1626:
        if igual:return a
        k=int(q>1500);z=zn(q,k);f=q-(1398,1579)[k];L=cv2.warpAffine(nuvem(k,True),np.array([[z,0,480*(1-z)],[0,z,272*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
        g=float(np.interp(f,[6,11],[1,0]));B=0
        if g:B=cv2.GaussianBlur(np.minimum(a,b),(0,0),45)*g
        if g<1:B=B+fundo_brilho(a,b,287)*(1-g)
        if f<7:
            o=np.zeros_like(L)
            for i in range(8):s=1+max(z-1,0)*.02*i;o+=cv2.warpAffine(L,np.array([[s,0,480*(1-s)],[0,s,272*(1-s)]]),(W,H))/8
            L=o
        return pinta(B,L,.8,(.97,.97,.95))
    if 1504<=q<1579:
        if igual:return a
        ls=('Somos parceiros,','temos o mesmo','destino, né?');M=[mov(12,0,1545,0,0)]+[None,None]
        s=M[0][1,1];M=[[[1.225,0,78],[0,1.24,y-1.24*(MA+TAM)]] for y in(200,296,390)]
        if q<1510 or q in(1549,1550):return a          # chuvisco puro: o original não mostra letra
        L=digita(q,1486,1531,ls,M,(1,1,1));DY={1510:170,1511:195,1512:220,1513:245,1546:0,1547:30,1548:60,1551:145,1562:0,1563:0,1564:40,1565:80}
        if q in DY:L=rasga(L,13,q,DY.get(q,0))*(.75 if q in(1548,1551) else 1)
        elif 1527<=q<1531:L=np.maximum(rasga(L,4,q),.45*rasga(np.roll(L,18,1),6,q+1))*.92
        else:return pinta(fundo(q,a,b),L)
        return pinta(fundo_ruido(a,b),L)
    if 1683<=q<1760:
        if igual:return a
        ls=('Uma escolha do futuro','muda um acontecimento','do passado');M=[[[1.219,0,86],[0,1.268,y-1.268*(MA+TAM)]] for y in(200,296,392)]
        return pinta(fundo(q,a,b),digita(q,1664,1712,ls,M,(.8,.8,.8)))
    for i,f,r0,r1,o,ls,cx in((1768,1850,1769,1815,1839,(('Você prometeu...',.1,1.1,-.105,1.15,40,418),('E mesmo assim...',.1,1.1,-.105,1.15,95,474)),(0,330,900,H)),
        (1855,1944,1853,1908,1931,(('Não consigo mais acreditar',-.08,1.,.089,.95,168,None),('em ninguém... em ninguém...',-.08,.98,.089,.95,190,None)),(140,30,W,260)),
        (1950,2032,1953,1996,2025,(('Sigma, sou grata a você.',-.08,1.07,.093,1.05,0,None),),(60,330,900,500)),(2032,2078,2034,2060,2069,(('Vovô...',.105,1.16,-.098,1.215,0,None),),(60,50,560,190))):
        if i<=q<f:
            if igual:return a
            L=np.zeros((H,W),np.float32)
            for n,(t,sh,sx,g,sy,x,y) in enumerate(ls):
                if i==1768:M=[[sx,sh,x-sh*(MA+TAM)-sx*MA+(q-1826)*-.25],[g,sy,y-sy*(MA+TAM)-g*MA]]
                elif i==1855:
                    M=mov(16,0,q,0,0).copy()
                    if n:M[0,2]+=20-6;M[1,2]+=56
                else:M=mov({1950:17,2032:18}[i],0,q,0,0)
                L=np.maximum(L,linha(t,YG,M,{1950:.93}.get(i,.84 if i==1855 else 1),'e',rev=rampa(q,r0+n*8,r1+(n*8 if q<1900 else 0))))
            if q>o:L=np.clip(cv2.GaussianBlur(L,(0,0),(q-o)*{1768:1.1,1855:1.3,1950:2,2032:2.2}[i])*(1.7 if i==2032 else 1),0,1)
            if 1855<=q<1863:L=cv2.GaussianBlur(L,(0,0),(1863-q)*.7)
            return pinta(fundo(q,a,b),L)
    if 2330<=q<2473:
        if igual or q<2333:return a
        t='E então, o que vai fazer...?';z=1.008+(q-2420)*.0011;M=[[z,0,480-z*MA-385*z/1.008],[0,1.138*z/1.008,300-1.138*z/1.008*(MA+TAM)]]
        L=digita(q,2320,2362,(t,),[M],(.9,))
        return pinta(fundo(q,a,b),L)
    if 2476<=q<2690:
        if igual:return a
        ls=('Vai escolher cooperar,','ou vai escolher trair...?');M=[[[.913,0,114],[0,1.052,y-1.052*(MA+TAM)]] for y in(246,338)]
        n0=12 if q<2503 else 12+int(rampa(q,2503,2528)*10);n1=int(rampa(q,2553,2594)*len(ls[1]));on=(q//8%2==1) if q<2503 or 2528<=q<2550 or q>2594 else True
        L=digita(q,0,0,ls,M,(1,1),ks=([n0,n1],1 if q>=2550 else 0,on))
        if q<2480:return a
        if q<2494:
            y=np.interp(q,[2476,2479,2483,2484,2488,2489,2493],[380,474,560,-40,25,212,222])-222;L=rasga(L,8,q,y);B=fundo_ruido(a,b)
        else:B=fundo_brilho(a,b,2700) if q<2655 else fundo_brilho(a,b,2700)
        if q>=2660:L=blocos(L,1-rampa(q,2659,2688),20,20,True)
        return pinta(B,L)
    return a
M10=(203,297,391)
def quadros(ini,fim):
    c=[cv2.VideoCapture(V+l+'.avi') for l in('en_us','jp')]
    for v in c:[v.grab() for _ in range(ini)]
    for q in range(ini,fim):
        x=c[0].read()[1];y=c[1].read()[1]
        if x is None:yield q,np.zeros((H,W,3),np.uint8);continue
        y=x if y is None else cv2.warpAffine(y,MJ,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        a=x.astype(np.float32)/255;b=y.astype(np.float32)/255;o=quadro(q,a,b);yield q,(x if o is a else (np.clip(o,0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
    cv2.setNumThreads(2)
    if sys.argv[1]=='folha':
        S=[int(x) for x in sys.argv[3:]];T=[]
        for s in S:
            for q,o in quadros(s,s+1):o=cv2.resize(o,(480,272),interpolation=cv2.INTER_AREA);cv2.putText(o,str(q),(3,14),0,.45,(0,255,255),1);T.append(o)
        while len(T)%4:T.append(T[0]*0)
        cv2.imwrite(sys.argv[2],np.concatenate([np.concatenate(T[k:k+4],1) for k in range(0,len(T),4)]))
    else:
        import imageio_ffmpeg as f
        a,b=int(sys.argv[2]),int(sys.argv[3]);P=subprocess.Popen([f.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','960x544','-r','30','-i','-','-c:v','ffv1','-threads','2','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for q,o in quadros(a,b):
            for _ in range(3 if q==0 else 1):P.stdin.write(o.tobytes())      # quadros 1 e 2 do original são vazios (repetem o 0)
        P.stdin.close();P.wait()
