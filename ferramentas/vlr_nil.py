r"""Falas japonesas que o inglês juntou na linha de cima (EN = <nil>) e que não aparecem nos lotes.
uso: vlr_nil.py <começo do lote> [...]   -> n|JP, para somar à tradução da linha anterior"""
import sys,os,re,glob,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_pt import grupos,indice,D
from vlr_lotes import parte,curto,trivial
G=grupos();I=indice();V=set();T=0
for x in sys.argv[1:]:
    for l,a in I.items():
        if not l.startswith(x) or a in V:continue
        V.add(a);S=[]
        for n,(_,c,q,qj,e,j) in enumerate(G[a]):
            if e in('<nil>','<FALTA>') and j not in('<nil>','<FALTA>'):
                m=parte(j)[1]
                if re.search(r'[\u3041-\u30fa\u4e00-\u9fffA-Za-zＡ-Ｚ0-9０-９]',re.sub('<[^>]*>','',m)):S.append(f'{n}|{curto(m)}')
        T+=len(S)
        if S:print('##',l,a);print('\n'.join(S))
print('total',T)
