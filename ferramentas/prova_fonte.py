"""compara o recorte do jogo com fontes livres: prova(recorte, texto, [fontes], saida)"""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
def tinta(im,claro):
    a=np.asarray(im.convert('L')).astype(float);m=a>(a.max()*.5+np.median(a)*.5) if claro else a<(a.min()*.5+np.median(a)*.5);y,x=np.where(m);return x.min(),y.min(),x.max()+1,y.max()+1
def prova(im,txt,fontes,claro,k=3):
    x0,y0,x1,y1=tinta(im,claro);R=[('original',im.resize((im.width*k,im.height*k),3).convert('RGB'))];W,H=(x1-x0)*k,(y1-y0)*k
    for f in fontes:
        n,v=f if isinstance(f,tuple) else (f,None);F=ImageFont.truetype(n,200)
        if v:F.set_variation_by_axes(v)
        b=F.getbbox(txt);F2=ImageFont.truetype(n,int(200*H/(b[3]-b[1])))
        if v:F2.set_variation_by_axes(v)
        b=F2.getbbox(txt);g=Image.new('RGB',(max(b[2]-b[0]+6,10),b[3]-b[1]+8),(0,60,50) if claro else (225,215,195));ImageDraw.Draw(g).text((3-b[0],3-b[1]),txt,font=F2,fill=(130,255,240) if claro else (15,10,5));R.append((f'{n.split("/")[-1]} {v or ""} larg {(b[2]-b[0])/W:.2f}',g))
    o=Image.new('RGB',(max(i.width for _,i in R)+230,sum(i.height+6 for _,i in R)),(40,40,40));d=ImageDraw.Draw(o);y=0
    for n,i in R:d.text((2,y+4),n,fill=(255,255,0));o.paste(i,(230,y));y+=i.height+6
    return o
