r"""Botões, ícones, abas e opções do VLR em português, com as letras do próprio jogo -> saida\vlr_img\00743 e 00744"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_letra import *
P=T+'00743/pic/';F=T+'00744/pic/flow/';BR=(1,1,1);feitos=[]
def sai(rel,a):
    z='00744' if rel.startswith('flow/') else '00743';grava(f'{T}{z}/pic/{rel}.dds',a,f'{SAI}{z}/pic/{rel}.dds');feitos.append(f'{z}/pic/{rel}.dds')
# ---------- ícones 112x112: letras de 77 a 98
NI=('allskip','aout','arch','flow','log','memo','save','skip','stop')
def fundo_ic(suf):
    B=np.min([abre(P+f'escape/{x}{suf}.dds') for x in NI],0)
    for y in range(72,102):B[y,7:99]=np.percentile(B[y,9:97],85,0)
    return B
def alfabeto_ic():
    B=fundo_ic('');A=Alfa()
    for x,t,a,b in(('allskip','ALLSKIP',5,101),('aout','AUTO',8,98),('arch','ARCH',8,98),('flow','FLOW',8,98),('log','LOG',8,98),('memo','MEMO',6,101),('save','SAVE',8,98),('skip','SKIP',8,98),('stop','STOP',8,98)):
        M=cob(abre(P+f'escape/{x}.dds'),B,BR)[74:102,a:b]
        if x=='allskip':continue
        # letras encostadas: corta nas posições medidas
        C=dict(aout=[(11,34),(35,52),(54,72),(73,95)],arch=[(10,32),(34,53),(55,75),(77,95)],flow=[(13,28),(30,45),(46,68),(69,95)],log=[(23,38),(39,61),(62,83)],memo=[(7,30),(33,50),(52,74),(77,99)],save=[(13,31),(32,52),(53,74),(76,93)],skip=[(22,40),(43,60),(62,66),(69,87)],stop=[(14,32),(33,50),(51,73),(76,94)])[x]
        for ch,(p,q) in zip(t,C):
            if ch not in A.L:A.L[ch]=M[:,max(0,p-1-a):q+1-a].copy()
    # NOVEL (128x128) traz o N e o E; HARD traz o D
    # tira restos do vizinho: fica só o maior pedaço de cada letra
    for ch in A.L:
        if ch!='.':
            q,k=nd.label(A.L[ch]>.12)
            if k>1:z=nd.sum(A.L[ch],q,range(1,k+1));A.L[ch]=A.L[ch]*nd.binary_dilation(q==1+int(np.argmax(z)))
    I=abre(F+'novel.dds');n=cob(I,linhas(I,4,124,2),BR);A.novel=n
    L=A.L;h=28;t=3.1
    L['N']=tracos(h,20,[(2.6,22.6,2.6,4.9),(2.6,4.9,17.2,22.6),(17.2,22.6,17.2,4.9)],t)
    import math
    arco=[(10.2+8*math.cos(q),13.75+8.85*math.sin(q)) for q in np.linspace(-math.pi/2,math.pi/2,15)]
    L['D']=tracos(h,21,[(2.6,4.9,2.6,22.6),(2.6,4.9,10.2,4.9),(2.6,22.6,10.2,22.6)]+[(*p,*q) for p,q in zip(arco,arco[1:])],t)
    L['X']=tracos(h,21,[(2.8,4.9,18,22.6),(18,4.9,2.8,22.6)],t)
    L['.']=tracos(h,7,[(3.4,22.4,3.4,22.4)],4.2)
    q=np.pad(L['O'],((0,0),(0,1)));L['Q']=np.maximum(q,tracos(h,q.shape[1],[(q.shape[1]*.60,17.2,q.shape[1]*.86,24)],t))
    return A
ICO={'allskip':'TUDO','arch':'ARQ.','flow':'FLUXO','log':'HIST.','memo':'NOTAS','save':'SALVAR','skip':'PULAR','stop':'MANUAL'}
def icones():
    A=alfabeto_ic()
    for x,t in ICO.items():
        W=palavra(A.L,t,1.6,pares={'AU':-1,'LV':-3,'VA':-4,'AR':0,'TA':-3,'UD':1,'LU':0})
        if W.shape[1]>91:W=esc(W,91,W.shape[0])
        for s in('','_touch'):
            I=abre(P+f'escape/{x}{s}.dds');B=fundo_ic(s);B[:72]=I[:72];B[102:]=I[102:];B[:,:6]=I[:,:6];B[:,101:]=I[:,101:]
            sai(f'escape/{x}{s}',cola(B,W,74,(106-W.shape[1])/2,BR))
    return A
# ---------- botões grandes
def fundo_bt(I,a,b,ponto=False):
    if not ponto:
        B=I.copy();c=I[:,65:68] if (a,b)==(68,239) else I[:,b+1:b+5];B[:,a:b]=np.median(c,1)[:,None];return B
    # estampa de bolinhas: repete as colunas limpas da esquerda (a=1a limpa, b=fim do texto)
    x0,x1=10,a;y=slice(8,60);best=min((np.abs(I[y,b:b+40,:3]-I[y,x0+((np.arange(b,b+40)-x0-f)%p),:3]).mean(),p,f) for p in range(8,min(40,x1-x0)+1) for f in range(p))
    e,p,f=best;assert e<.02,best;B=I.copy();c=np.arange(a,b);B[:,a:b]=I[:,x0+((c-x0-f)%p)];return B
def base(M,a,b,alvo=50):
    """tira o ruído do fundo e põe a linha de base sempre na mesma altura"""
    M=np.clip((M-.2)/.74,0,1);n,k=nd.label(M>.05);tam=nd.sum(np.ones(M.shape),n,range(k+1));M=np.where(tam[n]>=9,M,0);y=np.where((M[14:60,a:b]>.5).sum(1)>2)[0][-1]+14;return nd.shift(M,(alvo-y,0),order=0)*1.
def alfabeto_bt():
    A={}
    def pega(f,a,b,C,t,h=None):
        I=abre(P+f+'.dds');M=cob(I,fundo_bt(I,a,b,f in('item/kumiawaseru','item/yameru')),BR)
        M=base(M,C[0][0],C[-1][1])
        for ch,(p,q) in zip(t,C):
            if ch not in A:A[ch]=np.pad(M[:,p-1:q+1],((0,0),(1,1)))
    pega('item/siraberu',74,232,[(76,98),(99,117),(120,139),(143,171),(176,180),(185,204),(208,229)],'Examine')
    pega('item/kumiawase',68,239,[(70,97),(100,122),(125,153),(157,178),(181,186),(191,210),(214,236)],'Combine')
    pega('item/yameru',52,190,[(57,83),(86,106),(109,128),(132,152),(155,176),(181,185)],'Cancel')
    pega('item/kumiawaseru',60,188,[(65,88),(90,111),(116,120),(123,144),(148,168),(170,183)],'Select')
    I=abre(P+'item/modoru.dds');M=cob(I,fundo_bt(I,96,226),BR);n,k=nd.label(M[12:60,96:226].max(0)>.12);S=[(q[0].start+96,q[0].stop+96) for q in nd.find_objects(n)];assert len(S)==6,S
    M=base(M,S[0][0],S[-1][1])
    for ch,(p,q) in zip('Return',S):A.setdefault(ch,M[:,p-1:q+1].copy())
    return A
def botoes():
    A=alfabeto_bt();cap=np.where(A['C'].max(1)>.5)[0];t=3.7
    y0,y1=cap[0]+t/2,cap[-1]+1-t/2
    A['V']=tracos(72,29,[(3,y0,14.5,y1),(26,y0,14.5,y1)],t)
    def faz(f,txt,a,b,cx,ponto=False,sufs=('','_touch'),mx=None):
        W=palavra(A,txt,3.0,pares={'Vo':-5,'lt':0,'ta':-1,'ar':0,'ir':1})
        if mx and W.shape[1]>mx:W=esc(W,mx,W.shape[0])
        for s in sufs:
            I=abre(P+f+s+'.dds') if not f.startswith('flow/') else abre(F+f[5:]+s+'.dds');B=fundo_bt(I,a,b,ponto);m=cob(I,B,BR);ym=np.where((m[14:58,cx-30:cx+30]>.5).sum(1)>2)[0][-1]+14-50-(2 if f=='save/game_end' else 0);w=nd.shift(W,(ym,0),order=0)[:I.shape[0]]
            sai(f+s,cola(B,w,0,cx-W.shape[1]/2,BR))
    for f in('item/modoru','log/modoru','save/modoru','flow/modoru'):faz(f,'Voltar',96,226,163)
    for f in('archive/modoru','memo/modoru'):faz(f,'Voltar',88,214,152)
    faz('item/kumiawase','Combinar',68,239,154,mx=170);faz('item/kumiawaseru','Combinar',52,196,124,True)
    faz('item/siraberu','Examinar',74,232,152,mx=158);faz('item/yameru','Cancelar',50,200,124,True)
    faz('save/game_end','Sair',84,164,124,sufs=('','_on','_touch'))
    return A
# ---------- caixa-alta em outros tamanhos (mesma fonte dos ícones: altura 22 = maiúscula inteira, linhas 3..25 da célula)
def acento(L):
    """Á e Í: agudo em traço redondo, como o resto da fonte (célula com 8 linhas a mais em cima)"""
    # J: o U sem a parte de cima da perna esquerda e um pouco mais estreito
    u=L['U'];m=u.shape[1]//2;j=np.concatenate([u[:,:m-2],u[:,m+2:]],1);h=m-2;q=np.where(u[12]>.5)[0][0];j[:18,:h]=0
    L['J']=np.maximum(j,tracos(j.shape[0],j.shape[1],[(q+1.6,18.2,q+1.6,18.2)],3.0))
    for b,c in(('A','Á'),('I','Í')):
        g=np.pad(L[b],((8,0),(0,0) if b=='A' else (2,3)));m=g.shape[1]/2;L[c]=np.maximum(g,tracos(g.shape[0],g.shape[1],[(m-1.2,7.6,m+2.0,3.0)],2.7))
def caps(A,txt,cap,mx=None,esp=1.6):
    L=A.L;alto=any(c in 'ÁÍ' for c in txt);D={c:(L[c] if L[c].shape[0]==36 or not alto else np.pad(L[c],((8,0),(0,0)))) for c in set(txt) if c!=' '}
    W=palavra(D,txt,esp,espaco=9,pares={'AU':-1,'LV':-3,'VA':-4,'TA':-3,'FÁ':-3,'FA':-3,'UD':1});k=cap/22;w=W.shape[1]*k
    M=esc(W,min(w,mx or w),W.shape[0]*k)
    if k>1.05:M=np.clip((M-.5)*1.35+.5,0,1)
    return M,(3+(8 if alto else 0))*k      # máscara e distância do topo até a maiúscula
def perfil(D,V,n=14):
    """valor mediano por distância da borda da letra"""
    return np.array([np.median(V[(D>k)&(D<=k+1)],0) if ((D>k)&(D<=k+1)).sum()>3 else np.zeros(V.shape[1:]) for k in range(n)])
def dist(M):return nd.distance_transform_edt(M<.5)
def letreiros(A):
    for x,t,a in(('allskip_s','TUDO',100),('skip_s','PULAR',55),('stop_s','MANUAL',66)):
        I=abre(P+f'escape/{x}.dds');B=I.copy();B[:,:a]=0;c=I[...,:3].min(-1)*I[...,3];y=np.where((c[:,:a]>.5).sum(1)>2)[0];cap=y[-1]-y[0]+1
        M,top=caps(A,t,cap,a-6);Z=np.zeros(I.shape[:2],np.float32);X=a-2-M.shape[1];yy=int(round(y[0]-top));r0=max(0,yy);Z[r0:yy+M.shape[0],X:X+M.shape[1]]=M[r0-yy:][:Z.shape[0]-r0]
        esc_=I[...,3]>.9;cor=np.median(I[(I[...,3]>.6)&(I[...,:3].max(-1)<.35)],0)[:3];assert cor.max()<1,x
        g=np.asarray(Image.fromarray((np.pad(Z,0)*255).astype('uint8')).resize((Z.shape[1]*4,Z.shape[0]*4),Image.BICUBIC))>127
        d=nd.distance_transform_edt(~g).reshape(Z.shape[0],4,Z.shape[1],4).mean((1,3))/4;O=np.clip(2.4-d,0,1)
        B=cola(cola(B,O*(Z.shape and 1.),0,0,cor),Z,0,0,BR);sai('escape/'+x,B)
def abas(A):
    CX={'file':(3,170),'help':(537,704),'pass':(181,348),'secret':(360,527)};TX={'file':'DOCS','help':'AJUDA','pass':'SENHAS','secret':'SECRETO'}
    for x,(a,b) in CX.items():
        I=abre(P+f'archive/{x}.dds');B=I.copy();c=I[:50,a:b,:3].min(-1);q=np.where((c[10:44]>.9).sum(0)>1)[0];x0,x1=q[0]+a-2,q[-1]+a+3
        y=np.where((c[8:46]>.9).sum(1)>2)[0]+8;B[8:46,x0:x1]=np.median(np.concatenate([I[8:46,min(a+8,x0-4):x0-1],I[8:46,x1+1:max(b-8,x1+4)]],1),1)[:,None]
        M,top=caps(A,TX[x],y[-1]-y[0]+1,150);sai(f'archive/{x}',cola(B,M,y[0]-top,(a+b)/2-M.shape[1]/2,BR))
def dificuldade(A):
    # texto amarelo com brilho laranja: cor e brilho copiados do original por distância da letra
    def troca(I,fundo,box,txt,cap,cy,mx,modelo):
        x0,x1,y0,y1=box;R=I[y0:y1,x0:x1];Y=np.clip(np.abs(R-fundo[y0:y1,x0:x1])[...,:3].max(-1),0,1);B=fundo.copy();M,top=caps(A,txt,cap,mx);Z=np.zeros(I.shape[:2],np.float32)
        yy=int(round(cy-cap/2-top));X=int(round((x0+x1)/2-M.shape[1]/2));Z[yy:yy+M.shape[0],X:X+M.shape[1]]=M
        if isinstance(modelo,str):
            m=np.zeros(I.shape[:2],bool);m[y0:y1,x0:x1]=(R[...,0]>.85)&(R[...,1]>.6)&(R[...,2]<.4);cor=np.median(I[m],0)[:3];d=dist(m.astype(float));q=np.zeros_like(m);q[y0:y1,x0:x1]=True
            pr=[]
            for k in range(1,6):
                s=q&(d>k-.5)&(d<=k+.5);dif=(I[s]-fundo[s])[:,:3];pr.append(np.median(dif,0) if s.sum()>4 else np.zeros(3))
            pr=np.array([pr[0]*1.0]+pr+[np.zeros(3)]);D=dist(Z);add=np.stack([np.interp(D,range(7),pr[:,c],right=0) for c in range(3)],-1);B[...,:3]=np.clip(B[...,:3]+add,0,1)
        else:cor=modelo
        return cola(B,Z,0,0,cor)
    for s in('','_touch'):
        for x in('easy','hard'):
            I=abre(P+f'escape/{x}{s}.dds');B=I.copy()
            for y0,y1 in((12,49),(60,92)):
                B[y0:y1,6:98]=np.where(True,np.median(np.concatenate([I[y0:y1,5:8],I[y0:y1,97:100]],1),1)[:,None],0)
            h=I[18:42,10:96];cH=np.median(I[18:42,20:22].reshape(-1,4),0)
            def cor_letra(y0,y1):
                R=I[y0:y1,8:98,:3].reshape(-1,3);F=B[y0:y1,8:98,:3].reshape(-1,3);e=np.abs(R-F).max(1);return np.median(R[e>np.percentile(e,88)],0)
            C=troca(I,B,(6,99,14,48),'DIFÍCIL',19,32,86,'brilho' if x=='hard' else cor_letra(18,44));C2=troca(I,C,(6,99,60,92),'FÁCIL',19,77,86,'brilho' if x=='easy' else cor_letra(62,90))
            sai(f'escape/{x}{s}',C2)
    for x,t in(('easy','FÁCIL'),('hard','DIFÍCIL')):
        I=abre(F+x+'.dds');B=I.copy();
        for y in range(5,30):B[y,7:95]=np.median(np.concatenate([I[y,5:8],I[y,94:97]]),0)
        # a curva do reflexo: mínimo dos dois botões
        B2=np.minimum(abre(F+'easy.dds'),abre(F+'hard.dds'));q=np.abs(B2-B)[...,:3].max(-1)<.0;B=np.where(q[...,None],B2,B)
        sai('flow/'+x,troca(I,B,(7,95,4,31),t,17,18.5,84,'brilho'))
def fluxo(A):
    for x,t in(('esc','FUGA'),('novel','ROMANCE')):
        for s in('','_on'):
            I=abre(F+x+s+'.dds');B=I.copy();y0,y1=84,120;c=I[y0:y1,:,:3].min(-1);B[y0:y1,5:123]=np.percentile(I[y0:y1,5:123],8,1)[:,None]
            y=np.where((cob(I,B,BR)[86:120,20:108]>.6).sum(1)>3)[0]+86;M,top=caps(A,t,y[-1]-y[0]+1,108);sai(f'flow/{x}{s}',cola(B,M,y[0]-top,64-M.shape[1]/2,BR))
def opcoes():
    L={};h=40
    for x,t in(('normal_off','NORMAL'),('high_off','FAST'),('low_off','SLOW'),('english_off','ENGLISH'),('japanese_off','JAPANESE')):
        I=abre(P+f'options/{x}.dds');M=I[...,3]/I[...,3].max();n,k=nd.label(M.max(0)>.06);S=[(q[0].start,q[0].stop) for q in nd.find_objects(n)];
        if len(S)!=len(t):continue
        for ch,(a,b) in zip(t,S):L.setdefault(ch,M[:,max(0,a-1):b+1].copy())
    o=L['O'];p=L['P'];cap=np.where(p.max(1)>.5)[0];w=o.shape[1];st=p[:,:5];oy=np.where(o.max(1)>.5)[0];r=(oy[-1]-oy[0]-2)/2;cy=(oy[-1]+oy[0]+1)/2;W_=w-3;cx=W_-2.4-min(r,W_*.5)
    ar=[(cx+(W_-2.4-cx)*np.cos(q),cy+r*np.sin(q)) for q in np.linspace(-np.pi/2,np.pi/2,15)]
    L['D']=tracos(h,W_,[(2.6,cy-r,2.6,cy+r),(2.6,cy-r,cx,cy-r),(2.6,cy+r,cx,cy+r)]+[(*p_,*q_) for p_,q_ in zip(ar,ar[1:])],2.6)
    def ac(b,tr):
        g=L[b].copy();m=g.shape[1]/2-.2;q=cap[0]-2.2;d=min(3.4,q-1.6);S=[(m-1.4,q,m+1.8,q-d)] if tr=='a' else [(m-3.4,q,m,q-d),(m,q-d,m+3.4,q)];print('acento',cap[0],d);return np.maximum(g,tracos(h,g.shape[1],S,2.2))
    L['Á']=ac('A','a');L['Ê']=ac('E','c')
    for x,t in(('high','RÁPIDO'),('low','LENTO'),('english','INGLÊS'),('japanese','JAPONÊS')):
        for s in('_off','_on'):
            I=abre(P+f'options/{x}{s}.dds');W=palavra(L,t,3.0,pares={'ÁP':-1,'AP':-1,'LE':-1,'RÁ':-1});Z=np.zeros(I.shape[:2],np.float32);mx=I.shape[1]-14
            if W.shape[1]>mx:W=esc(W,mx,h)
            X=(I.shape[1]-W.shape[1])//2-(2 if x in('high','low') else 0);Z[:,X:X+W.shape[1]]=W;O=np.zeros_like(I)
            if s=='_off':
                c=np.median(I[I[...,3]>.9*I[...,3].max()],0);O[...,:3]=c[:3];O[...,3]=Z*c[3]
            else:
                m=(I[...,:3].min(-1)>.8)&(I[...,3]>.9);d=dist(m.astype(float));pr=perfil(d,I,14);D_=dist(Z);G=np.stack([np.interp(D_,np.arange(14)+1,pr[:,c],right=0) for c in range(4)],-1);cz=np.median(I[(I[...,3]>.2)&(I[...,3]<.7)],0)[:3];G[...,:3]=cz;O=cola(G,Z,0,0,BR)
            sai(f'options/{x}{s}',O)
def notas(A):
    for s in('','_touch'):
        I=abre(P+f'archive/memo{s}.dds');B=fundo_bt(I,86,206);y=np.where((cob(I,B,BR)[10:56,86:206]>.6).sum(1)>5)[0]+10;M,top=caps(A,'NOTAS',y[-1]-y[0]+1,122);sai(f'archive/memo{s}',cola(B,M,y[0]-top,150-M.shape[1]/2,BR))
if __name__=='__main__':
    A=icones();botoes();acento(A.L);letreiros(A);abas(A);dificuldade(A);fluxo(A);opcoes();notas(A)
    from vlr_folhas import folha
    L=[x for x in feitos if not any(k in x for k in('modoru','kumi','yameru','game_end'))][16:]+['00743/pic/item/siraberu.dds']
    print(len(feitos),folha([SAI+x for x in L if 'archive/' not in x or 'memo' in x],'saida/vlr_f/n7.png',W=1000,mh=200))
    o=Image.new('RGB',(720,224),(70,70,90))
    for k,t in enumerate(('file','help','pass','secret')):
        im=Image.open(SAI+f'00743/pic/archive/{t}.dds').convert('RGBA').crop((0,0,712,54));o.paste(im,(0,k*56),im)
    o.save('saida/vlr_f/n8.png')
