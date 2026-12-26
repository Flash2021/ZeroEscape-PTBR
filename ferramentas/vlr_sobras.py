"""Folhas com as imagens que NÃO foram alteradas (interface, minijogos e soltas pequenas), para achar texto esquecido -> saida/vlr_f/s_<n>.png e s.tsv"""
import glob,os,re,struct
from multiprocessing import Pool
from PIL import Image
import numpy as np
D={0xff:0,0xff00:1,0xff0000:2,0xff000000:3}
def le(f):
    d=open(f,'rb').read();h,w=struct.unpack_from('<II',d,12);b=struct.unpack_from('<I',d,88)[0];m=struct.unpack_from('<IIII',d,92);n=b//8
    if n not in(3,4) or len(d)<128+w*h*n or any(m[c] not in D for c in range(3)):return Image.open(f).convert('RGBA')
    o=np.frombuffer(d,np.uint8,w*h*n,128).reshape(h,w,n);a=np.full((h,w,4),255,np.uint8)
    for c in range(4):
        if m[c] and not(n==3 and c==3):a[...,c]=o[...,D[m[c]]]
    return Image.fromarray(a)
def faz(q):
    r,f=q
    try:im=le(f)
    except Exception as e:return r,None,str(e)
    w,h=im.size
    if min(w,h)<14 or max(w,h)<34 or (r.startswith('soltas') and w>=900):return r,None,None
    a=np.asarray(im)
    if a[...,:3].std()<3 and a[...,3].std()<3:return r,None,None
    m=im.getchannel('A').getbbox()
    if not m:return r,None,None
    im=im.crop(m);k=min(1,(220 if im.width>400 else 150)/max(im.size));return r,im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS),None
if __name__=='__main__':
    Q=[]
    for f in sorted(glob.glob('extraido/ze2_todas/**/*.dds',recursive=True))+sorted(glob.glob('extraido/ze2_soltas/*.dds')):
        r=(os.path.relpath(f,'extraido/ze2_todas') if 'todas' in f else 'soltas/'+os.path.basename(f)).replace('\\','/')
        if os.path.exists('saida/vlr_img/'+r) or re.search(r'_(on|touch|off|t|push|down|sel|select|ov|over|s)$',r[:-4]):continue
        Q.append((r,f))
    with Pool(4) as p:R=p.map(faz,Q,8)
    for r,_,e in R:
        if e:print('ERRO',r,e)
    v=set();L=[]
    for r,i,_ in R:
        if i and i.tobytes() not in v:v.add(i.tobytes());L.append((r,i))
    L.sort(key=lambda q:(q[0].split('/')[0],-q[1].height));n=x=y=h=0;T=[];N=lambda:Image.new('RGB',(1560,1500),(70,60,90));S=N()
    for r,i in L:
        if x+i.width>1560:x=0;y+=h+4;h=0
        if y+i.height>1500:S.save(f'saida/vlr_f/s_{n}.png');n+=1;S=N();x=y=h=0
        S.paste(i,(x,y),i);T.append(f'{n}\t{x}\t{y}\t{r}');x+=i.width+4;h=max(h,i.height)
    S.save(f'saida/vlr_f/s_{n}.png');open('saida/vlr_f/s.tsv','w').write('\n'.join(T));print(len(Q),len(L),n+1,'folhas')
