r"""Diagramas do tempo, caixa do gato, tabela de pH, monitor, cartaz e finais -> saida\vlr_img\soltas"""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_cartaz import *
SOL=RAIZ+'/extraido/ze2_soltas/';ARI=('C:/Windows/Fonts/arial.ttf',None);LCA=(FL+'LibreCaslon.ttf',[560])
def copia(B,F,c,dx,dy):
    """cobre a caixa c com o trecho de F deslocado (dx,dy), acertando o brilho pela borda"""
    x0,y0,x1,y1=c;P=F[y0+dy:y1+dy,x0+dx:x1+dx].copy();B=B.copy();a=B[y0:y1,x0:x1,:3];bo=np.r_[a[:,0],a[:,-1]]-np.r_[P[:,0,:3],P[:,-1,:3]]
    P[...,:3]+=np.median(bo,0);w=np.ones((y1-y0,x1-x0));w[0]=w[-1]=.5;w[:,0]=w[:,-1]=.5;w=w[...,None];B[y0:y1,x0:x1]=B[y0:y1,x0:x1]*(1-w)+P*w;return np.clip(B,0,1)
def contorno(B,m,pt,cor,gr,mole,opac=1,**k):
    """contorno/halo antes da letra"""
    e,s=m.eng,m.sig;m.eng=e+gr/m.sy;m.sig=mole;a=risca(pt,m.f,m.tam,e)[0];C=escreve(B,m,pt,cor=cor,opac=opac,**k);m.eng,m.sig=e,s;return C
def diagramas():
    L=par(48)[0]
    for n in(48,158,170,271,284,382,479):
        I,J=par(n);B=I
        for c,en,pt in(((410,101,558,133),'Rhizome 9','Rizoma 9'),((398,191,562,227),'(45 Years)','(45 anos)'),((365,337,594,372),'Nevada Test Site','Centro de simulação')):
            if pt=='(45 anos)' and n not in(158,271):continue
            x0,y0,x1,y1=c
            if pt=='(45 anos)':F=I.copy();F[y0:y1,x0:x1]=L[y0:y1,x0:x1]
            else:
                bord=np.r_[np.arange(x0,x0+6),np.arange(x1-6,x1)];best=None
                for y in range(166,240-(y1-y0)):
                    for dx in range(-8,9):
                        d=np.abs(L[y:y+y1-y0,bord+dx,:3]-I[y0:y1,bord,:3]).mean()+(.0 if dx==0 else .02)
                        if best is None or d<best[0]:best=(d,dx,y)
                F=I.copy();F[y0:y1,x0:x1]=L[best[2]:best[2]+y1-y0,x0+best[1]:x1+best[1]];
                if n==48:print(best)
            m=mede(I,F,c,en,CLA,engs=(1,2),sigs=(.35,.5));m.cor=np.array([1,1,1,1.]);B=B.copy();B[y0:y1,x0:x1]=F[y0:y1,x0:x1];B=contorno(B,m,pt,(0,0,0,1),1.6,1.0,.85);B=escreve(B,m,pt)
        solta(n,B)
def gato():
    I,J=par(235);B=I.copy()
    for c in((425,4,545,64),(405,104,958,174),(262,334,616,404)):
        x0,y0,x1,y1=c;s=(slice(y0,y1),slice(x0,x1));t=[]
        for a in(I,J):t.append(nd.binary_dilation(a[s][...,:3].min(-1)>.62,iterations=9))
        P=np.where(t[0][...,None],J[s][...,:3],I[s][...,:3]);am=t[0]&t[1];P=cv2.inpaint((P*255).astype(np.uint8),am.astype(np.uint8),7,cv2.INPAINT_TELEA).astype(np.float32)/255;B[s]=np.concatenate([P,I[s][...,3:]],-1)
    F=B.copy()
    for c,en,pt,al,x in(((425,4,545,64),'Cat','Gato','e',None),((405,104,958,174),'Radioactive Material','Material radioativo','d',None),((262,334,616,404),'Poison Gas','Gás venenoso','d',None)):
        P=F.copy();P[...,:3]=0;Q=I.copy();Q[...,:3]=np.where(I[...,:3].min(-1,keepdims=True)>.35,I[...,:3],0);m=mede(Q,P,c,en,(NOT[0],[650]),engs=(0,1,2,3));m.cor=np.ones(4);x=m.cx[0] if al=='e' else m.cx[2];B=contorno(B,m,pt,(0,0,0,1),4.2,.6,x=x,al=al);B=escreve(B,m,pt,x=x,al=al);print(pt,m.er,m.sai)
    solta(235,B)
def ph():
    I=par(855)[0];B=I
    for c,en,pt,al,dy in(((90,257,270,292),'NEUTRAL','NEUTRO','c',-60),((125,44,238,74),'BASE','ALCALINO','c',-22),((128,466,232,500),'ACID','ÁCIDO','c',0),((514,148,756,184),'Ionized Water','Água alcalina ionizada','e',40),((514,253,776,289),'Drinking Water','Água potável','e',40),((514,412,808,450),'Beauty Products','Loção de beleza','e',40)):
        if pt=='ALCALINO':F=I.copy();F[44:74,125:238]=I[76+20:106+20,240:301].mean(1)[:,None].mean(0);F=copia(I,I,c,-60 if 0 else 330,0)
        else:F=copia(I,I,c,130 if dy==0 else 0,dy)
        m=mede(I,F,c,en,ARI,False);B=B.copy();x0,y0,x1,y1=c;B[y0:y1,x0:x1]=F[y0:y1,x0:x1];B=escreve(B,m,pt,x=m.cx[0] if al=='e' else None,al=al,mx=370 if al=='e' else 176);print(pt,m.er,m.sai[3])
    solta(855,B)
def monitor():
    I,J=par(858);B=I
    for c,en,pt in(((5,146,955,220),'A=White powder in medicine bottle','A=Pó branco no frasco de remédio'),((8,270,260,334),'B=Water','B=Água')):
        F=fundo(I,I,c,True);
        if pt[0]=='A':F[c[1]:c[3],c[0]:c[2]]=np.median(I[c[1]:c[3],944:955],1)[:,None]
        else:F[c[1]:c[3],c[0]:c[2]]=np.median(I[c[1]:c[3],262:400],1)[:,None]
        m=mede(I,F,c,en,ARI,engs=(0,1,2));B=B.copy();B[c[1]:c[3],c[0]:c[2]]=F[c[1]:c[3],c[0]:c[2]];B=escreve(B,m,pt,x=m.cx[0],al='e',mx=940);print(pt,m.er,m.sai[3])
    solta(858,B)
def finais():
    for n in(116,128,141,187,379,387,402,427,447,107,167,212):
        V=EN if n not in(107,167,212) else SOL;I=abre(V+f'{n:05d}.dds');B=I.copy();P=np.zeros_like(I);P[...,3]=1
        a=I[470:544,:,:3].max(-1);col=np.where(a.max(0)>.5)[0];D=col[-1]
        if n in(167,212,107):
            en,pt={107:('ALTERNATIVE ; END','ALTERNATIVA ; FINAL'),167:('END or BEGINNING','FIM ou COMEÇO'),212:('TO BE CONTINUED...','CONTINUA...')}[n];c=(int(col[0])-8,470,int(D)+9,544);m=mede(I,P,c,en,LCA,engs=(0,1,2,3));B[470:544,:,:3]=0;B=escreve(B,m,pt,x=m.cx[2],al='d')
        else:
            # END = último grupo depois do maior vão
            v=np.diff(col);k=np.where(v>12)[0];x=int(col[k[-1]+1]);c=(x-6,470,int(D)+9,544);m=mede(I,P,c,'END',LCA,engs=(0,1,2,3));T=P.copy();T=escreve(T,m,'FINAL',x=m.cx[2],al='d');novo=m.sai[0];d=int(round(x-novo));B[470:544,:,:3]=0;B[470:544,:x-6-d,:3]=I[470:544,d:x-6,:3];B[...,:3]=np.maximum(B[...,:3],T[...,:3])
        print(n,m.er,m.eng);grava(V+f'{n:05d}.dds',B,SAI+f'soltas/{n:05d}.dds')
if __name__=='__main__':
    diagramas();gato();ph();monitor();finais()
    A=lambda n:abre(SAI+f'soltas/{n:05d}.dds')[...,:3]
    q=[np.concatenate([A(158),A(235)],1),np.concatenate([A(855),A(858)],1),np.concatenate([A(116)[460:],A(141)[460:]],1),np.concatenate([A(107)[460:],A(167)[460:]],1),np.concatenate([A(212)[460:],A(402)[460:]],1)]
    Image.fromarray((np.concatenate(q)*255).astype('uint8')).resize((1600,int(sum(i.shape[0] for i in q)*1600/1920)),1).save(RAIZ+'/saida/vlr_f/t6.png')
