"""traducao/pt/<arquivo>.txt (id|texto) contra os lotes: codigos, letras, sobra de ingles/PT-PT, tamanho. Uso: confere.py [arquivo]"""
import re,os,sys,collections
sys.path.insert(0,'ferramentas');import fonte
cod=lambda s:sorted(re.findall(r'⑳(?:X\d+\.?|[A-Zf-z]\d*\.?)|▼|│',s))
ruim=re.compile(r"\b(the|you|and|what|this|that|tu|teu|tua|contigo|telemóvel|ecrã|autocarro)\b|\b\w+[aeiourszm]-(me|te|lhe|lhes)\b",re.I)
L=collections.defaultdict(dict)
for n in sorted(os.listdir('traducao/lotes')):
    a=re.search(r'_(\d{5})_\d+\.txt',n)[1]
    for x in open('traducao/lotes/'+n,encoding='utf8').read().split('\n'): L[a][x.split('|')[0]]=x.split('|')
fim=0
for a in L:
    p=f'traducao/pt/{a}.txt'
    if not os.path.exists(p) or (len(sys.argv)>1 and a not in sys.argv[1:]): continue
    P=dict(x.split('|',1) for x in open(p,encoding='utf8').read().strip().split('\n'));fim+=len(P)
    ks=list(L[a]);mx=max(ks.index(i) for i in P if i in L[a]);f=[i for i in ks[:mx+1] if i not in P]
    print(a,len(P),'/',len(ks),'pulados',f,'sobram',[i for i in P if i not in L[a]])
    for i in P.keys()&L[a].keys():
        e,t=L[a][i][2],P[i]
        if cod(e)!=cod(t): print(a,i,'CODIGO',e,'=>',t)
        if ruim.search(t): print(a,i,'PALAVRA',t)
        if len(t)>max(170,len(e)*1.5): print(a,i,'LONGA',len(e),len(t))
        try: fonte.codifica(t.replace('⑳','').replace('^',''))
        except Exception as x: print(a,i,'LETRA',x)
print('feitas',fim,'de',sum(map(len,L.values())))
