"""Junta os textos EN e JP do VLR por código -> traducao/vlr_falas.tsv
colunas: arquivo, caminho da chave, quem(EN), quem(JP), EN, JP  (\\n escapado)."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vlr_textos as v
def folhas(x,c=()):
    if isinstance(x,dict):
        for a,b in x.items():
            yield from folhas(b,c+((a.decode() if isinstance(a,bytes) else str(int(a))),))
    elif isinstance(x,bytes): yield c,x.decode('utf8')
def main():
    A=v.carrega();L=[];S=dict(so_en=0,so_jp=0)
    for n in sorted(A):
        if '_en_us' not in n:continue
        e=dict(folhas(A[n][2]));j=dict(folhas(A[n.replace('_en_us','_ja')][2]))
        for c in list(e)+[c for c in j if c not in e]:
            if c[-1]=='name' and len(c)==2 and n[:8]!='language':continue
            S['so_en']+=c not in j;S['so_jp']+=c not in e
            f=lambda d,k:d.get(k,'<FALTA>').replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t')
            q=c[:-1]+('name',)
            L.append((n,'/'.join(c),f(e,q) if q in e else '',f(j,q) if q in j else '',f(e,c),f(j,c)))
    open(v.RAIZ+'/traducao/vlr_falas.tsv','w',encoding='utf8',newline='\n').write('\n'.join('\t'.join(x) for x in L)+'\n')
    return L,S
if __name__=='__main__':
    import collections,re
    L,S=main();print(len(L),S)
    def pal(t):return len(re.sub(r'<[^>]*>',' ',t).split())
    G=collections.defaultdict(lambda:[0,0,0]);U=set();tot=0
    for n,c,q,qj,e,j in L:
        g='história' if re.match(r's\d',n) else 'sistema/arquivos '+n if n[:3] in('sys','arc','lan') else 'fuga'
        G[g][0]+=1;G[g][1]+=e in('<nil>','<FALTA>');G[g][2]+=pal(e)
        if e not in U:U.add(e);tot+=pal(e)
    for g,x in sorted(G.items()):print(g,'textos/nil/palavras',x)
    print('textos diferentes',len(U),'palavras sem repetir',tot)
    print(collections.Counter(q for n,c,q,*_ in L).most_common(40))
    print(collections.Counter(t for x in L for t in re.findall(r'<[^>]*>',x[4])).most_common(60))
    print('JP',collections.Counter(t for x in L for t in re.findall(r'<[^>]*>',x[5])).most_common(40))
