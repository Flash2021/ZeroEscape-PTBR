"""Ícones pequenos (44x44) da barra: iguais aos grandes já traduzidos, reduzidos -> saida/vlr_img/soltas"""
import sys,os,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_letra import *
from vlr_sobras import le
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=R+'/extraido/';S=R+'/saida/vlr_img/'
q=lambda p:np.asarray(le(p)).astype(np.float32)/255
def red(a,w,h):
    p=a.copy();p[...,:3]*=p[...,3:];r=np.stack([np.asarray(Image.fromarray(p[...,c]).resize((w,h),Image.LANCZOS)) for c in range(4)],-1).clip(0,1);r[...,:3]/=np.maximum(r[...,3:],1e-4);return r.clip(0,1)
G={}
for x in('memo','arch','flow','save','log','skip','allskip','stop','aout','hard','easy'):
    for s in('','_touch','_on'):
        f=O+f'ze2_todas/00743/pic/escape/{x}{s}.dds'
        if os.path.exists(f):G[x+s]=(q(f),q(S+f'00743/pic/escape/{x}{s}.dds') if os.path.exists(S+f'00743/pic/escape/{x}{s}.dds') else None)
V=[]
for n in range(749,775):
    f=O+f'ze2_soltas/{n:05d}.dds'
    if not os.path.exists(f):continue
    a=q(f);h,w=a.shape[:2]
    if (w,h)!=(44,44) and abs(w-h)>4:print(n,w,h,'pulado');continue
    # compara o ícone inteiro, cor vezes transparência
    e=sorted((float(np.abs(red(b,w,h)[...,:3]*red(b,w,h)[...,3:]-a[...,:3]*a[...,3:]).mean()),x) for x,(b,_) in G.items());print(n,w,h,e[:3]);V.append((n,a,e[0][1],e[0][0]))
for n,x in {749:'memo_touch',759:'memo',753:'arch_touch',758:'arch',761:'flow_touch',762:'flow',766:'save',770:'save_touch',751:'easy_touch',754:'easy',763:'hard',771:'hard_touch'}.items():
    f=O+f'ze2_soltas/{n:05d}.dds';a=q(f);h,w=a.shape[:2];b=red(G[x][1],w,h);b[a[...,3]<.004]=a[a[...,3]<.004];grava(f,b,S+f'soltas/{n:05d}.dds')
