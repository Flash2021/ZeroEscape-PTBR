r"""Janelas de salvar, botão VOLTAR dos minijogos, FIM e tabela do adversário"""
import sys,os,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vlr_menus_img as mi
from vlr_cartaz import *
ARB=('C:/Windows/Fonts/arialbd.ttf',None);SOL=RAIZ+'/extraido/ze2_soltas/'
LAT={575:'VOLTAR',580:'VOLTAR',585:'VOLTAR',577:'NOTAS',579:'NOTAS',583:'NOTAS',578:'ARQ.',582:'ARQ.',584:'ARQ.',581:'REFAZER',586:'REFAZER',587:'REFAZER'}
def volta(A):
    """botões dos lados dos minijogos: normal, tocado e apagado"""
    if 'Z' not in A.L:A.L['Z']=mi.tracos(28,20,[(3.0,4.9,17.0,4.9),(17.0,4.9,3.0,22.6),(3.0,22.6,17.0,22.6)],3.1)
    if 'F' not in A.L:raise SystemExit('sem F')
    for n,t in LAT.items():
        I=abre(SOL+f'{n:05d}.dds');B=I.copy();alto=I.shape[0]>300;y0,y1=(173,215) if alto else (116,158)
        F=I[y0-3:y0].mean(0);G=I[y1:y1+3].mean(0);k=np.linspace(0,1,y1-y0)[:,None,None];B[y0:y1]=F[None]*(1-k)+G[None]*k
        m=np.abs(I-B)[y0:y1,8:112,0]>.15;ys=np.where(m.sum(1)>2)[0];cor=[np.percentile(I[y0:y1,8:112,c][m],85) for c in range(3)] if n in(575,577,582,587) else (1,1,1)
        M,top=mi.caps(A,t,ys[-1]-ys[0]+1,104);assert 20<ys[-1]-ys[0]<32,(n,ys[0],ys[-1]);solta_s(n,cola(B,M,y0+ys[0]-top,60-M.shape[1]/2,tuple(cor)))
def solta_s(n,a):grava(SOL+f'{n:05d}.dds',a,SAI+f'soltas/{n:05d}.dds')
def fim(A):
    for s in('','_on'):
        p=T+f'00744/pic/flow/badend{s}.dds';I=abre(p);B=I.copy();B[86:120,5:123]=np.percentile(I[86:120,5:123],8,1)[:,None];y=np.where((I[86:120,20:108,:3].min(-1)>.6).sum(1)>3)[0]+86;M,top=mi.caps(A,'FIM',y[-1]-y[0]+1,108)
        grava(p,cola(B,M,y[0]-top,64-M.shape[1]/2,np.percentile(I[86:120,20:108,:3].min(-1),97).repeat(3)),SAI+f'00744/pic/flow/badend{s}.dds')
def mesa():
    p='00748/pic/fighting_table/bg.dds';I=abre(EN+p);B=I
    for c,en,pt,mx in(((486,130,558,174),'Ally','Cooperar',200),((714,135,828,177),'Betray','Trair',200),((293,196,364,236),'Ally','Cooperar',116),((274,257,386,295),'Betray','Trair',116)):
        F=fundo(I,I,c,True);m=mede(I,F,c,en,CLA,engs=(2,),sigs=(.45,));B=B.copy();B[c[1]:c[3],c[0]:c[2]]=F[c[1]:c[3],c[0]:c[2]];B=escreve(B,m,pt,mx=mx);print(pt,m.er,m.sai[3])
    grava(EN+p,B,SAI+p)
def janelas():
    """SAVE DATA -> DADOS, ROOM NAME -> SALA, PLAY TIME -> TEMPO, com as letras da própria janela (S e O que faltam saem de O e D)"""
    fs=[f for f in sorted(glob.glob(T+'00743/pic/save/save_window*.dds')) if 'touch' not in f]
    ks=None
    for f in fs:
        I=abre(f);P=I.copy();P[...,:3]*=I[...,3:]
        def cobre(F,y0,y1,x0,x1,c):
            d=c-F[y0:y1,x0:x1];return np.clip(((P-F)[y0:y1,x0:x1,:2]*d[...,:2]).sum(-1)/(d[...,:2]**2).sum(-1),0,1)
        # título
        y0,y1,x0,x1=17,45,30,198;F=P.copy();F[y0:y1,x0:x1]=np.median(P[y0:y1,195:199],1)[:,None];W=np.ones(4,np.float32)
        g=lambda a,b:cobre(F,y0,y1,a,b,W)
        S,D,Aa=g(30,49),g(116,136),g(136,157);r=D[:,10:];O=np.concatenate([r[:,::-1],r],1);M=np.zeros((y1-y0,x1-x0),np.float32);L=[D,Aa,D,O,S];w=sum(q.shape[1] for q in L)+3*4;x=int(round(112-w/2))-x0
        for q in L:M[:,x:x+q.shape[1]]=np.maximum(M[:,x:x+q.shape[1]],q);x+=q.shape[1]+3
        B=P.copy();B[y0:y1,x0:x1]=F[y0:y1,x0:x1]*(1-M[...,None])+W*M[...,None]
        # etiquetas amarelas (com o brilho)
        y0,y1=12,35;F=P.copy();C=P[14:28,270:281][(P[14:28,270:281,0]>.9)];c=np.median(C,0)
        for a,b in((207,326),(533,650)):F[y0:y1,a:b]=np.median(P[37:42,a:b],0)[None]
        # separa o miolo da letra do brilho em volta: brilho = k * desfoque(miolo)
        mio=lambda m:np.clip((m-.5)*2,0,1);bri=lambda n,k,s:1-(1-n)*(1-np.clip(k*nd.gaussian_filter(np.pad(n,8),s)[8:-8,8:-8],0,1))
        if ks is None:
            m=cobre(F,y0,y1,207,326,c);n=mio(m);ks=min(((np.abs(bri(n,k,s)-m).mean(),k,s) for k in np.arange(.3,2,.1) for s in(1,1.5,2,2.5,3,4)));print('brilho',ks)
        g=lambda a,b:mio(cobre(F,y0,y1,a,b,c))
        O=g(224,235);E=g(305,317);A=g(282,293)
        # S = O sem o lado direito em cima e sem o esquerdo embaixo, com barra no meio (topo na linha 2, base na 15)
        S=O.copy();S[5:8,8:]=0;S[10:13,:3]=0;S[7:10,1:10]=np.maximum(S[7:10,1:10],O[2:5,1:10])
        gl=dict(S=S,A=A,L=g(553,563),T=g(596,606),E=E,M=g(247,258),P=g(540,551),O=O)
        for (a,b),t,x in(((207,326),'SALA',212),((533,650),'TEMPO',None)):
            w=sum(gl[ch].shape[1]+2 for ch in t)-2;x=x if x else 641-w;M=np.zeros((y1-y0,b-a),np.float32);x-=a
            for ch in t:q=gl[ch];M[:,x:x+q.shape[1]]=np.maximum(M[:,x:x+q.shape[1]],q);x+=q.shape[1]+2
            M=bri(M,*ks[1:]);B[y0:y1,a:b]=F[y0:y1,a:b]*(1-M[...,None])+c*M[...,None]
        B[...,:3]/=np.maximum(B[...,3:],1e-6);B=np.clip(B,0,1);z=I[...,3]<.004;B[z]=I[z];grava(f,B,SAI+'00743/pic/save/'+os.path.basename(f))
    print(len(fs),'janelas')
if __name__=='__main__':
    A=mi.alfabeto_ic();mi.acento(A.L);volta(A);fim(A);mesa();janelas()
    g=lambda p:Image.open(p).convert('RGBA');R=[g(SAI+'soltas/00575.dds'),g(SAI+'00744/pic/flow/badend.dds'),g(SAI+'00743/pic/escape/save.dds'),g(SAI+'00743/pic/save/save_window3.dds').crop((0,0,340,60)).resize((1360,240),0),g(SAI+'00743/pic/save/save_window12.dds').crop((400,0,728,60)).resize((1312,240),0),g(SAI+'00743/pic/save/save_window12.dds')]
    O=Image.new('RGB',(1400,900),(40,60,60));x=0
    for i in R[:3]+R[5:]:O.paste(i,(x,0),i);x+=i.width+8
    O.paste(R[3],(0,235),R[3]);O.paste(R[4],(0,490),R[4]);O.save(RAIZ+'/saida/vlr_f/z5.png')
