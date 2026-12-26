"""alfabeto fino (opcoes/titulo/controles) tirado das artes do jogo, em alta resolucao (8 px por px de 'opcoes', maiuscula = 22 px)"""
import sys
sys.path.insert(0,'ferramentas');from botoes import *
S=8;CAP=22
def alfa(i,box,alvo=1.):
    """cobertura do texto claro sobre fundo liso na horizontal"""
    a=pre(i)[box[1]:box[3],box[0]:box[2]];g=a[...,:3].min(2);tr=a[...,3].min()<.3
    b=np.zeros((g.shape[0],1)) if tr else np.percentile(g,50,axis=1)[:,None]+.04
    m=g.max();return np.clip((g-b)/(m-b),0,1)
def separa(f,n,lim=.28):
    lab,k=nd.label(f>lim,structure=np.ones((3,3)));L=[]
    for q,s in enumerate(nd.find_objects(lab),1):
        if (lab[s]==q).sum()>=4: L.append([s[1].start,s[1].stop,s[0].start,s[0].stop,[q]])
    L.sort();o=[]
    for a in L:
        if o and min(a[1],o[-1][1])-max(a[0],o[-1][0])>=.6*min(a[1]-a[0],o[-1][1]-o[-1][0]): p=o[-1];o[-1]=[min(p[0],a[0]),max(p[1],a[1]),min(p[2],a[2]),max(p[3],a[3]),p[4]+a[4]]
        else: o.append(a)
    return lab,o
FN={};DIAG=[]
def colhe(i,box,texto,cap=None,quais=None):
    f=alfa(i,box);t=texto.replace(' ','')
    for lim in(.28,.4,.5,.6,.7,.8):
        lab,L=separa(f,len(t),lim)
        if len(L)==len(t): break
    if len(L)!=len(t): DIAG.append((i,texto,len(L),len(t),[l[:2] for l in L]));return
    hs=[l[3] for l,c in zip(L,t) if c not in 'gpqyj'];base=int(np.median(hs));cp=[base-l[2] for l,c in zip(L,t) if c.isupper() or c in 'bdhkl'];c0=cap or np.median(cp)
    dd,(iy,ix)=nd.distance_transform_edt(lab==0,return_indices=True);own=lab[iy,ix]
    for l,c in zip(L,t):
        if c in FN or (quais and c not in quais): continue
        m=np.isin(own,l[4])&(dd<2.5);x0,x1,y0,y1=max(0,l[0]-2),l[1]+2,max(0,l[2]-2),l[3]+2
        g=np.pad((f*m)[y0:y1,x0:x1],1);k=S*CAP/c0
        h=Image.fromarray((g*255).astype('uint8')).resize((round(g.shape[1]*k),round(g.shape[0]*k)),Image.BICUBIC)
        h=nd.gaussian_filter(np.asarray(h)/255.,k*.28);h=np.clip((h-.47)*6+.5,0,1);xs=np.where(h.max(0)>.5)[0];h=h[:,xs[0]:xs[-1]+1]
        FN[c]=(h,round((y0-1-base)*k))
def pinta(ps,w,h,larg):
    im=Image.new('L',(w,h));d=ImageDraw.Draw(im);d.line(ps,fill=255,width=larg,joint='curve')
    for x,y in(ps[0],ps[-1]): d.ellipse((x-larg/2,y-larg/2,x+larg/2,y+larg/2),fill=255)
    return np.asarray(im)/255.
def monta_acentos():
    T_=int(2.35*S)
    def sobre(ch,base,m,dy,topo=None):
        g,t=FN[base];tt=np.where(g.max(1)>.5)[0][0]+t
        if base=='i': # tira o pingo
            r=np.where(g.max(1)>.5)[0];v=np.where(np.diff(r)>1)[0];corte=r[v[0]]+1;g=g.copy();g[:corte+2]=0;tt=t+r[v[0]+1]
        gx=(g.shape[1]-m.shape[1])//2;tm=tt-dy-m.shape[0]
        FN[ch]=cola(g,t,m,tm,gx)
    ag=pinta([(8,38),(34,10)],46,48,T_);ci=pinta([(8,40),(34,10),(60,40)],70,50,T_);x=np.linspace(0,1,40);ti=pinta([(8+76*q,24-11*np.sin(2*np.pi*q)*(1)) for q in x],94,48,int(T_*.92))
    for a,b,m in(('á','a',ag),('é','e',ag),('ó','o',ag),('ã','a',ti),('õ','o',ti),('ê','e',ci)): sobre(a,b,m,12)
    for a,b,m in(('Õ','O',ti),('Ê','E',ci),('Á','A',ag),('Ã','A',ti)): sobre(a,b,m,6)
    for a,b in(('ç','c'),('Ç','C')):
        g,t=FN[b];m=pinta([(24,0),(20,14),(32,16),(38,26),(30,38),(12,36)],50,48,int(T_*.8));FN[a]=cola(g,t,m,-4,(g.shape[1]-44)//2)
    c=FN['x'][0].shape[1] if 'x' in FN else 90;w=88;h=128;m=np.maximum(np.maximum(pinta([(6,9),(80,9)],w,h,T_),pinta([(8,h-10),(82,h-10)],w,h,T_)),pinta([(78,12),(10,h-12)],w,h,T_));FN['z']=(m,-h);w=112;h=176;m=np.maximum(np.maximum(pinta([(12,9),(100,9)],w,h,T_),pinta([(10,h-10),(103,h-10)],w,h,T_)),pinta([(98,12),(12,h-12)],w,h,T_));FN['Z']=(m,-h);FN['.']=(np.pad(np.ones((21,21)),1),-22)
def linha(tx,cap,larg=None,esp=1.):
    """cobertura do texto com maiuscula de `cap` px; devolve (mascara, base)"""
    x=0;G=[];ant=None;alvo=36
    for c in tx:
        if c==' ': x+=int(11.5*S);ant=None;continue
        g,t=FN[c]
        if ant is not None:
            a,ta=ant;t0=max(t,ta);t1=min(t+g.shape[0],ta+a.shape[0])
            if t1-t0>20:
                da=a[t0-ta:t1-ta]>.5;dg=g[t0-t:t1-t]>.5
                ra=np.where(da.any(1),np.argmax(da[:,::-1],1),60);rg=np.where(dg.any(1),np.argmax(dg,1),60)
                s=np.minimum(ra+rg,46);x+=int(np.clip(alvo-(.55*s.mean()+.45*s.min())+2,-14,38))
            else: x+=16
        G.append((x,g,t));x+=g.shape[1];ant=(g,t)
    top=min(t for _,_,t in G);bot=max(t+g.shape[0] for _,g,t in G);k=cap/CAP/S;kx=k
    if larg and x*k>larg: kx=larg/x
    # base alinhada a pixel inteiro
    acima=int(np.ceil(-top*k))+1;abaixo=int(np.ceil(bot*k))+1;H=round((acima+abaixo)/k);o=np.zeros((H,x+2*S));b=round(acima/k)
    for X,g,t in G: v=o[b+t:b+t+g.shape[0],X+S:X+S+g.shape[1]];np.maximum(v,g[:v.shape[0]],out=v)
    n=(int(np.ceil(o.shape[1]*kx)),acima+abaixo);r=np.asarray(Image.fromarray((o*255).astype('uint8')).resize(n,Image.BOX if k<.13 else Image.LANCZOS))/255.
    xs=np.where(r.max(0)>.2)[0];return r[:,xs[0]:xs[-1]+1],acima
for i,b,t in [(107,(60,6,380,44),'Reset to Default'),(99,(45,6,330,58),'Skip Text'),(127,(45,6,330,58),'Cursor Speed'),(143,(45,20,330,66),'Spoken Language'),(101,(45,20,200,60),'BGM'),(145,(45,20,200,60),'SFX'),(129,(45,8,200,50),'VOICE'),(119,(60,16,310,46),'OPTIONS'),(97,(0,0,144,32),'NORMAL'),(103,(0,0,160,48),'JAPANESE'),(139,(0,0,128,48),'ENGLISH'),(123,(0,0,96,32),'SLOW'),(23267,(45,14,325,54),'Begin with Memories'),(23303,(45,14,325,54),'Options'),(23301,(45,14,325,54),'Delete save data'),(23279,(45,6,325,42),'Preview'),(40548,(20,2,190,44),'menu'),(42992,(20,2,190,44),'search'),(42994,(20,2,190,44),'combine'),(40630,(20,2,190,44),'quit')]:
    try: colhe(i,b,t,*({'menu':(22.6,),'search':(22.6,),'quit':(22.6,),'combine':(22.6,)}.get(t,())))
    except Exception as e: DIAG.append((i,t,repr(e)))
monta_acentos()
