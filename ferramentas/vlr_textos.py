"""Executa (só as instruções de montar tabela) os roteiros language\\*.lua do VLR e devolve a tabela de textos.
tabela(Func) -> (globais, retorno); valores: bytes, float, bool, None, dict."""
import struct,sys,os,glob,re,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lua51
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def instr(cod):
    for (i,) in struct.iter_unpack('<I',cod): yield i&63,(i>>6)&255,(i>>23)&511,(i>>14)&511,i>>14
def tabela(x):
    K=[None if t==0 else bool(v) if t==1 else struct.unpack('<d',v)[0] if t==3 else v for t,v in x.k]
    R={};G={};ret=None;rk=lambda n:K[n-256] if n>255 else R.get(n)
    for op,a,b,c,bx in instr(x.cod):
        if op==0:R[a]=R.get(b)
        elif op==1:R[a]=K[bx]
        elif op==2:R[a]=bool(b)
        elif op==3:
            for r in range(a,b+1):R[r]=None
        elif op==5:R[a]=G.get(K[bx],('G',K[bx]))
        elif op==6:R[a]=R[b][rk(c)] if isinstance(R[b],dict) else ('?',R[b],rk(c))
        elif op==7:G[K[bx]]=R[a]
        elif op==9:
            if not isinstance(R[a],dict):R[a]={'?':R[a]}
            R[a][rk(b)]=rk(c)
        elif op==10:R[a]={}
        elif op==36:            # SETLIST = 36 neste jogo
            for j in range(1,b+1):R[a][float((c-1)*50+j)]=R[a+j]
        elif op==32:            # neste jogo RETURN = 32
            if ret is None and b>1:ret=R[a]
        else:raise ValueError(('op',op))
    return G,ret
def nome(x):return x.fonte.decode().split('\\')[-1][:-4]
def carrega():
    """nome -> (indice do arquivo, G, ret)"""
    o={}
    for l in open(RAIZ+'/dados/ze2_lua.tsv',encoding='utf8'):
        i,_,n,*_r=l.split('\t')
        if n.startswith('language'):
            x=lua51.le(open(glob.glob(f'{RAIZ}/extraido/ze2/{i}_*.lua')[0],'rb').read());o[nome(x)]=(int(i),*tabela(x))
    return o
