r"""Lotes de tradução do VLR. Formato: n|quem|EN|JP ; tradução em traducao\vlr\pt\<lote>.txt: n|texto
Marcas dentro do texto: ^ = <K> (espera clique), ¶ = <N> (linha), _x_ = itálico, §x§ = negrito, <F:B>/<F:S> tamanho.
O começo (<F:..>) e o fim (<K><P><N> e espaços) saem do lote e voltam sozinhos na gravação, copiados do inglês."""
import re,os,sys,collections,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from vlr_textos import RAIZ
D=RAIZ+'/traducao/vlr'
FIM=re.compile(r'(?:\s|<K>|<P>|<N>|<S:N>|<F:N>|\\n)*$');INI=re.compile(r'^(?:<F:[BS]>|<N>|\s|\\n)*')
def parte(t):
    """-> começo, miolo, fim"""
    m=INI.match(t).group();r=t[len(m):];f=FIM.search(r).group()
    if '<S:N>' in f and re.search(r'<S:[IB]>',r[:len(r)-len(f)]):      # itálico até o fim: a marca de fechar fica no miolo
        k=f.index('<S:N>')+5
        if '<S:N>' not in f[k:] :return m,r[:len(r)-len(f)+k],f[k:]
    return m,r[:len(r)-len(f)],f
def curto(t):
    t=t.replace('^','ˆ').replace('<K>','^').replace('<N>','¶')
    t=re.sub(r'<S:I>(.*?)<S:N>',r'_\1_',t);return re.sub(r'<S:B>(.*?)<S:N>',r'§\1§',t).replace('|','¦')
def longo(t):
    t=re.sub(r'_(.+?)_',r'<S:I>\1<S:N>',t);t=re.sub(r'§(.+?)§',r'<S:B>\1<S:N>',t)
    return t.replace('^','<K>').replace('¶','<N>').replace('¦','|').replace('ˆ','^')
def jp(t):return re.sub(r'(<[KP]>|\s|　)+$','',re.sub(r'<[FS]:.>','',t)).replace('<K>','').replace('<P>','').replace('<N>','/').replace('　','').rstrip('/')
def linhas():
    for l in open(RAIZ+'/traducao/vlr_falas.tsv',encoding='utf8'):yield l.rstrip('\n').split('\t')
ORD=['s00_10','cabin','s00_20','ab_room','s00_30']
def ordem():
    """arquivos na ordem de tradução: história pela ordem dos números, fugas depois, sistema e arquivo no fim; variantes por último"""
    A=list(dict.fromkeys(l[0] for l in linhas()));h=[a for a in A if re.match(r's\d',a) and '_steam' not in a];f=[a for a in A if a not in h and not re.match(r'(sys|arc|lan)|s\d',a)]
    r=[a for a in A if a not in h and a not in f];return sorted(h)+sorted(f)+sorted(r,key=lambda a:('steam' not in a or 'joypad' in a,'ps4' in a,a))
def trivial(m):return not re.search(r'[A-Za-z0-9]',re.sub(r'<[^>]*>','',m))
AB={'ノベル':'nov','タブ無':'sem','Tenmyouji':'Ten','Clover':'Clo','Sigma':'Sig','Alice':'Ali','Luna':'Lun','Quark':'Qua','Akane':'Aka','Announcer':'Ann'}
if __name__=='__main__':
    os.makedirs(D+'/lotes',exist_ok=True);os.makedirs(D+'/pt',exist_ok=True)
    G=collections.defaultdict(list)
    for x in linhas():G[x[0]].append(x)
    ja={};tot=rep=tri=0;ix=[]
    for n,a in enumerate(ordem()):
        L=[]
        for k,(_,c,q,qj,e,j) in enumerate(G[a]):
            i,m,f=parte(e)
            if e in('<nil>','<FALTA>') or trivial(m):tri+=1;continue
            ch=(q,e,j)
            if ch in ja:rep+=1;continue
            ja[ch]=(a,c)
            if c.endswith('/name') and a!='language_en_us':q='nome'
            L.append(f"{k}|{AB.get(q,q)}|{curto(m)}|{jp(j) if j!='<FALTA>' else '-'}")
        for p in range(0,len(L),320):
            nome=f'{n:03d}_{a[:-6] if a.endswith("_en_us") else a}_{p//320}';open(f'{D}/lotes/{nome}.txt','w',encoding='utf8',newline='\n').write('\n'.join(L[p:p+320])+'\n');ix.append((nome,a,len(L[p:p+320])))
        tot+=len(L)
    open(D+'/lotes.tsv','w',encoding='utf8',newline='\n').write('\n'.join('\t'.join(map(str,x)) for x in ix)+'\n')
    print(len(ix),'lotes',tot,'frases a traduzir; repetidas',rep,'; só pontos/vazias',tri)
    # prova: juntar as partes devolve o original
    for x in linhas():
        i,m,f=parte(x[4]);assert i+longo(curto(m))+f==x[4],(x,curto(m))
