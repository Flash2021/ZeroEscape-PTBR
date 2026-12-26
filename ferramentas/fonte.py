r"""Fontes bitmap do 999 (sir1 04509 h43, 04516 h27, 04519 h39).
raiz: u32 n, u32 0, u32 altura, u64 ptr dados, n x u32 posicao (em u16) ; letra: u32 codigo SJIS, s8 x, s8 y, w1,h1,w2,h2 + desenho (8 bits) + contorno (8 bits)."""
import struct
import numpy as np
def abre(b):
    r=struct.unpack_from('<Q',b,4)[0]; n,_,h=struct.unpack_from('<III',b,r); p=struct.unpack_from('<Q',b,r+12)[0]
    O=struct.unpack_from(f'<{n}I',b,r+20); G=[]
    for o in O:
        q=p+o*2; c,x,y,w1,h1,w2,h2=struct.unpack_from('<Ibb4B',b,q); q+=10
        a=np.frombuffer(b,np.uint8,w1*h1,q).reshape(h1,w1); k=np.frombuffer(b,np.uint8,w2*h2,q+w1*h1).reshape(h2,w2)
        G.append([c,x,y,a,k])
    return h,G
def fecha(b,G):
    """regrava com a lista G (ordem crescente de codigo)"""
    r=struct.unpack_from('<Q',b,4)[0]; _,z,h=struct.unpack_from('<III',b,r)
    d=bytearray(); O=[]
    for c,x,y,a,k in G:
        O.append(len(d)//2); d+=struct.pack('<Ibb4B',c,x,y,a.shape[1],a.shape[0],k.shape[1],k.shape[0])+a.tobytes()+k.tobytes()
        d+=b'\xaa'*(-len(d)%4)
    return d,O,h
def monta(b,G):
    """arquivo sir1 completo da fonte"""
    d,O,h=fecha(b,G); r=20+len(d)
    o=bytearray(b'SIR1'+struct.pack('<QQ',r,0)+d+struct.pack('<IIIQ',len(G),0,h,20)+struct.pack(f'<{len(O)}I',*O))
    o+=b'\xaa'*(-len(o)%16); q=len(o); struct.pack_into('<Q',o,12,q)
    x=r; g=[x&0x7f]; x>>=7
    while x: g.append(x&0x7f|0x80); x>>=7
    o+=b'\x04\x08'+bytes(reversed(g))+b'\0'; o+=b'\xaa'*(-len(o)%16); return bytes(o)
# ---- acentos (testado no jogo 23/12): o motor so desenha bem codigos de 1 byte. 84A1-84BE viram caixa; 2 bytes saem mais baixos (so a/o ordinais, corrigidos no desenho);
# 1 byte alto: so 80 A0 A2 A3 B0 DE DF FD FE FF funcionam (os outros somem). ' e " ficam de fora (Ｓ e Ｄ).
LETRAS='áàâãçéêíóôõúÉÃÁÀÂÇÊÍÓÔÕÚªº'
RESERVA='`{}|\\~^_<>\x7f$;&'
COD=dict(zip(LETRAS,[ord(c) for c in RESERVA]+[0x80,0xA0,0xA2,0xA3,0xB0,0xDE,0xDF,0xFD,0xFE,0xFF]+[0x839F,0x83A0]))
def codifica(s):
    r=b''
    for c in s:
        if c in COD: v=COD[c]; r+=bytes([v]) if v<256 else v.to_bytes(2,'big')
        else:
            if c in RESERVA: raise ValueError('simbolo reservado para acento: '+repr(c)+' em '+s)
            r+=c.encode('cp932')
    return r
def contorno(a,forma):
    H,W=forma; h,w=a.shape; o=np.zeros((H,W),np.float32)
    for y in range(-2,3):
        for x in range(-2,3):
            t=min(1,3-(x*x+y*y)**.5)
            if t<=0: continue
            Y=y+2; X=x+2; ys=max(0,Y); ye=min(H,Y+h); xe=min(W,X+w)
            o[ys:ye,X:xe]=np.maximum(o[ys:ye,X:xe],a[ys-Y:ye-Y,:xe-X].astype(np.float32)*t)
    return o
def recorte(a):
    ys=np.flatnonzero(a.max(1)>8); xs=np.flatnonzero(a.max(0)>8); return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def acentua(G):
    import unicodedata
    from PIL import Image
    g={x[0]:x for x in G}; L=lambda c:g[ord(c)][3]
    grave=recorte(L('`')); agudo=grave[:,::-1]; til=recorte(L('~')); til=np.asarray(Image.fromarray(til).resize((round(til.shape[1]*.74),til.shape[0]),Image.LANCZOS))
    itb=L('i'); lin=np.flatnonzero(itb.max(1)>8); vao=next(y for y in range(lin[0],lin[-1]) if itb[y].max()<=8); ponto=recorte(itb[:vao])
    topx=np.flatnonzero(L('x').max(1)>60)[0]; topM=np.flatnonzero(L('H').max(1)>60)[0]; base=np.flatnonzero(L('H').max(1)>60)[-1]
    gh,gw=grave.shape; s=max(1,round(gw*.35)); circ=np.zeros((gh,2*gw-s),np.uint8); circ[:,:gw]=agudo; circ[:,gw-s:]=np.maximum(circ[:,gw-s:],grave)
    pw=ponto.shape[1]; v=max(2,pw//2); tre=np.zeros((ponto.shape[0],2*pw+v),np.uint8); tre[:,:pw]=ponto; tre[:,pw+v:]=ponto
    M={'\u0301':agudo,'\u0300':grave,'\u0302':circ,'\u0303':til,'\u0308':tre}
    novos=[]
    for c in LETRAS:
        if c in 'ªº':
            a=L('a' if c=='ª' else 'o'); r=recorte(a); n=Image.fromarray(r).resize((max(3,round(r.shape[1]*.72)),max(4,round(r.shape[0]*.72))),Image.LANCZOS); n=np.asarray(n)
            A=np.zeros((a.shape[0],n.shape[1]+2),np.uint8); sobe=max(0,topM-round(a.shape[0]*.09)); A[sobe:sobe+n.shape[0],1:1+n.shape[1]]=n; bk=None
        else:
            bs,ac=unicodedata.normalize('NFD',c); a=L(bs).copy(); bk=g[ord(bs)][4]
            if bs=='i': a[:vao]=0
            if ac=='\u0327':
                vir=recorte(L(',')); X=np.flatnonzero(a.max(0)>60); y0=base; m=vir[max(0,vir.shape[0]-(a.shape[0]-y0)):] ; x0=(X[0]+X[-1]+1-m.shape[1])//2+1
                a[y0:y0+m.shape[0],x0:x0+m.shape[1]]=np.maximum(a[y0:y0+m.shape[0],x0:x0+m.shape[1]],m)
            else:
                m=M[ac]; mai=bs.isupper(); top=topM if mai else topx; gap=max(1,round((base-topM)*(.05 if mai else .12)))
                y0=max(0,top-gap-m.shape[0])
                X=np.flatnonzero(a[top:top+3 if bs not in 'Aa' else base].max(0)>60); cx=(X[0]+X[-1]+1)/2
                falta=m.shape[1]-a.shape[1]
                if falta>0: a=np.pad(a,((0,0),(falta-falta//2,falta//2))); cx+=falta-falta//2
                x0=int(round(cx-m.shape[1]/2)); x0=min(max(0,x0),a.shape[1]-m.shape[1])
                a[y0:y0+m.shape[0],x0:x0+m.shape[1]]=np.maximum(a[y0:y0+m.shape[0],x0:x0+m.shape[1]],m)
            A=a
        ink=np.flatnonzero(A.max(1)>8)[-1]; k=np.zeros((max(A.shape[0],ink+5),A.shape[1]+4)); k=contorno(A,k.shape)
        novos.append([COD[c],0,0,A,np.clip(k+.5,0,255).astype(np.uint8)])
    fica=[x for x in G if x[0] not in {n[0] for n in novos}]
    return sorted(fica+novos,key=lambda x:x[0])
