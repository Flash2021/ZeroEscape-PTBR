r"""Jornal (89), bilhetes do Zero III (112, 227) e cartaz (835) em português -> saida\vlr_img\soltas"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_cartaz import *
from vlr_letra import tracos
rng=np.random.default_rng(9)
def limpa(I,m,ruido=True):
    """tira o que está na máscara: cor de perto + grão do próprio papel"""
    P=cv2.inpaint((I[...,:3]*255).astype(np.uint8),m.astype(np.uint8),9,cv2.INPAINT_TELEA).astype(np.float32)/255;P=np.where(m[...,None],cv2.GaussianBlur(P,(0,0),4),I[...,:3])
    if ruido:
        g=I[...,:3]-cv2.GaussianBlur(I[...,:3],(0,0),2.5);ok=~nd.binary_dilation(m,iterations=6)&(I[...,:3].min(-1)>.25);y,x=np.where(ok&(np.abs(g).max(-1)<.18));k=rng.integers(0,len(y),m.sum());P[m]+=g[y[k],x[k]]
    B=I.copy();B[...,:3]=np.clip(P,0,1);return B
def quad(txt,f,Q,H,W,tam=160,eng=0,ref=None):
    """desenha txt com a caixa (origem..largura do texto de referência, altura da maiúscula..base) levada ao quadrilátero Q=TL,TR,BR,BL"""
    G,ox,by=risca(txt,f,tam,eng);R,rx,ry=risca(ref or txt,f,tam,eng);a,_,c,_=caixa(R);M,mx,my=risca('H',f,tam,eng);_,t,_,b=caixa(M)
    A=cv2.getPerspectiveTransform(np.float32([[a,t],[c,t],[c,b],[a,b]]),np.float32(Q));S=np.diag([4.,4.,1.]);T=S@A;q=cv2.warpPerspective(G,T,(W*4,H*4),flags=cv2.INTER_AREA);return cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA)
def jornal():
    I=abre(EN+'00089.dds');H,W=I.shape[:2];Qm=[(50,14),(347,30),(327,75),(29,57)];Qs=[(35,64),(906,118),(894,149),(24,90)]
    a=I[...,:3].max(-1);viz=cv2.GaussianBlur(cv2.dilate(cv2.medianBlur((a*255).astype(np.uint8),5),np.ones((25,25),np.uint8)).astype(np.float32)/255,(0,0),6)
    area=np.zeros((H,W),np.uint8);cv2.fillPoly(area,[np.int32([(52,10),(352,25),(345,55),(908,108),(905,163),(890,163),(15,100),(18,60)])],1)
    m=nd.binary_dilation((cv2.GaussianBlur(a,(0,0),.8)<viz*.80)&(area>0),iterations=3)&(area>0);B=limpa(I,m)
    c1=quad('MISSING!',BAS7,Qm,H,W);c2=quad('Where have these 16 boys and girls disappeared to?',BAS5,Qs,H,W);cor=lambda c:np.median(I[...,:3][c>.95],0)
    print('cor',cor(c1),cor(c2))
    for t,f,Q,r in(('SUMIRAM!',BAS7,Qm,'MISSING!!'),('Onde estão estes 16 meninos e meninas?',BAS5,Qs,'Where have these 16 boys and girls disappear')):
        c=cv2.GaussianBlur(quad(t,f,Q,H,W,ref=r),(0,0),.7)[...,None]*.92;k=np.array([.27,.26,.25]) if t[0]=='S' else np.array([.17,.165,.155]);n=(I[...,:3]-cv2.GaussianBlur(I[...,:3],(0,0),2))*0;B[...,:3]=B[...,:3]*(1-c)+(k)*c
    solta(89,B)
BAS7=(FL+'Baskervville_wght.ttf',[620]);BAS5=(FL+'LibreBaskerville_wght.ttf',[520]);ZER=(FL+'OpenSans.ttf',[650,100])
def bilhete(n,txt):
    I,J=par(n);H,W=I.shape[:2];a=np.maximum(I,J);mi=lambda X:nd.binary_dilation((X[...,:3].max(-1)<cv2.GaussianBlur(cv2.dilate(X[...,:3].max(-1),np.ones((15,15))),(0,0),5)*.90),iterations=3)
    pag=nd.binary_erosion(I[...,:3].max(-1)>.2,iterations=4) ;pag=nd.binary_closing(np.pad(I[...,:3].max(-1)>.18,30),iterations=20)[30:-30,30:-30];pag=nd.binary_erosion(pag,iterations=7)
    A,C=mi(I)&pag,mi(J)&pag;B=I.copy();B[...,:3]=np.where((A&~C)[...,None],J[...,:3],I[...,:3]);B=limpa(B,A&C,True)
    tam=100;larg=lambda t:ft(ZER,tam).getlength(t);w1=larg('Hare are a few more rules for you!');w2=larg("it warren't let you go back until you've solved the puzzle.");wm=larg("Once you've opened a door, you can hop through it as much")*1.03;L=160
    P=cv2.getPerspectiveTransform(np.float32([[0,0],[w1,0],[0,13*L],[w2,13*L]]),np.float32([[264.5,39],[550,47.5],[174,306],[667,351]]))
    def linhas(k):
        o=[]
        for p in txt:
            c=''
            for w in p.split():
                if larg(c+' '+w)*k>wm and c:o.append(c);c=w
                else:c=(c+' '+w).strip()
            o+=[c,'']
        return o[:-1]
    for k in(1,.95,.9,.86,.82,.78,.74):
        l=linhas(k)
        if (len(l)-1)*k<=14.6:break
    print(n,k,len(l));Z=np.zeros((int(16*L),int(wm*1.1)),np.uint8);im=Image.fromarray(Z);d=ImageDraw.Draw(im);F=ft(ZER,int(tam*k))
    for i,t in enumerate(l):d.text((10,L+i*L*k),t,font=F,fill=255,anchor='ls')
    T=np.diag([4.,4.,1.])@P@np.array([[1,0,-10],[0,1,-L],[0,0,1.]]);q=cv2.warpPerspective(np.asarray(im,np.float32)/255,T,(W*4,H*4),flags=cv2.INTER_AREA);q=cv2.GaussianBlur(cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA),(0,0),.75)[...,None]*.85
    B[...,:3]=B[...,:3]*(1-q)+B[...,:3]*.22*q;solta(n,B)
def cartaz():
    I,J=par(835);H,W=I.shape[:2];e=lambda X:nd.binary_dilation(cv2.GaussianBlur(X[...,:3].max(-1),(0,0),1)<cv2.GaussianBlur(np.percentile(np.stack([I[...,:3].max(-1),J[...,:3].max(-1)]),100,axis=0),(0,0),40)*.80,iterations=6)
    A,C=e(I),e(J);A[H-90:]=C[H-90:]=False;B=I.copy();B[...,:3]=np.where((A&~C)[...,None],J[...,:3],I[...,:3]);B=limpa(B,A&C)
    F=('C:/Windows/Fonts/arialbd.ttf',None);Z=np.zeros((H,W),np.float32)
    # palavra, centro x, base y, altura da maiúscula, largura relativa, giro (graus), inclinação
    for t,x,y,h,l,g,s in(('O',122,150,92,1.0,-16,.1),('dia',285,146,62,1.35,-1,0),('em',480,158,78,1.15,-6,0),('que',735,146,96,1.0,17,-.12),('o',92,372,74,1.0,-16,0),('homem',272,346,88,.62,-9,0),('foi',483,330,104,.72,0,0),('levado',745,366,104,.66,11,0)):
        G,ox,by=risca(t,F,160);a,b,c,d=caixa(G);k=h/115;import math;r=math.radians(g);R=np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]])@np.array([[l*k,s*k],[0,k]]);m=np.array([(a+c)/2,by-57]);v=np.array([x,y-h/2])-R@m
        T=np.float32(np.c_[R,v])*4;q=cv2.warpAffine(G,T,(W*4,H*4),flags=cv2.INTER_AREA);Z=np.maximum(Z,cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA))
    # desgaste da tinta: ruído em duas escalas, como no original
    n=sum(p*(lambda z:(z-z.mean())/z.std())(cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),s)) for p,s in((.55,1.0),(.6,2.2),(.6,28)));g=np.clip(.80-.17*n,.35,.97)
    q=(Z*g)[...,None];B[...,:3]=B[...,:3]*(1-q)+np.array([.135,.13,.105])*q;solta(835,B)
R1=['Aqui vão umas regrinhas extras, nhoc!','Uma porta que já foi aberta pode ser aberta à vontade, por dentro e por fora, nhoc!','Com as portas cromáticas é igualzinho! Depois de abertas, dá pra entrar e sair quantas vezes quiser, nhoc! E aí também não tem mais limite de pessoas nem de cor de pulseira, nhoc!','Mas, porém, contudo: essa Regra do Passe Livre só vale depois que vocês saírem da sala que fica atrás da porta cromática, nhoc! Antes de abrir a saída da sala, a porta é só de ida. Não adianta tentar voltar pelo caminho de onde vieram. Tomem cuidado... nhoc!']
R2=['Mais regrinhas extras, agora do Jogo AB, nhoc!','Se acabar o tempo de uma rodada e nem a dupla nem o solo tiverem votado, os dois lados levam uma penalidade, nhoc!','Ou seja: pelo menos um dos dois lados precisa votar, sem falta, nhoc!']
if __name__=='__main__':
    q=sys.argv[1]
    {'89':jornal,'112':lambda:bilhete(112,R1),'227':lambda:bilhete(227,R2),'835':cartaz}[q]()
