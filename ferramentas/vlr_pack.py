r"""PACK das salas do VLR: 'PACK' u32 início dos dados, u32 n; n entradas (u32 tam comprimido, u8 1, u8 tam nome, nome); dados = u32 tam real + LZF.
abre(bytes) -> [(nome, bloco, comprimido 0/1)];  solta(bloco) -> bytes;  aperta(bytes) -> bloco;  grava(lista) -> bytes"""
import struct
def abre(d):
    assert d[:4]==b'PACK';h,n=struct.unpack_from('<II',d,4);p=12;L=[];q=h
    for _ in range(n):
        s,fl,l=struct.unpack_from('<IBB',d,p);L.append((d[p+6:p+6+l].decode('latin1'),d[q:q+s],fl));p+=6+l;q+=s
    assert p==h and q==len(d);return L
def solta(b):
    n=struct.unpack_from('<I',b)[0];o=bytearray();i=4;N=len(b)
    while i<N:
        c=b[i];i+=1
        if c<32:o+=b[i:i+c+1];i+=c+1
        else:
            l=c>>5
            if l==7:l+=b[i];i+=1
            r=len(o)-((c&31)<<8)-b[i]-1;i+=1;l+=2
            if r+l<=len(o):o+=o[r:r+l]
            else:
                s=bytes(o[r:]);o+=(s*(l//len(s)+1))[:l]
    assert len(o)==n,(len(o),n);return bytes(o)
def aperta(d):
    """LZF com tabela de 3 bytes"""
    o=bytearray(struct.pack('<I',len(d)));T={};i=lit=0;n=len(d)
    def solto(a,b):
        for k in range(a,b,32):
            s=d[k:min(b,k+32)];o.append(len(s)-1);o.extend(s)
    while i<n-2:
        k=d[i:i+3];r=T.get(k);T[k]=i
        if r is not None and i-r-1<8192:
            m=min(264,n-i);l=3
            while l<m and d[r+l]==d[i+l]:l+=1
            solto(lit,i);z=i-r-1;x=l-2
            if x<7:o.append(x<<5|z>>8)
            else:o.append(7<<5|z>>8);o.append(x-7)
            o.append(z&255);i+=l;lit=i
        else:i+=1
    solto(lit,n);return bytes(o)
def grava(L):
    c=b''.join(struct.pack('<IBB',len(b),fl,len(n.encode('latin1')))+n.encode('latin1') for n,b,fl in L);return b'PACK'+struct.pack('<II',12+len(c),len(L))+c+b''.join(b for _,b,_f in L)
def le(b,fl):return solta(b) if fl else b
