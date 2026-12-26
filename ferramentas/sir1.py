r"""SIR1 (Zero Escape 999 PC): 'SIR1', u64 raiz (em 4), u64 realocacao (em 12), textos (de 20 em diante, \0), tabelas de u64, realocacao.
Realocacao: distancias entre ponteiros, 7 bits por byte (bit 8 = continua), termina em 0; enchimento 0xAA ate 16.
abre(b) -> dict(ptrs, dados...) ; troca(b, {pos: bytes novos}) regrava aumentando o bloco de textos."""
import struct, re, bisect
def ptrs(b):
    p=struct.unpack_from('<Q',b,12)[0]; pos=0; v=0; r=[]
    while True:
        c=b[p]; p+=1
        if c&0x80: v=(v|c&0x7f)<<7; continue
        if not c and not v: break
        pos+=v|c; v=0; r.append(pos)
    return r,p
def texto(b,o): return b[o:b.index(b'\0',o)]
def troca(b,novos):
    """novos: {offset da string: bytes}. Ponteiros para o meio de uma string trocada nao sao aceitos."""
    P,fim=ptrs(b); val={p:struct.unpack_from('<Q',b,p)[0] for p in P}
    alv=sorted(set(val.values())); cortes=[]; out=bytearray(); ult=0
    for o in sorted(novos):
        f=b.index(b'\0',o); assert not [a for a in alv[bisect.bisect_right(alv,o):bisect.bisect_right(alv,f)]],hex(o)
        out+=b[ult:o]+novos[o]; ult=f; cortes.append((f,len(novos[o])-(f-o)))
    # so desloca ate a 1a tabela depois dos textos; ali realinha em 4 (0xAA)
    rel=struct.unpack_from('<Q',b,12)[0]; t0=min(p for p in P if p>=20)
    # inicio alinhado da 1a tabela: recua sobre o enchimento 0xAA
    ini=t0
    assert ult<=ini
    corpo=b[ult:ini].rstrip(b'\xaa'); out+=corpo; pad=-(len(out)-ini)%16; out+=b'\xaa'*pad
    d=len(out)-ini
    ac=[];s=0
    for f,k in cortes: s+=k; ac.append((f,s))
    ks=[a for a,_ in ac]
    def m(x):
        if x>=ini: return x+d
        i=bisect.bisect_left(ks,x); return x+(ac[i-1][1] if i else 0)
    res=bytes(out)+b[ini:rel]; res=bytearray(res)
    NP=[p if p<20 else p+d for p in P]
    for p,q in zip(P,NP): struct.pack_into('<Q',res,q,m(val[p]))
    r=bytearray(); a=0
    for p in NP:
        x=p-a; a=p; g=[x&0x7f]; x>>=7
        while x: g.append(x&0x7f|0x80); x>>=7
        r+=bytes(reversed(g))
    res+=r+b'\0'; res+=b'\xaa'*(-len(res)%16); return bytes(res)
def ordem(b):
    """cada ponteiro para texto, na ordem da tabela: (pos do ponteiro, offset, bytes)"""
    P,_=ptrs(b); t0=min([p for p in P if p>=20] or [0]); r=[]
    for p in P:
        o=struct.unpack_from('<Q',b,p)[0]
        if 20<=o<t0: r.append((p,o,texto(b,o)))
    return r
