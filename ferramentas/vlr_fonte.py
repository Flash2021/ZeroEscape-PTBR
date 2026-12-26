"""Fontes do VLR (arquivos 1544-1560 do ze2_data): lê e grava.
cabeçalho: u32 marcas, u32 nglifos, str nome, str estilo, u32 n + n pares (código, glifo); 34 bytes (u32 1, px, altura 26.6, nglifos, resto);
glifo: u8 linhas, u8 largura, u8 passo, u16 tam + (5 bytes props LZMA + dados; vazio = 1 byte 0), u16 256, u8 2, i32 avanço 26.6, i32 0, i8 esq, i8 topo."""
import struct,lzma,glob,os
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILTRO=[{'id':lzma.FILTER_LZMA1,'dict_size':65536,'lc':3,'lp':0,'pb':2,'mode':lzma.MODE_NORMAL,'nice_len':273,'mf':lzma.MF_BT4,'depth':0}]
class Glifo:
    __slots__=('gris','modo','avx','avy','esq','topo','lin','larg','passo','dados')
    def pix(g):
        if not g.lin*g.passo:return b''
        return lzma.LZMADecompressor(lzma.FORMAT_RAW,filters=FILTRO).decompress(g.dados[5:],g.lin*g.passo)
class Fonte: pass
def le(d):
    f=Fonte();p=0
    def s():
        nonlocal p
        n=struct.unpack_from('<I',d,p)[0];v=d[p+4:p+4+n];p+=4+n;return v
    f.marcas,f.ng=struct.unpack_from('<II',d,0);p=8;f.nome=s();f.estilo=s()
    n=struct.unpack_from('<I',d,p)[0];p+=4;f.mapa=list(struct.iter_unpack('<II',d[p:p+8*n]));p+=8*n
    f.cab=d[p:p+34];p+=34;f.px=struct.unpack_from('<I',f.cab,4)[0];f.gl=[]
    for _ in range(f.ng-1):                # glifo de número n fica em gl[n-1]
        g=Glifo();g.lin,g.larg,g.passo,t=struct.unpack_from('<BBBH',d,p);p+=5
        g.dados=d[p:p+t];p+=t
        g.gris,g.modo,g.avx,g.avy,g.esq,g.topo=struct.unpack_from('<HBiibb',d,p);p+=13;f.gl.append(g)
    f.resto=d[p:];return f
def grava(f):
    o=[struct.pack('<II',f.marcas,len(f.gl)+1)]
    for s in(f.nome,f.estilo):o.append(struct.pack('<I',len(s))+s)
    o.append(struct.pack('<I',len(f.mapa))+b''.join(struct.pack('<II',*x) for x in f.mapa))
    o.append(f.cab[:12]+struct.pack('<I',len(f.gl)+1)+f.cab[16:])
    for g in f.gl:o.append(struct.pack('<BBBH',g.lin,g.larg,g.passo,len(g.dados))+g.dados+struct.pack('<HBiibb',g.gris,g.modo,g.avx,g.avy,g.esq,g.topo))
    return b''.join(o)+f.resto
def comprime(b):
    c=lzma.LZMACompressor(lzma.FORMAT_RAW,filters=FILTRO);return b'\x5d\x00\x00\x01\x00'+c.compress(b)+c.flush()
def abre(i,pasta=RAIZ+'/extraido/ze2'):return le(open(glob.glob(f'{pasta}/{i:05d}_*')[0],'rb').read())
def texto(f,t,alt=None,fundo=0):
    """desenha uma linha de texto (numpy 8 bits) com a fonte f"""
    import numpy as np
    M=dict(f.mapa);asc=alt or f.px+8;W=int(sum(f.gl[M[ord(c)]-1].avx/64 for c in t if ord(c) in M))+f.px;o=np.zeros((asc+f.px//2,W),np.float32);x=2.0
    for c in t:
        if ord(c) not in M:continue
        g=f.gl[M[ord(c)]-1];a=np.frombuffer(g.pix(),np.uint8).reshape(g.lin,g.passo)[:,:g.larg] if g.lin*g.passo else None
        if a is not None:
            X=int(x)+g.esq;Y=asc-g.topo
            for yy in range(g.lin):
                for xx in range(g.larg):
                    if 0<=Y+yy<o.shape[0] and 0<=X+xx<W:o[Y+yy,X+xx]=max(o[Y+yy,X+xx],a[yy,xx])
        x+=g.avx/64
    return o.astype(np.uint8)
