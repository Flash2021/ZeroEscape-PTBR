"""Mede textos do VLR em pixels com a fonte do jogo e simula a quebra por palavra (modo inglês)."""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import vlr_fonte as F
class Med:
    def __init__(s,i,pasta=None):
        f=F.abre(i,pasta) if pasta else F.abre(i);s.w={c:f.gl[g-1].avx/64 for c,g in f.mapa};s.falta=set()
    def larg(s,t):
        r=0
        for c in t:
            if ord(c) in s.w:r+=s.w[ord(c)]
            else:s.falta.add(c)
        return r
    def linhas(s,t,L):
        """t sem marcas, com \\n; devolve lista de larguras por linha"""
        o=[]
        for par in t.split('\n'):
            x=0;ini=True
            for tok in re.findall(r' +|[^ ]+',par):
                w=s.larg(tok)
                if tok[0]!=' ' and x+w>L and x>0:o.append(x);x=0
                x+=w
            o.append(x)
        return o
def limpa(t):return re.sub(r'<[^>]*>','',t.replace('<N>','\n'))
