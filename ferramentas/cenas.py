import sys,io,os,struct,glob
sys.path.insert(0,'ferramentas');from botoes import pk,T,abre,nd,np,Image,ImageDraw,hashlib
import cv2
from PIL import ImageFont
import json;COPIAS=json.load(open('dados/copias.json'));L='fontes_livres/';W='C:/Windows/Fonts/';rng=np.random.default_rng(9)
def rgb(i): return np.asarray(abre(i)).astype(np.float32)[...,:3].copy()
def nome(i,e): return f"saida/imagens/{i:05d}_{pk.ent[i]['id']:08x}.{e}"
def grava(i,O):
    """PNG: troca a cor e mantem o alfa; DDS: recodifica so os blocos 4x4 que mudaram"""
    b=pk.le(pk.ent[i]);A=np.asarray(abre(i)).copy();N=A.copy();N[...,:3]=np.clip(O+.5,0,255)
    if T[i][0]=='png':
        s=io.BytesIO();Image.fromarray(N).save(s,'PNG');saida=s.getvalue()
    else:
        assert b[84:88]==b'DXT1';s=io.BytesIO();Image.fromarray(N[...,:3]).save(s,'DDS',pixel_format='DXT1');n=s.getvalue()[128:];h,w=N.shape[:2]
        dif=(np.abs(N[...,:3].astype(int)-A[...,:3]).max(2)>1).reshape(h//4,4,w//4,4).any((1,3)).ravel()
        o=np.frombuffer(b[128:],np.uint8).reshape(-1,8).copy();m=np.frombuffer(n[:len(o)*8],np.uint8).reshape(-1,8);o[dif]=m[dif];saida=b[:128]+o.tobytes()
    assert len(saida)==len(b) or T[i][0]=='png'
    for j in COPIAS[str(i)]: open(nome(j,T[i][0]),'wb').write(saida)
    print(i,'ok')
def tinta(A,cx,lim=22,claro=False,med=41,cresce=3):
    """mascara do texto na caixa (x0,y0,x1,y1) ou poligono"""
    g=A.mean(2);M=np.zeros(g.shape,np.uint8)
    cv2.fillPoly(M,[np.array(cx if not isinstance(cx[0],(int,float)) else [(cx[0],cx[1]),(cx[2],cx[1]),(cx[2],cx[3]),(cx[0],cx[3])],np.int32)],1)
    bg=cv2.medianBlur(np.clip(g,0,255).astype(np.uint8),med).astype(np.float32);d=(g-bg) if claro else (bg-g)
    return cv2.dilate(((d>lim)&(M>0)).astype(np.uint8),np.ones((cresce,cresce)))
def apaga(A,m,raio=4): return cv2.inpaint(np.clip(A,0,255).astype(np.uint8),m,raio,cv2.INPAINT_TELEA).astype(np.float32)
def apaga_linhas(A,m):
    B=A.copy()
    for y in np.where(m.any(1))[0]: v=m[y]==0;B[y,~v]=np.median(A[y,v],0)
    return B
def mascara(shape,tx,fonte,p0,p1,up,peso=None,negrito=0,encaixa=True,S=4,var=None):
    """texto com a base de p0 a p1 (no maximo) e altura da maiuscula = vetor up; devolve cobertura 0..1"""
    q=ImageFont.truetype(fonte,200)
    if var: q.set_variation_by_axes([var])
    a=q.getbbox('H',anchor='ls');cap=-a[1];b=q.getbbox(tx,anchor='ls',stroke_width=negrito);w=b[2]-b[0]+8;h=b[3]-b[1]+8
    im=Image.new('L',(w,h));ImageDraw.Draw(im).text((4-b[0],4-b[1]),tx,font=q,anchor='ls',fill=255,stroke_width=negrito);im=np.asarray(im)
    d=np.array(p1,float)-p0;D=np.hypot(*d);d/=D;u=np.array(up,float);k=np.hypot(*u)/cap;kx=min(k,D/(q.getlength(tx))) if encaixa else D/q.getlength(tx)
    M=np.array([[d[0]*kx,-u[0]/cap,p0[0]],[d[1]*kx,-u[1]/cap,p0[1]]]);M=M@np.array([[1,0,b[0]-4],[0,1,b[1]-4],[0,0,1]])
    M=np.array([[S,0,(S-1)/2],[0,S,(S-1)/2],[0,0,1.]])@np.vstack([M,[0,0,1]])
    o=cv2.warpAffine(im,M[:2],(shape[1]*S,shape[0]*S),flags=cv2.INTER_AREA);return cv2.resize(o,(shape[1],shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def pinta_em(A,m,cor,alfa=1.,grao=0,borra=0):
    if borra: m=cv2.GaussianBlur(m,(0,0),borra)
    if grao: m=m*np.clip(1-grao*cv2.GaussianBlur(rng.random(m.shape).astype(np.float32),(0,0),.7)*1.2,0,1)
    a=(m*alfa)[...,None];return A*(1-a)+np.array(cor,np.float32)*a
def dir_(p0,p1,up): return p0,p1,up
