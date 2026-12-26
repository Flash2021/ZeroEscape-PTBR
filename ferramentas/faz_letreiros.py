import sys
sys.path.insert(0,'ferramentas');import botoes;from botoes import *
copias([i for i in T if T[i][0]=='png' and int(T[i][1])<420 and int(T[i][2])<130])
def desl(q,dy,dx,sh):
    o=np.zeros(sh+q.shape[2:],q.dtype);h,w=q.shape[:2];y0,x0=max(0,dy),max(0,dx);y1,x1=min(sh[0],h+dy),min(sh[1],w+dx);o[y0:y1,x0:x1]=q[y0-dy:y1-dy,x0-dx:x1-dx];return o
def cor(i,c):
    a=np.asarray(abre(i)).astype(float);c=np.array(c,float);o=np.array([8,23,45.])
    f=np.clip(((a[...,:3]-o)@(c-o))/((c-o)@(c-o)),0,1);r=np.abs(a[...,:3]-(o+f[...,None]*(c-o))).max(-1);f=f*(r<14)*(a[...,3]>200)
    n=nd.binary_dilation(f>.5,iterations=1,structure=np.ones((3,3)));f=f*n
    lab,k=nd.label(f>.45,structure=np.ones((3,3)));
    for q in range(1,k+1):
        if (lab==q).sum()<8: f[nd.binary_dilation(lab==q)]=0
    return f
F={22166:cor(22166,(255,255,255)),22206:cor(22206,(255,255,255)),22196:cor(22196,(193,133,255)),22198:cor(22198,(71,153,255))}
def pega(ch,i,x0,x1,base):
    """recorta pela faixa inclinada da letra (o meio dela marca o dono de cada pixel)"""
    f=F[i];h,w=f.shape;ys,xs=np.mgrid[0:h,0:w];u=xs-INC*(base-ys)   # x na linha de base
    m=(u>=x0-1.2)&(u<=x1-23*INC+.9)&(ys>=base-24)&(ys<=base+(4 if ch=='J' else 0))
    if ch in 'AV': lab,L=comps(f);k=[l[4] for l in L if l[0]>=x0-1 and l[1]<=x1+1 and l[2]<20];d,(iy,ix)=nd.distance_transform_edt(lab==0,return_indices=True);m=np.isin(lab[iy,ix],k)&(d<2)
    g=f*m;yy=np.where(g.max(1)>.1)[0];xx=np.where(g.max(0)>.1)[0];AL[ch]=(g[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1],yy[0]-base)
AL0=dict(AL)
for ch,i,a,b,ba in [('N',22166,87,105,31),('O',22166,107,125,31),('V',22166,127,146,31),('E',22166,147,163,31),('L',22166,163,178,31),('I',22166,163,170.6,31),('A',22206,98,118,31),('D',22206,120,138,31),('K',22196,107,125,38),('J',22198,81,93,38),('U',22198,95,113,38),('P',22198,135,153,38)]: pega(ch,i,a,b,ba)
L_=[palavra(t)[0] for t in('NOVEL','ADV','AKANE','JUNPEI')];q_=np.vstack([np.pad(l,((0,6),(0,130-l.shape[1]))) for l in L_]);Image.fromarray((q_*255).astype('uint8')).resize((q_.shape[1]*8,q_.shape[0]*8),0).save('saida/folhas/mai.png')
def monta(peq,gr,x0=84,x1=236,base=41):
    a,ba=palavra(peq,.68,.68);b,bb=palavra(gr);dis=x1-x0-a.shape[1]-6
    if b.shape[1]>dis: b,bb=palavra(gr,dis/b.shape[1])
    o=np.zeros((64,240));x=x0+max(0,(dis-b.shape[1])//2)
    for g,t in ((a,ba),(b,bb)): v=o[base-t:base-t+g.shape[0],x:x+g.shape[1]];np.maximum(v,g,out=v);x+=g.shape[1]+6
    return o
from faz_util import *
FAM=[(22166,[22144,22186],'tela','NOVEL'),(22206,[22136,22176],'tela','ADV'),(22196,[22150],'visão','AKANE'),(22198,[22234],'visão','JUNPEI')]
P0=pre(22166);P1=pre(22206);dd=nd.distance_transform_edt(F[22206]<.35);dd[:,:84]=0;dd[:,232:]=0
B0=np.zeros_like(P0);B0[:,38:]=np.array([np.median(P1[y,np.argsort(-dd[y])[:4]],0) for y in range(64)])[:,None];B0[:,:38]=P0[:,:38]
B0[np.r_[0:13,46:64],38:]=0
feitos=[]
for i,ir,a,b in FAM:
    tx=monta(a,b);F0=F[i];ic=F0.copy();ic[:,82:]=0;F1=np.maximum(ic,tx)
    for j in [i]+ir:
        Q=pre(j);dy=dx=0
        if j!=i:
            ys,xs=np.where(F0>.9);c=[]
            for y in range(-18,19):
                for x in range(-4,5):
                    if ys.min()+y<0 or ys.max()+y>=Q.shape[0] or xs.max()+x>=240: continue
                    c.append((Q[ys+y,xs+x].std(0).sum(),y,x))
            d,dy,dx=min(c);print(j,'desloc',dy,dx,round(d,3))
        sh=Q.shape[:2];f,f1,t,B=[desl(q,dy,dx,sh) for q in(F0,F1,tx,B0)]
        R=20 if j in(22150,22234,22186,22176) else 9
        O,z=desenha(Q,B,f,f1,R,{22150:(1.,.325,.9),22234:(.24,.63,1.)}.get(j),ok=np.arange(240)[None]*np.ones((sh[0],1))>44)
        velho=f.copy();velho[:,:82+dx]=0
        d=np.minimum(nd.distance_transform_edt(velho<.5),nd.distance_transform_edt(t<.5));t9=np.clip((np.arange(240)-77)/5,0,1)[None,:,None];O=O*t9+Q*(1-t9)
        salva(O,j);feitos.append(j)
# conveses
for i,l in ((1638,'C'),(1651,'E'),(1665,'A'),(1675,'B'),(1655,'fundo')):
    AL.update({k:AL0[k] for k in 'ABCE'})
    Q=pre(i);f=preench(i);h,w=f.shape;m,b=palavra('Convés '+l,1,1,w-14);F1=np.zeros_like(f);x=(w-m.shape[1])//2;y=33-b
    yy=max(0,-y);v=F1[y+yy:y+m.shape[0],x:x+m.shape[1]];np.maximum(v,m[yy:yy+v.shape[0]],out=v)
    O,z=desenha(Q,np.zeros_like(Q),f,F1,9);salva(O,i);feitos.append(i)
folha(feitos,'saida/folhas/letreiros.png',3)
print(ERR)
