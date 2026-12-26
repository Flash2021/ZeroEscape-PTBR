r"""Imagens do Jogo AB (escolha, votação e placar) em português -> saida\vlr_img\{00745,01625,01631,01638}"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_cartaz import *
def novo_tam(orig,a,sai):
    """grava com outra largura/altura (cabeçalho refeito)"""
    d=bytearray(open(orig,'rb').read()[:128]);h,w=a.shape[:2];struct.pack_into('<II',d,12,h,w);p=struct.unpack_from('<I',d,20)[0]
    if p:struct.pack_into('<I',d,20,w*4 if p<4096 else w*h*4)
    t=sai+'.tmp';os.makedirs(os.path.dirname(sai),exist_ok=True);open(t,'wb').write(bytes(d)+bytes(w*h*4));grava(t,a,sai);os.remove(t)
def ESC(m,en):
    # palavra comprida: corpo um pouco menor em vez de só espremer
    return dict(sx=m.sx*.86,sy=m.sy*.86,y=m.y-1.5) if en=='Ally' else {}
def preto(a):r=a.copy();r[...,:3]*=a[...,3:];r[...,3]=1;return r
def placa(rel,sai,box,en,pt,meio,mx,f):
    I=abre(rel);trans=I[20,I.shape[1]//2,3]<.01;x0,y0,x1,y1=box
    if trans:
        P=preto(I);F=P.copy();F[y0:y1,x0:x1]=[0,0,0,1];m=mede(P,F,box,en,f);B=I.copy();B[y0:y1,x0:x1,3]=0
        L=escreve(F,m,pt,x=meio,mx=mx,**ESC(m,en));q=L[y0:y1,x0:x1,:3].max(-1)/m.cor[:3].max();core=I[(I[...,3]>.97)&(I[...,1]>.9)];B[y0:y1,x0:x1,:3]=np.median(I[y0:y1,x0:x1][I[y0:y1,x0:x1,3]>.95],0)[:3];B[y0:y1,x0:x1,3]=q
    else:
        F=I.copy();F[y0:y1,x0:x1]=np.median(I[y0:y1,x1-5:x1-1],1)[:,None]
        m=mede(I,F,box,en,f);B=I.copy();B[y0:y1,x0:x1]=F[y0:y1,x0:x1];B=escreve(B,m,pt,x=meio,mx=mx,**ESC(m,en))
    print(os.path.basename(rel),pt,f'erro {m.er:.2f} eng {m.eng} nit {m.sig} aperto {m.sai[3]:.2f}');grava(rel,B,sai)
def recorte(orig,sai,en,pt,W=None,lado='e',listra=False,H=None):
    """palavra solta em fundo transparente (placar) ; listra=True: preenchimento listrado e contorno claro (tela de escolha)"""
    I=abre(orig);h,w=I.shape[:2]
    if listra:
        a=I[...,3];dentro=dist(1-(a>.6).astype(float));M=np.clip(a,0,1);cor=np.zeros((7,3));bor=np.median(I[(dentro>0)&(dentro<=1)&(a>.6)],0)[:3]
        for r in range(7):cor[r]=np.median(np.concatenate([I[y][(dentro[y]>1.6)] for y in range(r,h,7)]),0)[:3]
        P=np.ones((h,w,4),np.float32)*M[...,None];P[...,3]=1
    else:P=preto(I)
    F=np.zeros_like(P);F[...,3]=1;m=mede(P,F,(0,0,w,h),en,CLA);W=W or w;H=H or h;Z=np.zeros((H,W,4),np.float32);Z[...,3]=1;m.cor=np.ones(4,np.float32)
    x={'e':m.cx[0],'c':W/2,'d':W-(w-m.cx[2])}[lado];Z=escreve(Z,m,pt,x=x,al=lado,mx=W-3);q=Z[...,0];O=np.zeros((H,W,4),np.float32);O[...,3]=q
    if listra:
        b=dist(1-(q>.6).astype(float));O[...,:3]=np.array([cor[y%7] for y in range(H)])[:,None];t=np.clip(2-b,0,1)[...,None];O[...,:3]=O[...,:3]*(1-t)+bor*t
    else:O[...,:3]=np.median(I[I[...,3]>.95],0)[:3]
    print(os.path.basename(orig),pt,f'erro {m.er:.2f} aperto {m.sai[3]:.2f}',O.shape);novo_tam(orig,O,sai)
def dist(m):return nd.distance_transform_edt(m<.5)
def placar(rel):
    I=abre(EN+rel);J=abre(JP+rel);L=achados(I,dx=5)[-4:];B=I;cw=0
    c=L[0];meio=(c[0]+c[2])/2
    for b,en,pt in zip(L[1:],('Select','Change','Results'),('Escolha','Variação','Resultado')):
        x0=int(meio-43 if I.shape[1]>800 else meio-30);x1=int(meio+43 if I.shape[1]>800 else meio+30)
        F=fundo(I,I,(x0,b[1]-2,x1,b[3]+2),True);m=mede(I,F,(b[0]-3,b[1]-2,b[2]+3,b[3]+2),en,CLA,engs=(1,2,3,4))
        if en=='Select':sx=m.sx
        # recorte de fundo maior por causa do acento/cauda
        y0,y1=b[1]-6,b[3]+6;F=fundo(I,I,(x0,y0,x1,y1),True);B=B.copy();B[y0:y1,x0:x1]=F[y0:y1,x0:x1];B=escreve(B,m,pt,x=meio,mx=(x1-x0)-2);print(rel[-12:],pt,f'erro {m.er:.2f} aperto {m.sai[3]:.2f}')
    grava(EN+rel,B,SAI+rel)
if __name__=='__main__':
    G='01625/minigame/ABGAME/'
    for f in('betfr_01','betfr_02'):placa(EN+G+f+'.dds',SAI+G+f+'.dds',(33,20,223,102),'Betray','Trair',127,176,CLA)
    for f in('coopfr_01','coopfr_02'):placa(EN+G+f+'.dds',SAI+G+f+'.dds',(33,20,223,102),'Ally','Cooperar',127,178,CLA)
    recorte(EN+G+'bet_01.dds',SAI+G+'bet_01.dds','Betray','Trair',lado='d',listra=True)
    recorte(EN+G+'coop_01.dds',SAI+G+'coop_01.dds','Ally','Cooperar',W=112,lado='d',listra=True)
    V='01638/minigame/ABVOTE/'
    for f in('betfr_01','betfr_02'):placa(EN+V+f+'.dds',SAI+V+f+'.dds',(96,22,277,86),'Betray','Trair',185,172,NOT)
    for f in('coopfr_01','coopfr_02'):placa(EN+V+f+'.dds',SAI+V+f+'.dds',(96,22,277,86),'Ally','Cooperar',186,172,NOT)
    for A in('00745/pic/abresult/','01631/minigame/ABRESULT/'):
        placar(A+'bg_01.dds');recorte(EN+A+'bet_01.dds',SAI+A+'bet_01.dds','Betray','Trair',lado='c')
    recorte(EN+'00745/pic/abresult/coop_01.dds',SAI+'00745/pic/abresult/coop_01.dds','Ally','Cooperar',W=88)
    R=[]
    for V_ in(EN,SAI):
        for x in(G+'betfr_01',G+'betfr_02',G+'coopfr_01',G+'coopfr_02',G+'bet_01',G+'coop_01',V+'betfr_01',V+'betfr_02',V+'coopfr_01',V+'coopfr_02','00745/pic/abresult/bet_01','00745/pic/abresult/coop_01'):R.append(Image.open(V_+x+'.dds').convert('RGBA'))
    for V_ in(EN,SAI):R.append(Image.open(V_+'00745/pic/abresult/bg_01.dds').convert('RGBA').crop((0,120,480,410)));R.append(Image.open(V_+'01631/minigame/ABRESULT/bg_01.dds').convert('RGBA').crop((0,100,270,290)))
    O=Image.new('RGB',(1560,1500),(40,60,60));x=y=h=0
    for i in R:
        if x+i.width>1560:x=0;y+=h+4;h=0
        O.paste(i,(x,y),i);x+=i.width+4;h=max(h,i.height)
    O.crop((0,0,1560,y+h)).save(RAIZ+'/saida/vlr_f/t5.png')
