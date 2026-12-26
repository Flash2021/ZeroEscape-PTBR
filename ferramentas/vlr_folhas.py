r"""Folhas de contato das imagens do VLR: vlr_folhas.py <saida> <altura_max> <arquivos...>  (nome embaixo de cada uma)"""
import sys,os
from PIL import Image,ImageDraw
def folha(fs,sai,W=1500,mh=160,rot=None):
    x=y=lh=0;it=[]
    for f in fs:
        im=Image.open(f).convert('RGBA');k=min(1,mh/im.height,(W-8)/im.width);im=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS)
        w=max(im.width,90)+8
        if x+w>W:x=0;y+=lh+16;lh=0
        it.append((im,x,y,f));x+=w;lh=max(lh,im.height)
    s=Image.new('RGB',(W,y+lh+18),(70,70,90));d=ImageDraw.Draw(s)
    for im,x,y,f in it:s.paste(im,(x,y),im);d.text((x,y+im.height+1),(rot(f) if rot else os.path.basename(f)[:-4])[-22:],fill=(255,255,0))
    s.save(sai);return s.size
if __name__=='__main__':print(folha(sys.argv[3:],sys.argv[1],mh=int(sys.argv[2])))
