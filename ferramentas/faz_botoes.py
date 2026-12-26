import sys
sys.path.insert(0,'ferramentas');from botoes import *
os.makedirs('saida/imagens',exist_ok=True)
def desl(q,dy,dx,sh):
    o=np.zeros(sh+q.shape[2:],q.dtype);h,w=q.shape[:2]
    y0,x0=max(0,dy),max(0,dx);y1,x1=min(sh[0],h+dy),min(sh[1],w+dx);o[y0:y1,x0:x1]=q[y0-dy:y1-dy,x0-dx:x1-dx];return o
G={ # palavra nova: (ids, sx, sy, largura maxima)
'voltar':([55,69,73,121,141,151,1631,1645,3338,3350,3354,3666,3668,3670,22132,22134,22202,22913,22925,22929,23805,23813,23819,40498,40502,40510,40512,40516,42402,42404,42406,43006,43012,43018,43058,43080,43108,46569,46573,46585,51492,51494,51496,51591,51595,4682,23373,23377,23383],1,1,150),
'examinar':([59,62,91,23367,23375,23389],1,1,142),
'dica':([79,89,93,3344,3348,3356,42888,42892,42902,43008,43014,43020,51768,51772,51780],1,1,150),
'fechar':([42884,42890,42898],1,1,150),
'reiniciar':([3334,3342,3346,22334,22340,22344,23801,23807,23817,40514,40518,40520,46559,46567,46579,4679,4680,4684],1,1,140),
'conferir':([23209,23221,23223,23799,23809,23811,51766,51776,51784],1,1,140),
'raiz digital':([22330,22338,22348,46561,46571,46581],1,1,148),
'combinar':([23369,23371,23381],1,1,160),'ação':([23365,23385,23387],1,1,160),
'girar!':([41940,41944,41950],1,1,140),
'mapa':([22142,22160,22184],1,1,104),'arquivo':([22156,22180,22218],1,1,106),'fluxo':([22152,22192,22217],1,1,104),'salvar':([22154,22232,22238],1,1,106),'sair':([41965,42006,42042],1,1,104),
'pular':([22126,22159,22200],1,1,100),'parar':([22146,22178,22210],1,1,100),'pular tudo':([22172,22194,22230],1,.9,108),
'canal':([22174,22208,22224],1,1,140),
'arquivo ':([23729,23733,23769],1,.85,66),'mapa ':([23728,23767,23787],1,1,88),'salvar auto':([23695,23771],1,1,184),
' pular':([22148],1,1,42),' parar':([22236],1,1,42),' pular tudo':([22212],1,1,69),
}
from PIL import Image
todos=[i for i in T if T[i][0]=='png' and int(T[i][1])<420 and int(T[i][2])<130];copias(todos)
rel=[];gd={}
for w,(ids,sx,sy,lm) in G.items():
    vis={}
    for i in ids: vis.setdefault(hashlib.md5(pk.le(pk.ent[i])).hexdigest(),i)
    U=list(vis.values());br=[];ou=[]
    for i in U:
        f=preench(i);(br if (f>.5).sum()>120 else ou).append((i,f))
    # separa letras de icones: icones ficam acima (telha), a esquerda (canal) ou sao triangulos
    fam={}
    for i,f in br:
        lab,L=comps(f);h,W=f.shape;L=junta(L);icone=[]
        for l in L:
            a=(l[0]+l[1])/2;b=(l[2]+l[3])/2
            if (h==96 and W<200 and w.strip() in('pular','parar','pular tudo') and l[3]<52) or (w=='canal' and a<82) or (h==96 and W==384 and l[2]>40) or (w[0]==' ' and l[0]>(44 if w!=' pular tudo' else 68)) : icone.append(l)
        le=[l for l in L if l not in icone]
        fam[i]=(f,lab,L,le)
        gr=[(i,f)]
        P=pre(i)
        for j,_ in ou:
            Q=pre(j)
            if Q.shape!=P.shape: continue
            far=nd.distance_transform_edt(f<.5)>24
            gr.append((j,np.abs(Q-P)[far].mean()))
        fam[i]+=(P,)
    # associa cada estado ao branco: a cor dentro das letras tem de ser uniforme (testa deslocamentos)
    for j,_ in ou:
        Q=pre(j);c=[]
        for i in fam:
            f0=fam[i][0];ys,xs=np.where(f0>.9);same=f0.shape==Q.shape[:2]
            for dy in range(-18,19):
                for dx in range(-18,19):
                    y,x=ys+dy,xs+dx
                    if y.min()<0 or x.min()<0 or y.max()>=Q.shape[0] or x.max()>=Q.shape[1]: continue
                    c.append((Q[y,x].std(0).sum()+(0 if same else .001)+.0001*(abs(dy)+abs(dx)),i,dy,dx))
        d,i,dy,dx=min(c);gd.setdefault((w,i),[]).append((j,dy,dx))
        if d>.05 or dy or dx: rel.append(f'{w}: {j}~{i} difere {d:.3f} desloc {dy},{dx}')
    for i in fam:
        f,lab,L,le,P=fam[i];h,W=f.shape
        x0=min(l[0] for l in le);x1=max(l[1] for l in le);yb=max(l[3] for l in le if l[3]-l[2]>8)
        base=int(np.median([l[3] for l in le if l[3]-l[2]>8]));alt=min(l[2] for l in le)
        xh=np.median([l[3]-l[2] for l in le if l[3]-l[2]>8])
        esc=1.
        if w[0]==' ': esc=.6
        tx=w.strip();m,b=palavra(tx,sx*esc,sy*esc,min(lm,108) if W==144 and h>60 else lm)
        cx=(x0+x1)/2
        X=round(cx-m.shape[1]/2)
        if w=='canal': X=x0
        if w=='arquivo ' : X=x0-2
        if w[0]==' ': X=x1-m.shape[1]+1
        if W==192: X=min(max(X,14),W-14-m.shape[1])
        Fl=np.zeros_like(f);mk=nd.binary_dilation(np.isin(lab,sum([l[4] for l in le],[])),iterations=1,structure=np.ones((3,3)));F1=f*~mk
        Y=base-b;y0=max(0,-Y);x9=max(0,-X)
        v=F1[max(0,Y):Y+m.shape[0],max(0,X):X+m.shape[1]];np.maximum(v,m[y0:y0+v.shape[0],x9:x9+v.shape[1]],out=v)
        tapa=nd.distance_transform_edt(f<.35)<9
        if w[0]==' ' : B=np.zeros_like(P)
        elif w=='raiz digital':
            fd=preench(22340);B=fundo(pre(22340),nd.distance_transform_edt(fd<.35)<9)
        else: B=fundo(P,tapa)
        nl=np.zeros(f.shape,bool);nl[max(0,Y):Y+m.shape[0],max(0,X):X+m.shape[1]]=True
        so=np.where(nl,F1,0);f_,F1_,so_,mk_,B_=f,F1,so,mk,B
        for j,dy,dx in [(i,0,0)]+gd.get((w,i),[]):
            P2=pre(j);R=9;f,F1,so,mk,B=[desl(q,dy,dx,P2.shape[:2]) for q in (f_,F1_,so_,mk_,B_)]
            velho=nd.distance_transform_edt(~(mk&(f>.4)))
            g=nd.distance_transform_edt(f<.5)
            if j!=i:
                bri=P2[f>.8].mean(0)
                if bri[:3].max()-bri[:3].min()>.2: R=20
                if w[0]!=' ':
                    # placa do proprio estado onde o texto nao alcanca; o resto vem do branco
                    B2=np.where((g>R+1)[...,None],P2,B)
                else: B2=B
            else: B2=B
            if h<=48 and w[0]!=' ' and R==20:
                B2=np.where((g>R+1)[...,None],P2,B)
            if h>=80 and P2.shape==B.shape:
                lim=(g>24)&(B[...,3]>.98)
                if w=='raiz digital' or np.abs(P2-B)[lim].mean()<.012: B2=B
            O,z=desenha(P2,B2,f,F1,R)
            if h>=80: O=np.where(B2[...,3:]<.02,B2,O);O[...,3]=np.where(B2[...,3]<.98,B2[...,3],O[...,3]);O[...,:3]=np.minimum(O[...,:3],O[...,3:])
            if w=='raiz digital': salva(O,j);continue
            d=np.minimum(velho,nd.distance_transform_edt(so<.5));O=np.where((d<=R+1)[...,None],O,P2)
            salva(O,j)
        G[w]+=((i,gd.get((w,i),[])),)
print('\n'.join(rel));print(len(FEITAS),'feitas;',len(os.listdir('saida/imagens')),'arquivos')
np.save('saida/feitas.npy',FEITAS)
# folha antes/depois
import glob
x=y=lh=0;W=1560;pos=[]
S=[int(a) for a in sys.argv[1:]] or FEITAS
for i in S:
    m=abre(i)
    if x+m.width>W: x=0;y+=lh;lh=0
    pos.append((i,m,x,y));x+=m.width+4;lh=max(lh,m.height*2+12)
o=Image.new('RGB',(W,y+lh),(110,60,60));dd=ImageDraw.Draw(o)
for i,m,x,y in pos:
    n=Image.open(glob.glob(f'saida/imagens/{i:05d}_*.png')[0]);o.paste(m,(x,y+11),m);o.paste(n,(x,y+11+m.height),n);dd.text((x,y),str(i),fill=(255,255,0))
o.save('saida/folhas/feitas.png');print(o.size)
