r"""Traduções do VLR: lê traducao\vlr\pt\*.txt (n|texto), copia para as falas repetidas e as variantes, traduz os nomes e confere.
uso: vlr_pt.py            -> confere tudo o que já foi traduzido (saida\vlr_achados.txt)
le() -> {(arquivo,n): texto curto}; completa() -> {(arquivo, caminho): texto final com as marcas do jogo}"""
import re,os,sys,glob,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_textos import RAIZ
from vlr_lotes import linhas,parte,curto,longo,ordem,trivial
D=RAIZ+'/traducao/vlr'
NOMES={'Girl':'Garota','Announcer':'Anúncio','Operator':'Controlador','Masked Man':'Homem Mascarado','Old Woman':'Idosa','Detective':'Detetive','Newscaster':'Apresentadora','Woman':'Mulher','Doctor':'Doutor','Young Boy':'Menino','Rabbit':'Coelho','Old Man':'Velho','Woman A':'Mulher A','Woman B':'Mulher B','Euler':'Hata-san',"Woman's Voice":'Bela mulher','Jenny':'Yoroshiku-san','Automated Message':'Membro do partido','46137.0':'Cavalheiro','***':'Assassino'}
IGUAIS={'Sigma','Phi','Clover','Luna','Tenmyouji','Alice','Dio','K','Zero','Quark','Akane','G-OLM','Kyle','ノベル','タブ無','PRINT','？？？','?','sysmes',''}
def indice():
    """nome do lote -> arquivo"""
    return {l.split('\t')[0]:l.split('\t')[1] for l in open(D+'/lotes.tsv',encoding='utf8')}
def grupos():
    G=collections.defaultdict(list)
    for x in linhas():G[x[0]].append(x)
    return G
def le(avisa=print):
    I=indice();o={}
    for p in sorted(glob.glob(D+'/pt/*.txt')):
        a=I[os.path.basename(p)[:-4]]
        for i,l in enumerate(open(p,encoding='utf8').read().split('\n'),1):
            if not l:continue
            n,s,t=l.partition('|')
            if not(s and n.isdigit()):avisa('LINHA',os.path.basename(p),i,l[:80]);continue
            if (a,int(n)) in o and o[a,int(n)]!=t:avisa('DUPLA',a,n,t[:80])
            o[a,int(n)]=t
    return o
def base(a):return re.sub(r'_en_us.*','',a)
MUDOS={'','Announcer','ノベル','タブ無','PRINT','？？？','?','sysmes'}
def curta(q,j):
    """resposta curta de personagem: depende da pergunta da cena, nunca é copiada sozinha"""
    return q not in MUDOS and len(re.sub(r'<[^>]*>|[\s　…。、！？!?―ー～]','',j))<=10
def completa(T=None,G=None):
    """devolve (texto por (arquivo,caminho), faltando)"""
    T=T or le();G=G or grupos();ja={};o={};falta=collections.Counter();porchave={}
    comlote={a for a,_ in T}
    for a in ordem():
        for k,(_,c,q,qj,e,j) in enumerate(G[a]):
            if e in('<nil>','<FALTA>'):continue
            i,m,f=parte(e)
            if q in NOMES and c.endswith('/text'):o[a,c[:-4]+'name']=NOMES[q]
            if trivial(m) and (a,k) not in T:continue      # o inglês às vezes só tem '!' onde o japonês tem fala: a linha própria vale
            t=longo(T[a,k]) if (a,k) in T else None
            if t is not None:ja.setdefault((q,e,j),t)      # a primeira tradução vale para as repetidas; uma linha própria (n|texto) muda só aquela cena
            elif a in comlote and curta(q,j):t=None      # tem de ter linha própria (aparece como CURTA na conferência)
            else:t=ja.get((q,e,j))
            if t is not None:
                o[a,c]=i+t+f
                if '_steam' in a or (base(a),c) not in porchave:porchave[base(a),c]=i+t+f
    v='s77_77_Tai_Ken_Ban_en_us';w=v.replace('_en','_steam_en');igual={x[1]:x[4:] for x in G[v]}
    for x in G[w]:      # demonstração da Steam: a cena é a mesma, fala por fala
        if (v,x[1]) in o and igual[x[1]]==x[4:]:o[w,x[1]]=o[v,x[1]]
    for a in ordem():
        for k,(_,c,q,qj,e,j) in enumerate(G[a]):
            if e in('<nil>','<FALTA>') or trivial(parte(e)[1]) or (a,c) in o:continue
            if a.startswith(('system','archive','language')) and '_steam' not in a and (base(a),c) in porchave:o[a,c]=porchave[base(a),c]      # versões de console: não aparecem no PC
            elif re.search('ps4',a) and (base(a),c) in porchave:o[a,c]=porchave[base(a),c]
            else:falta[a]+=1
    return o,falta
ING=re.compile(r"\b(the|you|your|and|is|are|was|what|this|that|with|have|not|but|they|she|his|her|it's|don't|I'm|can't|there|from|just|like|know|think|yeah|okay|well|right|hey|door|game|room|key|card)\b",re.I)
PTPT=re.compile(r"\b(teu|teus|tua|tuas|tu|contigo|estás|vós|comboio|telemóvel|ecrã|autocarro|rapariga|casa de banho|facto|equipa|connosco|pequeno-almoço|frigorífico|miúd[oa]s?|fixe|gajo|está a \w+r|estou a \w+r|estava a \w+r|cê|cês)\b",re.I)
ENC=re.compile(r"\b[A-Za-zÀ-ÿ]*[aeioum]-(me|te|se|lhe|lhes|nos|o|a|os|as|lo|la|los|las)\b")
DUP=re.compile(r'\b(\w{2,}) \1\b',re.I)
ESP=re.compile(r' [,.!?;:](?!\.\.)|[,;][A-Za-zÀ-ÿ]|\w  +\w|[a-zà-ÿ][.!?][A-ZÀ-Ý]|,,|\.{4,}|(?<!\.)\.\.(?!\.)')
JAP=re.compile(r'[\u3041-\u30f6\u4e00-\u9fff]')
def confere():
    from vlr_mede import Med,limpa
    G=grupos();A=[];av=lambda *x:A.append('\t'.join(map(str,x)));T=le(av);M=Med(1550,RAIZ+'/saida/vlr') if glob.glob(RAIZ+'/saida/vlr/01550_*') else Med(1550)
    alvo=collections.defaultdict(set)
    for p in glob.glob(D+'/lotes/*.txt'):
        n=os.path.basename(p)[:-4];alvo[n]={int(l.split('|',1)[0]) for l in open(p,encoding='utf8') if l.strip()}
    I=indice();feitos=collections.defaultdict(set)
    for a,k in T:feitos[a].add(k)
    porarq=collections.defaultdict(set)
    for n,s in alvo.items():porarq[I[n]]|=s
    for a,s in feitos.items():
        x=[k for k in s-porarq[a] if not(k<len(G[a]) and G[a][k][4] not in('<nil>','<FALTA>'))]      # linha própria de fala repetida é válida
        if x:av('SOBRA',a,sorted(x)[:20])
    O=completa(T,G)[0]
    for a in feitos:
        x=[k for k,g in enumerate(G[a]) if not('_Ban_steam' in a and (a,g[1]) in O) and k not in feitos[a] and k not in porarq[a] and g[4] not in('<nil>','<FALTA>') and not trivial(parte(g[4])[1]) and curta(g[2],g[5])]
        if x:av('CURTA',a,len(x),x[:40])
    for n,s in sorted(alvo.items()):
        if os.path.exists(f'{D}/pt/{n}.txt') and s-feitos[I[n]]:av('FALTA',n,len(s-feitos[I[n]]),sorted(s-feitos[I[n]])[:20])
    for (a,k),t in sorted(T.items()):
        _,c,q,qj,e,j=G[a][k];m=curto(parte(e)[1]);r=(a,k,q,t,'|| '+m[:140],'|| '+j[:100])
        if t.count('^') not in(m.count('^'),parte(j)[1].count('<K>')):av('ESPERA',*r)
        if t.count('_')%2 or t.count('§')%2:av('MARCA',*r)
        if sorted(re.findall('<[^>]*>',t))!=sorted(re.findall('<[^>]*>',m)):av('TAG',*r)
        if t!=t.strip():av('BORDA',*r)
        if not t:av('VAZIA',*r)
        s=re.sub('<[^>]*>','',t.replace('^','').replace('_','').replace('§','').replace('¶','\n').replace('ˆ','^').replace('¦','|'))
        x=[ch for ch in s if ord(ch) not in M.w and ch not in '\n…']
        if x:av('LETRA',''.join(sorted(set(x))),*r)
        for nome,rx in(('INGLES',ING),('PTPT',PTPT),('ENCLISE',ENC),('REPETE',DUP),('ESPACO',ESP),('JAPONES',JAP)):
            g=rx.search(re.sub(r'<[^>]*>|Free the Soul|GO TO THE|TO THE|THE NINETH','',re.sub(' ?¶',' ',t.replace('^','')).replace('\\t  ','')))
            if g:av(nome,g[0],*r)
        if t.count('"')%2 and not m.count('"')%2:av('ASPAS',*r)
        if t.count('(')!=t.count(')') and m.count('(')==m.count(')'):av('PARENTESE',*r)
        if s.strip()==re.sub(r'[\^_§]','',m).strip() and len(s)>14:av('IGUAL',*r)
    o,falta=completa(T,G);pagina(o,G,M,av)
    os.makedirs(RAIZ+'/saida',exist_ok=True);open(RAIZ+'/saida/vlr_achados.txt','w',encoding='utf8').write('\n'.join(A)+'\n')
    N=sum(len(s) for s in alvo.values());V=sum(k in porarq[a] for a,k in T);print('frases',V,'de',N,f'({V*100/N:.1f}%)','| textos gravados',len(o));print(collections.Counter(x.split('\t')[0] for x in A));return o
def pagina(o,G,M,av):
    """junta as falas de cada página e mede: diálogo/fuga 3 linhas de 798 px, romance 16 de 744 px"""
    from vlr_mede import limpa
    for a in G:
        if not any(k[0]==a for k in o) if False else a.startswith(('sys','arc','lan')):continue
        hist=re.match(r's\d',a);cur='';tem=False;ant=None
        def fecha(t,q,c,tem):
            if not tem:return
            w,mx=(744,16) if q=='ノベル' else (798,3);n=len(M.linhas(limpa(t).rstrip('\n'),w))
            if n>mx and q not in('PRINT','sysmes'):av('PAGINA',n,a,c,q,limpa(t)[:400].replace('\n','¶'))
        for _,c,q,qj,e,j in G[a]:
            if e in('<nil>','<FALTA>') or not c.endswith('text') or 'select' in c:continue
            t=o.get((a,c));u=t if t is not None else e
            if not hist:fecha(u,q,c,t is not None);continue
            tipo=q if q=='ノベル' else 'd'
            if ant!=tipo and cur:fecha(cur,qa,ca,tem);cur='';tem=False
            ant=tipo;cur+=u;tem|=t is not None;qa=q;ca=c
            if '<P>' in u:fecha(cur,q,c,tem);cur='';tem=False
        if cur:fecha(cur,qa,ca,tem)
if __name__=='__main__':confere()
