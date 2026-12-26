"""Leitor/gravador de Lua 5.1 compilado (little endian, int/size_t/Instruction 4, number 8).
le(bytes) -> Func;  grava(Func) -> bytes. Strings ficam como bytes, sem o zero final (None = string ausente)."""
import struct
class Func:
    __slots__=('fonte','l0','l1','nup','npar','vararg','pilha','cod','k','sub','linhas','locais','upv')
def le(d):
    assert d[:12]==b'\x1bLua\x51\x00\x01\x04\x04\x04\x08\x00',d[:12]
    p=12
    def u():
        nonlocal p
        v=struct.unpack_from('<I',d,p)[0];p+=4;return v
    def s():
        nonlocal p
        n=u()
        if n==0: return None
        v=d[p:p+n-1];assert d[p+n-1]==0;p+=n;return v
    def f():
        nonlocal p
        x=Func();x.fonte=s();x.l0=u();x.l1=u();x.nup,x.npar,x.vararg,x.pilha=d[p:p+4];p+=4
        n=u();x.cod=d[p:p+4*n];p+=4*n
        x.k=[]
        for _ in range(u()):
            t=d[p];p+=1
            if t==0:x.k.append((0,None))
            elif t==1:x.k.append((1,d[p]));p+=1
            elif t==3:x.k.append((3,d[p:p+8]));p+=8
            elif t==4:x.k.append((4,s()))
            else: raise ValueError(t)
        x.sub=[f() for _ in range(u())]
        n=u();x.linhas=d[p:p+4*n];p+=4*n
        x.locais=[(s(),u(),u()) for _ in range(u())]
        x.upv=[s() for _ in range(u())]
        return x
    r=f();assert p==len(d),(p,len(d));return r
def grava(x):
    o=[b'\x1bLua\x51\x00\x01\x04\x04\x04\x08\x00'];I=lambda v:struct.pack('<I',v)
    S=lambda v:I(0) if v is None else I(len(v)+1)+v+b'\0'
    def f(x):
        o.extend((S(x.fonte),I(x.l0),I(x.l1),bytes((x.nup,x.npar,x.vararg,x.pilha)),I(len(x.cod)//4),x.cod,I(len(x.k))))
        for t,v in x.k: o.append(bytes([t])+(b'' if t==0 else bytes([v]) if t==1 else v if t==3 else S(v)))
        o.append(I(len(x.sub)))
        for y in x.sub: f(y)
        o.append(I(len(x.linhas)//4)+x.linhas+I(len(x.locais)))
        for a,b,c in x.locais:o.append(S(a)+I(b)+I(c))
        o.append(I(len(x.upv))+b''.join(map(S,x.upv)))
    f(x);return b''.join(o)
def todas(x):
    yield x
    for y in x.sub: yield from todas(y)
