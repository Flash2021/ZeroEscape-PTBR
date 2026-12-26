import sys
sys.path.insert(0,'ferramentas')
from fino import *;from faz_util import folha
copias([i for i in T if T[i][0]=='png']);feitos=[]
def caixa(P): z=P[...,3]>.9;ys=np.where(z.any(1))[0];xs=np.where(z.any(0))[0];return xs[0],xs[-1]+1,ys[0],ys[-1]+1
def liso(P,m,eixo,x0,x1,y0,y1):
    """fundo sem texto: mediana por linha (eixo=1) ou por coluna (eixo=0)"""
    B=P.copy()
    if eixo==1:
        for y in range(y0,y1):
            v=~m[y,x0:x1];c=np.median(P[y,x0:x1][v],0) if v.sum()>8 else None
            if c is not None: B[y,x0:x1][~v]=c
    else:
        for x in range(x0,x1):
            v=~m[y0:y1,x]
            if v.sum(): B[y0:y1,x][~v]=np.median(P[y0:y1,x][v],0)
    return B
def aplica(P,B,F0,F1,raio):
    """letra na cor original; em volta, o mesmo halo medido por distancia"""
    D0=dist(F0);D1=dist(F1);cf=np.median(P[F0>=max(.9,np.percentile(F0[F0>.5],60))],0)
    base=B*(1-F0[...,None])+F0[...,None]*cf;df=P-base;tab=[]
    for k in range(raio*2+3):
        z=np.abs(D0-(k/2-1))<=.4;z&=F0<.35;tab.append(np.median(df[z],0) if z.sum()>5 else np.zeros(4))
    tab=np.array(tab);tab[:2]=tab[2] if len(tab)>2 else 0
    O=B*(1-F1[...,None])+F1[...,None]*cf;q=(D1+1)*2
    for c in range(4): O[...,c]+=np.interp(q,np.arange(len(tab)),tab[:,c],right=0)*(1-F1)*(D1<=raio)
    return np.clip(O,0,1)
def bota(sh,m,b,x,base): 
    F=np.zeros(sh);y=base-b;v=F[max(0,y):y+m.shape[0],x:x+m.shape[1]];v[:]=np.maximum(v,m[max(0,-y):max(0,-y)+v.shape[0],:v.shape[1]]);return F
def acha(f,lim=.45):
    z=f>lim;ys=np.where(z.sum(1)>0)[0];xs=np.where(z.any(0))[0];return xs[0],xs[-1]+1,ys[0],ys[-1]+1
def fica(P): # corrige alfa/cor pre-multiplicada
    P[...,:3]=np.minimum(P[...,:3],P[...,3:]);return P
CAB={}
def placa(branca,outros,novo,cap,base,centro=True,x0=44,larg=300,raio=5):
    """placa cinza (texto branco) define a forma; os outros estados usam a mesma, alinhada pela placa"""
    P=pre(branca);a0,a1,b0,b1=caixa(P);X0,X1,Y0,Y1=a0+x0,a1-x0,b0+7,b1-6
    f=np.zeros(P.shape[:2]);f[Y0:Y1,X0:X1]=alfa(branca,(X0,Y0,X1,Y1));f[f<.12]=0
    t=acha(f);m,b=linha(novo,cap,larg);x=round((t[0]+t[1]-m.shape[1])/2) if centro else t[0]
    F1=bota(f.shape,m,b,x,base+b0)
    for i in [branca]+outros:
        QT=pre(i);corta=QT.shape[0]-64 if QT.shape[0]>200 else 0;Q=QT[corta:];c=caixa(Q);from_=lambda q:mexe(q,c[2]-b0,c[0]-a0,Q.shape[:2]);g0,g1=from_(f),from_(F1)
        mk=nd.binary_dilation(g0>.15,iterations=raio+2);xs=(c[0]+x0-6,c[1]-x0+6)
        B=liso(Q,mk,1,*xs,c[2],c[3]);O=aplica(Q,B,g0,g1,raio);z=np.zeros(g0.shape,bool);z[c[2]:c[3],xs[0]:xs[1]]=1
        O=np.where(z[...,None],O,Q);O=np.vstack([QT[:corta],O]);O=faixa(O,i);salva(fica(O),i);feitos.append(i)
def tiraopc():
    """'OPTIONS' da placa 119 e o novo 'OPÇÕES', para as sobras do titulo nas imagens grandes"""
    f=np.zeros((64,368));f[22:52,60:310]=alfa(119,(60,22,310,52));f[f<.12]=0;t=acha(f);m,b=linha('OPÇÕES',22.5,250);return f,bota(f.shape,m,b,round((t[0]+t[1]-m.shape[1])/2),42),t
def faixa(O,i):
    if i not in(109,113,125,135): return O
    f,F1,t=tiraopc();n=40;a=O[:n,:,3];xs=np.where(a.max(0)>.3)[0];r=np.where(a.max(1)>.1)[0];n=r[-1]+1;dx=xs[0]-t[0];best=None;ap=np.pad(a,((0,0),(300,300)))
    for y in range(12,45):
        for d in(-2,-1,0,1,2):
            q=f[y:y+n];e=np.abs(q[:,t[0]-2:t[1]+2]-ap[:n,t[0]-2+dx+d+300:t[1]+2+dx+d+300]).mean()
            if best is None or e<best[0]: best=(e,y,dx+d)
    e,y,dx=best;print('sobra',i,'linhas',n,'casa em y',y,'erro',round(e,3));O=O.copy();c=np.median(O[:n][a[:n]>.95],0)
    O[:n]=0;h=min(n,64-y);F2=mexe(F1,0,dx,(64,O.shape[1]));O[:h]=F2[y:y+h,:,None]*c;return O
def mexe(q,dy,dx,sh):
    o=np.zeros(sh,q.dtype);h,w=q.shape;y0,x0=max(0,dy),max(0,dx);y1,x1=min(sh[0],h+dy),min(sh[1],w+dx);o[y0:y1,x0:x1]=q[y0-dy:y1-dy,x0-dx:x1-dx];return o

DX={}
def fileira(i,pecas):
    """fileira de opcoes: (x0,x1,texto novo) dentro da placa; None = apaga e nao muda"""
    QT=pre(i);corta=QT.shape[0]-80 if QT.shape[0]>200 else 0;Q=QT[corta:];c=caixa(Q);Y0,Y1=c[2]+9,c[3]-8;ff=np.zeros(Q.shape[:2]);L=[]
    for a,b,n in pecas:
        f=np.zeros(Q.shape[:2]);a+=c[0];b+=c[0];q=Q[Y0:Y1,a:b,:3].min(2);bg=np.median(q,1)[:,None]+.04 if n[1]=='E' else np.percentile(q,35,axis=1)[:,None]+.03
        g=np.clip((q-bg)/(q.max()-bg),0,1);g[g<.12]=0;f[Y0:Y1,a:b]=g;L.append((f,n,a,b));ff=np.maximum(ff,f)
    mk=nd.binary_dilation(ff>.12,iterations=6);O=Q.copy();B=liso(Q,mk,1,c[0]+30,c[1]-40,Y0-4,Y1+4)
    for f,(tx,al),a,b in L:
        t=acha(f);base=np.where((f>.45).sum(1)>2)[0]
        # linha de base: a ultima linha das maiusculas (1a letra)
        lab,cs=separa(f,0);base=cs[0][3];m,bb=linha(tx,22,b-a+30 if al=='C' else 330)
        d=0 if al=='E' else round((t[1]-t[0]-m.shape[1])/2);DX.setdefault(tx,d);F1=bota(f.shape,m,bb,t[0]+d,base);R=aplica(Q,B,f,F1,4);O[:,a-26:b+(20 if al=='C' else 60)]=np.where((np.maximum(mk*1.,nd.binary_dilation(F1>.05,iterations=5))>0)[:,a-26:b+(20 if al=='C' else 60),None],R[:,a-26:b+(20 if al=='C' else 60)],O[:,a-26:b+(20 if al=='C' else 60)])
    O=np.vstack([QT[:corta],O]);salva(fica(faixa(O,i)),i);feitos.append(i)
def solta(i,tx):
    Q=pre(i);f=alfa(i,(0,0,Q.shape[1],Q.shape[0]));t=acha(f,.6);lab,cs=separa(f,0,.6);m,b=linha(tx,22);F1=bota(f.shape,m,b,t[0]+DX.get(tx,round((t[1]-t[0]-m.shape[1])/2)),cs[0][3])
    salva(fica(aplica(Q,np.zeros_like(Q),f,F1,5)),i);feitos.append(i)
if __name__=='__main__':
    for b,o,n in [(23267,[23291,23287],'Começar com as memórias'),(23271,[23305,23269],'Iniciar'),(23303,[23273,23283],'Opções'),(23295,[23275],'Memórias das fugas'),(23279,[23285,23277],'Prévia'),(23301,[23289,23293],'Apagar dados salvos'),(23307,[23299],'Continuar')]: placa(b,o,n,19.6,33,**(dict(x0=34,larg=284) if b in(23267,23295) else {}))
    placa(107,[109,125],'Restaurar padrão',22,34,x0=56);placa(119,[],'OPÇÕES',22,36,x0=56)
    ve=[(36,330,('Velocidade do cursor','E')),(395,492,('BAIXA','C')),(700,790,('ALTA','C'))];ve=[(36,330,('Velocidade do cursor','E')),(398,492,('BAIXA','C')),(690,770,('ALTA','C'))]
    for i in(127,135): fileira(i,ve)
    for i in(99,131): fileira(i,[(36,330,('Pular texto','E'))])
    for i in(133,143): fileira(i,[(36,330,('Idioma das vozes','E')),(406,566,('JAPONÊS','C')),(608,745,('INGLÊS','C'))])
    for i in(105,145): fileira(i,[(36,330,('EFEITOS','E'))])
    for i in(115,129): fileira(i,[(36,330,('VOZES','E'))])
    O=faixa(pre(113),113);salva(O,113);feitos.append(113)
    for i,t in((123,'BAIXA'),(111,'ALTA'),(103,'JAPONÊS'),(139,'INGLÊS')): solta(i,t)
    # barra de controles: degrade horizontal -> fundo por coluna
    for ids,t in [((40536,40610),'arquivo'),((40548,),'menu'),((40552,40570),'acelerar'),((40556,40627),'calc.'),((40564,40608),'fluxo'),((40576,40620),'item'),((40578,40622),'salvar'),((40596,40630),'sair'),((42992,),'examinar'),((42994,),'combinar')]:
        if t in('menu','item'): continue
        for i in ids:
            Q=pre(i);zz=np.where(Q[:,60,3]>.3)[0];xz=np.where(Q[zz[0]+8,:,3]>.3)[0];c=(xz[0],xz[-1]+1,zz[0],zz[-1]+1);y0,y1=c[2]+1,c[3]-1;q=Q[y0:y1,:,:3].min(2);f=np.zeros(Q.shape[:2]);x0,x1=c[0]+20,c[1]-3
            bg=np.minimum(q[:3],q[-3:]).max(0)+.03;g=np.clip((q-bg)/(q[:,x0:x1].max()-bg),0,1);g[g<.12]=0;f[y0:y1,x0:x1]=g[:,x0:x1];z=acha(f)
            lab,cs=separa(f,0);bs=int(np.median([k[3] for k in cs]));m,b=linha(t,21.6,c[1]-6-z[0]);x=min(z[0],c[1]-6-m.shape[1]);F1=bota(f.shape,m,b,x,bs)
            B=liso(Q,nd.binary_dilation(f>.12,iterations=2),0,x0-4,c[1]-1,y0,y1);O=B*(1-F1[...,None])+F1[...,None]*np.median(Q[f>.93],0);salva(fica(O),i);feitos.append(i)
    # tela de salvar: degrade suave + linhas; ajusta polinomio por linha par/impar
    for i,t in((2527,'Clique para apagar'),(2529,'Clique para salvar'),(2541,'Clique para carregar')):
        Q=pre(i);X0,X1,Y0,Y1=140,692,70,170;q=Q[Y0:Y1,X0:X1];R=np.zeros(Q.shape[:2]);r=q[...,0];R[Y0:Y1,X0:X1]=np.clip((r-np.median(r))/(r.max()-np.median(r)),0,1);R[R<.1]=0
        mk=nd.binary_dilation(R>.1,iterations=8);ys,xs=np.mgrid[Y0:Y1,X0:X1];u=(xs-416)/280;v=(ys-120)/60;B=Q.copy();per=4
        ok=~mk[Y0:Y1,X0:X1]
        lin=np.stack([np.ones_like(u),u,u*u,u**4,v,v*v,u*u*v*v],-1)
        for ch in range(3):
            K=q[...,ch];co,*_=np.linalg.lstsq(lin[ok],K[ok],rcond=None);S_=lin@co;res=K-S_
            rr=np.array([np.median(res[y][ok[y]]) if ok[y].sum()>20 else 0 for y in range(Y1-Y0)]);w=S_+rr[:,None];B[Y0:Y1,X0:X1,ch]=np.where(ok,K,w)
        lab,cs=separa(R,0,.5);bs=cs[0][3];cap=cs[1][3]-cs[1][2];m,b=linha(t,cap,540);F1=bota(R.shape,m,b,416-m.shape[1]//2,bs);print(i,'cap',cap,'base',bs)
        salva(fica(aplica(Q,B,R,F1,6)),i);feitos.append(i)
    # legenda do fluxograma
    i=43071;Q=pre(i);f=np.zeros(Q.shape[:2]);q=Q[...,:3].min(2)
    for y0,y1 in((27,56),(69,98)):
        x0,x1=95,220;w=q[y0:y1,x0:x1];bg=w[:3].max(0)+.04;f[y0:y1,x0:x1]=np.clip((w-bg)/(w.max()-bg),0,1)
    f[f<.12]=0;B=liso(Q,nd.binary_dilation(f>.12,iterations=2),0,92,225,24,100);F1=np.zeros_like(f)
    for (y0,y1),t in (((27,56),'Bloqueado'),((69,98),'Liberado')):
        g=np.zeros_like(f);g[y0:y1]=f[y0:y1];lab,cs=separa(g,0,.5);m,b=linha(t,cs[0][3]-cs[0][2],118);F1=np.maximum(F1,bota(f.shape,m,b,cs[0][0],cs[0][3]))
    salva(fica(B*(1-F1[...,None])+F1[...,None]*np.median(Q[f>.93],0)),i);feitos.append(i)
    print(DX);folha([k for k in feitos if k>=2000 and not 23000<k<23999]+[127,113],'saida/folhas/opc.png',1);print('ok')
