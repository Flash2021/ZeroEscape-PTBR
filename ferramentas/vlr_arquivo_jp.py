"""Arquivo do VLR: imprime os textos japoneses completos das entradas cuja divisão em parágrafos é diferente da inglesa.
uso: vlr_arquivo_jp.py <entrada inicial> <entrada final>"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vlr_textos as v
from vlr_lotes import jp
T=v.carrega()
def tab(n):
    i,G,ret=T[n];t=ret if isinstance(ret,dict) else next(iter(G.values()))
    return {k.decode() if isinstance(k,bytes) else str(k):w for k,w in t.items()}
def fr(e):
    s=e.get(b'sentence',{});return [s[k].decode() if isinstance(s[k],bytes) else str(s[k]) for k in sorted(s,key=float)]
if __name__=='__main__':
    E,J=tab('archive_en_us'),tab('archive_ja');a,b=int(sys.argv[1]),int(sys.argv[2])
    for k in E:
        n=int(k.split('_')[1])
        if not a<=n<=b or k not in J:continue
        x,y=fr(E[k]),fr(J[k]);cx=[bool(t.strip()) for t in x];cy=[bool(jp(t)) for t in y]
        if cx!=cy:print(f"## {n} {jp(J[k][b'title'].decode())} EN{len(x)} JP{len(y)}: "+' / '.join(filter(None,(jp(t) for t in y))))
