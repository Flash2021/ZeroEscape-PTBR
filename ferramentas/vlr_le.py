"""Releitura só em português: a cena inteira, na ordem do jogo, com quem fala (junta falas seguidas da mesma pessoa).
uso: vlr_le.py <lote> [lote final]     Anúncios padrão da votação saem de fora."""
import sys,os,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_pt import grupos,indice,completa,D
G=grupos();I=indice();O=completa()[0];a0=int(sys.argv[1]);b0=int(sys.argv[-1])
for L in range(a0,b0+1):
    q=sorted(glob.glob(f'{D}/pt/{L:03d}_*.txt'))
    if not q:continue
    a=I[os.path.basename(q[0])[:-4]];print(f'=== {L:03d}');ant=None;buf=''
    for n,g in enumerate(G[a]):
        if g[2]=='Announcer':continue
        t=O.get((a,g[1]))
        if t is None:
            if g[4] not in('<nil>','<FALTA>') and re.search('[\u3041-\u9fff]',g[5]):t='[[SEM TEXTO]]'
            else:continue
        t=re.sub('<[^>]*>','',t).strip();w={'ノベル':'~','タブ無':'~'}.get(g[2],g[2][:3])
        if w==ant and len(buf)<400:buf+=f' /{n} '+t
        else:
            if buf:print(buf)
            buf=f'{n} {w}: {t}';ant=w
    print(buf)
