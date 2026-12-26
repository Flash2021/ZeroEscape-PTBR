r"""Mostra um lote para traduzir, já com as falas japonesas que o inglês cortou (linhas "+n|JP": encaixar na linha vizinha)
e as repetidas já preenchidas ("=n|quem|JP|PT": se não casar com a fala anterior NESTA cena, gravar uma linha n|texto própria).
uso: vlr_ver.py <começo do lote> [...]"""
import sys,os,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_pt import grupos,indice,completa,D
from vlr_lotes import parte,curto
G=grupos();I=indice();O=completa()[0];J='-j' in sys.argv;sys.argv=[x for x in sys.argv if x!='-j']
for x in sys.argv[1:]:
    for p in sorted(glob.glob(f'{D}/lotes/{x}*.txt')):
        l=os.path.basename(p)[:-4];a=I[l];R=[r for r in open(p,encoding='utf8').read().split('\n') if r];N={int(r.split('|')[0]):r for r in R}
        lo=0 if l.endswith('_0') else min(N);hi=max(N)
        prox=[q for q in glob.glob(f'{D}/lotes/{l[:-1]}{int(l[-1])+1}.txt')]
        fim=min(int(r.split('|')[0]) for r in open(prox[0],encoding='utf8') if r.strip()) if prox else len(G[a])
        print('=====',l)
        for n in range(lo,fim):
            if n in N:q=N[n].split('|');print('|'.join(q[:2]+q[3:]) if J else N[n]);continue
            _,c,q,qj,e,j=G[a][n]
            if e in('<nil>','<FALTA>') and j not in('<nil>','<FALTA>'):
                m=curto(parte(j)[1])
                if re.search('[\u3041-\u30fa\u4e00-\u9fffA-Za-z０-９Ａ-Ｚ]',m):print(f'+{n}|{m}')
            elif (a,c) in O and q!='Announcer':print(f'={n}|{q[:3]}|{re.sub("<[^>]*>","",j)}|{re.sub("<[^>]*>","",O[a,c])}')
            elif q not in('Announcer',) and e not in('<nil>','<FALTA>') and re.search('[\u3041-\u9fff]',j):print(f'!{n}|{q[:3]}|{re.sub("<[^>]*>","",j)}')   # resposta curta repetida: escrever à mão
