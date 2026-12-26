r"""Falas cortadas no inglês (<nil>) cujo dono NÃO é o da linha de cima: mostra onde o português as encaixou.
uso: vlr_dono.py   (todos os lotes já traduzidos)"""
import sys,os,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_pt import grupos,indice,D
from vlr_lotes import parte
G=grupos();I=indice();T=0
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/traducao/vlr/pt/'
from vlr_pt import completa
P={}
for f in sorted(glob.glob(R+'*.txt')):
    l=os.path.basename(f)[:-4];d={}
    for s in open(f,encoding='utf8'):
        if '|' in s:
            n,t=s.rstrip('\n').split('|',1)
            if n.isdigit():d[int(n)]=t
    P.setdefault(I.get(l),{}).update(d)
for a,d in P.items():
    if a is None:continue
    L=G[a];n=0
    while n<len(L):
        if L[n][4]=='<nil>' and L[n][5] not in('<nil>','<FALTA>'):
            i=n
            while n<len(L) and L[n][4]=='<nil>':n+=1
            ant=L[i-1] if i else None
            dif=[k for k in range(i,n) if ant and L[k][5] not in('<nil>','<FALTA>') and L[k][3]!=ant[3] and re.search(r'[\u3041-\u30fa\u4e00-\u9fff]',L[k][5])]
            if dif and any(abs(q-i)<40 for q in d):
                T+=1;print('##',L[i][0],i)
                for k in range(i-1,min(n+1,len(L))):
                    print(f'  {k}|{L[k][3][:4]}|{"NIL" if L[k][4]=="<nil>" else "   "}|{re.sub("<[^>]*>","",L[k][5])}|| {d.get(k,"")}')
        else:n+=1
print('casos',T)
