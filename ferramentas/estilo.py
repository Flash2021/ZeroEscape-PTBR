import sys
sys.path.insert(0,'ferramentas')
import numpy as np
from scipy import ndimage as nd
from PIL import Image
def dist(F):
    h,w=F.shape;f=np.pad(F,12);f=np.asarray(Image.fromarray((f*255).astype('uint8')).resize((f.shape[1]*4,f.shape[0]*4),Image.BICUBIC))>127
    return (nd.distance_transform_edt(~f)-nd.distance_transform_edt(f)).reshape(-1,4,(w+24),4).mean((1,3))[12:-12,12:-12]/4
def mov(D,sy,sx): return nd.shift(D,(sy,sx),order=1,mode='nearest')
def compoe(B,F,D,st,g=None):
    """sombra -> brilho -> contorno -> letra; tudo em cor pre-multiplicada"""
    s=st['A']*np.clip((st['rs']-mov(D,st['sy'],st['sx']))+.5,0,1)
    O=B*(1-s[...,None]);O[...,3]+=s
    g=st.get('g') if g is None else g
    if g is not None:
        a=np.interp(D,np.arange(len(g))+.5,g,left=g[0],right=0)[...,None];O=O*(1-a)+a*st['cg']
    o=np.clip(2.-D+.5,0,1)[...,None];O=O*(1-o)+o*st['co']
    f=F[...,None];return O*(1-f)+f*st['cf']
def mede(P,B,F,D,brilho,ok=None):
    ok=np.ones(D.shape,bool) if ok is None else ok
    med=lambda z:np.append(np.median(P[z][:,:3],0),1.)
    st=dict(cf=med((F>.97)&ok),co=med((D>.8)&(D<1.6)&ok),A=.7,rs=3.,sy=1.,sx=1.)
    if st['co'][:3].sum()<.55 : st['co']=np.array([8/255,23/255,45/255,1.])
    z=(D>1.5)&(D<9)&ok;best=None
    for sy in(1.,2.):
        for sx in(-2.,-1.,0.,1.,2.):
            for A in((.7,) if brilho else (.5,.7)):
                t={**st,'sy':sy,'sx':sx,'A':A}
                if brilho:
                    s=A*np.clip((3-mov(D,sy,sx))+.5,0,1);b=B*(1-s[...,None]);b[...,3]+=s
                    cg=np.append(brilho,1.);t['cg']=cg;g=[]
                    for k in range(26):
                        q=(np.abs(D-k-.5)<=.6)&(D>1.9)&ok
                        if q.sum()<6: g.append(np.nan);continue
                        d=cg-b[q];g.append(np.clip(((P[q]-b[q])*d).sum()/(d*d).sum(),0,1))
                    g=np.array(g);v=~np.isnan(g);g=np.interp(np.arange(26),np.arange(26)[v],g[v]);g[:2]=g[2:4].max();g=nd.gaussian_filter1d(np.minimum.accumulate(g),.7);g[22:]*=[.7,.4,.2,0];t['g']=g
                e=np.abs(compoe(B,F,D,t)-P)[z].mean()
                if best is None or e<best[0]: best=(e,t)
    return best
