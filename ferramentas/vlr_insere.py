r"""Grava as traduções do VLR nos roteiros language\*_en_us*.lua, a lista de letras (C_EN_WORD) e as fontes.
Fonte das traduções: traducao\vlr\pt\*.txt (vlr_pt.completa). Saída: saida\vlr (NNNNN_id.ext).
troca(Func, {caminho: bytes}) altera só os textos pedidos; conferência: relê o arquivo gravado e compara tabela inteira."""
import sys,os,glob,struct,zipfile,io
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lua51,vlr_textos as v
from vlr_textos import RAIZ
def folhas(x,c=()):
    if isinstance(x,dict):
        for a,b in x.items():yield from folhas(b,c+((a.decode() if isinstance(a,bytes) else str(int(a))),))
    else:yield c,x
def monta(op,a,b,c):return op|a<<6|c<<14|b<<23
def origem(x):
    """caminho da folha -> índice da instrução que traz o texto"""
    K=[v_ for t,v_ in x.k];KK=[None if t==0 else bool(w) if t==1 else struct.unpack('<d',w)[0] if t==3 else w for t,w in x.k]
    R={};ret=None
    def val(n,i):return ('K',KK[n-256],i) if n>255 else R[n]
    for i,(op,a,b,c,bx) in enumerate(v.instr(x.cod)):
        if op==1:R[a]=('K',KK[bx],i)
        elif op==10:R[a]={}
        elif op==9:
            k=KK[b-256] if b>255 else R[b][1];R[a][k]=val(c,i)
        elif op==36:
            for j in range(1,b+1):R[a][float((c-1)*50+j)]=R[a+j]
        elif op==32:
            if ret is None:ret=R[a]
        else:raise ValueError(op)
    return {c:t for c,t in folhas(ret)}
def troca(x,novo):
    O=origem(x);cod=[i for (i,) in struct.iter_unpack('<I',x.cod)];ln=[i for (i,) in struct.iter_unpack('<I',x.linhas)];assert len(ln) in(0,len(cod))
    ix={w:n for n,(t,w) in reversed(list(enumerate(x.k))) if t==4};pre={};tmp=x.pilha
    for cam,tx in novo.items():
        _,vel,i=O[cam]
        if vel==tx:continue
        if tx not in ix:ix[tx]=len(x.k);x.k.append((4,tx))
        n=ix[tx];w=cod[i];op=w&63
        if op==1:cod[i]=w&0x3fff|n<<14
        else:
            assert op==9 and i not in pre
            if n<256:cod[i]=w&~(0x1ff<<14)|(256+n)<<14
            else:pre[i]=1|tmp<<6|n<<14;cod[i]=w&~(0x1ff<<14)|tmp<<14
    if pre:x.pilha=tmp+1
    c2=[];l2=[]
    for i,w in enumerate(cod):
        if i in pre:c2.append(pre[i]);l2.append(ln[i] if ln else 0)
        c2.append(w);l2.append(ln[i] if ln else 0)
    x.cod=struct.pack(f'<{len(c2)}I',*c2)
    if ln:x.linhas=struct.pack(f'<{len(l2)}I',*l2)
    # tira os textos que ninguém mais usa (fica vazio, sem mudar a numeração)
    us=set()
    for op,a,b,c,bx in v.instr(x.cod):
        if op==1:us.add(bx)
        elif op==9:us.update(n-256 for n in(b,c) if n>255)
    x.k=[(t,w) if n in us or t!=4 else (4,b'') for n,(t,w) in enumerate(x.k)]
    return x
def original(i):return open(glob.glob(f'{RAIZ}/extraido/ze2/{i:05d}_*')[0],'rb').read()
def arquivos():
    """nome do roteiro -> índice"""
    o={}
    for l in open(RAIZ+'/dados/ze2_lua.tsv',encoding='utf8'):
        i,_,n,*r=l.split('\t')
        if n.startswith('language\\') and '_en_us' in n:o[n[9:-4]]=int(i)
    return o
def le_pt():
    """traduções: {(arquivo,caminho): texto}, com as marcas do jogo"""
    from vlr_pt import completa
    from vlr_pt import grupos
    from vlr_ajustes import aplica_ps4,colunas,letreiros
    G=grupos();o=completa(G=G)[0];aplica_ps4(o,G);letreiros(o);colunas(o,G);return o
def grava(pt,saida):
    os.makedirs(saida,exist_ok=True);A=arquivos();por={}
    for (a,c),t in pt.items():por.setdefault(a,{})[tuple(c.split('/'))]=t.replace('\\n','\n').replace('\\t','\t').encode('utf8')
    for a,novo in por.items():
        i=A[a];d=original(i);x=lua51.le(d);antes=dict(folhas(v.tabela(x)[1]));d2=lua51.grava(troca(x,novo));y=dict(folhas(v.tabela(lua51.le(d2))[1]))
        assert y=={**antes,**novo} and list(y)==list(antes),a
        open(f'{saida}/{i:05d}_{i:08x}.lua','wb').write(d2)
    return len(por)
def zip_troca(d,nome,novo):
    """troca um arquivo dentro do zip mantendo ordem, datas e compressão dos outros"""
    a=zipfile.ZipFile(io.BytesIO(d));o=io.BytesIO();b=zipfile.ZipFile(o,'w')
    for i in a.infolist():
        z=zipfile.ZipInfo(i.filename,i.date_time);z.compress_type=i.compress_type;z.external_attr=i.external_attr;z.create_system=i.create_system
        b.writestr(z,novo.get(i.filename,a.read(i)) if isinstance(novo,dict) else novo if i.filename==nome else a.read(i))
    b.close();return o.getvalue()
def palavra(saida):
    """põe as letras acentuadas na lista de letras que formam palavra (quebra de linha)"""
    d=original(1);z=zipfile.ZipFile(io.BytesIO(d));x=lua51.le(z.read('script/const.lua'));n=0
    for f in lua51.todas(x):
        for j,(t,w) in enumerate(f.k):
            if t==4 and w.startswith(b'0123456789abcdefghijklmnopqrstuvwxyzABC') and 'ö'.encode() in w:f.k[j]=(4,w.replace('ö'.encode(),'öáàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇªº'.encode()));n+=1
    assert n==1,n
    r=zip_troca(d,'script/const.lua',lua51.grava(x));a,b=zipfile.ZipFile(io.BytesIO(d)),zipfile.ZipFile(io.BytesIO(r))
    assert a.namelist()==b.namelist() and all(a.read(k)==b.read(k) for k in a.namelist() if k!='script/const.lua') and b.testzip() is None
    open(f'{saida}/00001_00000001.bin','wb').write(r)
if __name__=='__main__':
    s=RAIZ+'/saida/vlr';pt=le_pt();n=grava(pt,s);palavra(s);print(len(pt),'textos em',n,'roteiros, gravados e relidos')
