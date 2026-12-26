import sys,io,hashlib,os,glob
sys.path.insert(0,'ferramentas');from ze_bin import Pacote
from PIL import Image,ImageDraw
import numpy as np
pk=Pacote('C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/ze1_data.bin')
def folhas(pref,L,mw,mh,W=1560,H=1560):
    k=0;x=y=lh=0;fo=Image.new('RGB',(W,H),(70,90,70));d=ImageDraw.Draw(fo);V=set();n=0
    for i in L:
        b=pk.le(pk.ent[i]);m=hashlib.md5(b).digest()
        if m in V: continue
        V.add(m)
        try: im=Image.open(io.BytesIO(b)).convert('RGBA')
        except Exception as e: print(i,e);continue
        a=np.asarray(im);op=a[a[...,3]>40]
        if len(op)<30: continue
        c=op[:,:3].astype(int);am=((c[:,0]>120)&(c[:,1]>120)&(c[:,2]<70)).mean()
        if am>.55 and im.width>60: continue
        if (np.abs(c-[126,141,49]).sum(1)<40).mean()>.6 or c.std(0).max()<4 and im.width*im.height>9000: continue
        bb=im.getbbox();im=im.crop(bb)
        if im.width<26 or im.height<9: continue
        z=min(1,mw/im.width,mh/im.height);im=im.resize((max(1,int(im.width*z)),max(1,int(im.height*z))),Image.LANCZOS)
        cw=max(im.width,34)+3;ch=im.height+12
        if x+cw>W: x=0;y+=lh;lh=0
        if y+ch>H: fo.save(f'saida/folhas/{pref}{k:02d}.png');k+=1;fo=Image.new('RGB',(W,H),(70,90,70));d=ImageDraw.Draw(fo);x=y=lh=0
        fo.paste(im,(x,y+10),im);d.text((x,y-1),str(i),fill=(255,255,0));x+=cw;lh=max(lh,ch);n+=1
    fo.save(f'saida/folhas/{pref}{k:02d}.png');print(pref,k+1,'folhas',n,'imagens')
if __name__=='__main__':
    R=[l.split('\t') for l in open('dados/imgs.tsv')]

    g=int(sys.argv[1]);folhas('q%d_'%g,[int(r[0]) for r in R if r[1]=='png' and int(r[2])*int(r[3])<960*500 and [23790,43000,47000,52675][g]<int(r[0])<=[23790,43000,47000,52675][g+1]],230,110)
