# preenche frases identicas (quem+EN+JP) ja traduzidas de UM so jeito; mostra as que faltam. uso: memoria.py [-i] lote...
import sys,glob,re,os,collections
import os; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(chr(92),'/')+'/traducao/'
def lote(p):
    for l in open(p,encoding='utf8').read().split('\n'):
        c=l.split('|',3)
        if len(c)==4: yield c
def pt(f):
    p=R+'pt/%s.txt'%f; d={}
    if os.path.exists(p):
        for l in open(p,encoding='utf8').read().split('\n'):
            if '|' in l:
                a,b=l.split('|',1); d[a]=b
    return d
num=lambda p: re.search(r'_(\d{5})_\d+\.txt$',p).group(1)
todos=sorted(glob.glob(R+'lotes/*.txt')); mem=collections.defaultdict(set)
for p in todos:
    if '80_puz' in p: continue
    d=pt(num(p))
    for i,q,e,j in lote(p):
        if i in d: mem[(q,e,j)].add(d[i])
ids='-i' in sys.argv
for alvo in [a for a in sys.argv[1:] if a!='-i']:
    p=[x for x in todos if os.path.basename(x).startswith(alvo)]; assert len(p)==1,p
    p=p[0]; f=num(p); d=pt(f); novas=[]
    print('#####',os.path.basename(p))
    for c in lote(p):
        i,q,e,j=c
        if i in d: continue
        t=None
        if re.fullmatch(r'\.+',e): t='...'
        elif len(mem.get((q,e,j),()))==1: t=next(iter(mem[(q,e,j)]))
        if t is None:
            if not ids: print('|'.join(c))
        else: novas.append(i+'|'+t)
    if novas:
        s=open(R+'pt/%s.txt'%f,encoding='utf8').read() if os.path.exists(R+'pt/%s.txt'%f) else ''
        open(R+'pt/%s.txt'%f,'w',encoding='utf8',newline='\n').write(s.rstrip('\n')+('\n' if s else '')+'\n'.join(novas)+'\n')
    print('##### reaproveitadas',len(novas),*( [x.split('|')[0] for x in novas] if ids else []))
