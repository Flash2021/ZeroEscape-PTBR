r"""Roteiros dos quebra-cabecas do 999 (sir1 com codigo compilado): pareia EN x JP pela ordem das chamadas no codigo.
raiz: u64 codigos, u64 funcoes, u32 n, u64 tabela de frases ... ; operacoes de 32 bits, frase = indice"""
import struct,glob,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
PAR={40670:4660,40673:4670,40680:4540,40693:4555,40696:4562,40698:4569,40703:4572,40706:4580,40707:4585,40710:4593,40719:4605,40728:4618,40738:4634,40739:4641,40740:4649,40742:4650}
fs={int(os.path.basename(f)[:5]):f for f in glob.glob('extraido/ze1/*.sir1')}
def cab(n):
    b=open(fs[n],'rb').read(); r=struct.unpack_from('<Q',b,4)[0]; A,F,k=struct.unpack_from('<QQI',b,r); T=struct.unpack_from('<Q',b,r+20)[0]
    S=[]
    for i in range(k):
        o=struct.unpack_from('<Q',b,T+8*i)[0]; S.append(b[o:b.index(b'\0',o)])
    return b,r,A,F,T,S
import re
def chamadas(n):
    """[(quem, indice da frase)] na ordem do codigo"""
    b,r,A,F,T,S=cab(n); c=b[20:T]; R=[]
    for m in re.finditer(rb'(?=\x28(..)\x2f(..))',c,re.S):
        q,f=struct.unpack('<H',m[1])[0],struct.unpack('<H',m[2])[0]
        if q<len(S) and f<len(S) and S[q][:1]==b'&': R.append((S[q],f))
    return R,S
def pares(en):
    import difflib
    a,SA=chamadas(en); b,SB=chamadas(PAR[en]); D={}
    for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[x[0] for x in a],[x[0] for x in b],autojunk=False).get_opcodes():
        if t=='equal':
            for k in range(i2-i1): D.setdefault(a[i1+k][1],(a[i1+k][0],b[j1+k][1]))
        else:
            for k in range(i1,i2): D.setdefault(a[k][1],(a[k][0],None))
    return D,SA,SB,len(a),len(b)
