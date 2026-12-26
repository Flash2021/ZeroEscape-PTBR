r"""Tabelas do Jogo AB e das penas em português -> saida\vlr_img\soltas"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_cartaz import *
def g(b,x=5,y=4):return(max(0,b[0]-x),max(0,b[1]-y),b[2]+x,b[3]+y)
def tabela_bp():
    for n in(54,165,278,371):
        I,J=par(n);B=I
        for b,en,pt in(((87,157,265,184),'Current BP','BP atual'),((101,217,257,245),'3rd round','3ª rodada'),((105,280,257,308),'4th round','4ª rodada'),((105,343,257,371),'5th round','5ª rodada'))[:{54:1,165:2,278:3,371:4}[n]]:
            B=troca(I,J,g(b),en,pt,CLA,base=B)
        solta(n,B)
def matriz():
    for n in(123,239):
        I,J=par(n);B=I;c=n==239
        for b,en,pt,mx in(((561,72,719,106),'Opponent','Adversário',400),((492,134,550,169),'Ally','Cooperar',200),((720,138,823,172),'Betray','Trair',200),((113,199,174,225),'You','Você',200),((93,258,212,285),'Partner','Parceiro',200),((299,197,360,232),'Ally','Cooperar',116),((279,259,383,293),'Betray','Trair',116)):
            B=troca(I,J,g(b),en,pt,CLA,claro=c,listras=c,base=B,mx=mx)
        solta(n,B)
def graficos():
    """309 e 415: tabelas de BP com nomes; 374: botões de voto"""
    def bloco(B,I,dx,dy):
        for b,en,pt,mx in(((258,65,316,95),'Ally','Cooperar',106),((147,111,205,142),'Ally','Cooperar',92),((354,66,453,95),'Betray','Trair',105),((128,157,221,190),'Betray','Trair',90)):
            k=0 if b[0]==128 else 2;c=(b[0]+dx-k,b[1]+dy-(k//2),b[2]+dx+k,b[3]+dy+k//2);F=I.copy()
            u=np.concatenate([I[:,c[0]-14:c[0]-5],I[:,c[2]+3:c[2]+10]],1) if en=='Ally' else I[:,455:500] if n==309 or dx==0 else I[:,20:240] if dx==243 else I[:,300:480]
            y0,y1=c[1],c[3];p=np.median(u[y0:y1],1);
            if en!='Ally':   # linha da listra tirada de um trecho vazio da mesma altura; brilho acertado pela própria célula
                p=np.percentile(I[y0:y1,c[0]:c[2]],12,1)
            F[y0:y1,c[0]:c[2]]=p[:,None];m=mede(I,F,c,en,CLA,engs=(2,));B=B.copy();B[y0:y1,c[0]:c[2]]=F[y0:y1,c[0]:c[2]];x=None if b[0]!=147 else (c[0]+c[2])/2+1
            B=escreve(B,m,pt,x=x,mx=mx,**(dict(sx=m.sx*.92,sy=m.sy*.92,y=m.y-1) if en=='Ally' else {}));print(pt,f'{m.er:.2f} aperto {m.sai[3]:.2f}')
        return B
    for n,D in((309,[(0,0)]),(415,[(0,0),(243,102),(490,203)])):
        I=par(n)[0];B=I
        for dx,dy in D:B=bloco(B,I,dx,dy)
        t=(510,22,934,58) if n==309 else(640,22,924,52);en='BP Chart for Sigma and Phi' if n==309 else 'BP Chart for Pairs';pt='Tabela de BP: Sigma e Phi' if n==309 else 'Tabela de BP: duplas'
        F=fundo(I,I,t,True);m=mede(I,F,t,en,CLA,engs=(2,));B[t[1]:t[3],t[0]:t[2]]=F[t[1]:t[3],t[0]:t[2]];B=escreve(B,m,pt,mx=t[2]-t[0]-4);print(pt,m.er,m.sai[3]);solta(n,B)
    I,J=par(374);B=I
    for b,en,pt in(((430,176,612,240),'Ally','Cooperar'),((430,330,612,394),'Betray','Trair')):
        F=fundo(I,J,b,True);m=mede(I,F,b,en,NOT);B=B.copy();B[b[1]:b[3],b[0]:b[2]]=F[b[1]:b[3],b[0]:b[2]];k=dict(sx=m.sx*.86,sy=m.sy*.86,y=m.y-1.5) if en=='Ally' else {};B=escreve(B,m,pt,x=520,mx=172,**k);print(pt,m.er,m.sai[3])
    solta(374,B)
def penas():
    I,J=par(201);B=I
    F=fundo(I,J,(190,14,770,76),False,False);m=mede(I,F,(190,14,770,76),"Apple's prison term chart",BAS,False);B=I.copy();B[14:76,190:770]=F[14:76,190:770];B=escreve(B,m,'Tabela de penas da Maçã',mx=600);print(m.er,m.eng,m.sig)
    for b,b2 in(((641,196,794,230),(448,196,612,232)),((265,362,417,397),(261,284,425,320))):
        c=g(b,4,3);F=fundo(I,J,c,False,False);m=mede(I,F,c,'Confess',BAS,False);B[c[1]:c[3],c[0]:c[2]]=F[c[1]:c[3],c[0]:c[2]];k=dict(sx=m.sx*.93,sy=m.sy*.93);B=escreve(B,m,'Confessar',mx=172,**k)
        c=g(b2,4,3);F=fundo(I,J,c,False,False);B[c[1]:c[3],c[0]:c[2]]=F[c[1]:c[3],c[0]:c[2]];B=escreve(B,m,'Calar',x=(b2[0]+b2[2])/2,y=m.y+b2[1]-b[1],**k)
    for b,pt in(((495,284,596,323),'anos'),((688,284,791,323),'anos'),((495,365,594,405),'ano'),((688,365,791,405),'anos')):B=troca(I,J,b,'years',pt,BAS,claro=False,listras=False,base=B,al='e')
    # MAÇÃ na vertical, letra embaixo de letra, como no original
    c=(176,258,232,414);F=fundo(I,J,c,False,False);B[c[1]:c[3],c[0]:c[2]]=F[c[1]:c[3],c[0]:c[2]];k=(176,262,232,298);m=mede(I,F,(178,262,226,296),'A',BAS,False);m.eng=2
    for i,ch in enumerate('Maçã'):B=escreve(B,m,ch,x=200,y=(290,320,351,400)[i],sx=m.sy*1.15,sy=m.sy)
    solta(201,B)
if __name__=='__main__':
    tabela_bp();matriz();graficos();penas()
    o=[abre(SAI+'soltas/00415.dds')[10:400],abre(SAI+'soltas/00309.dds')[10:200],abre(SAI+'soltas/00201.dds'),abre(SAI+'soltas/00374.dds')[140:420]]
    Image.fromarray((np.concatenate(o)[...,:3]*255).astype('uint8')).save(RAIZ+'/saida/vlr_f/t3.png')
