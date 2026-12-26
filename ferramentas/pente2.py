"""Pente fino 2 (depois de pente.py): números, gênero de quem fala, espaços, ênclise em fala, 'cê'/'tava', pontuação."""
import re,collections,unicodedata,sys
R=[l.split('\t') for l in open('saida/pente/tudo.tsv',encoding='utf8').read().split('\n')]
lim=lambda s:re.sub(r'⑳(?:X\d+\.?|[A-Zf-z]\d*\.?)|⑳|▼','',s)
nk=lambda s:unicodedata.normalize('NFKC',s)
O={k:open(f'saida/pente/{k}.txt','w',encoding='utf8') for k in('num','genero','espaco','enclise','ce','pont')};N=collections.Counter()
def p(k,r,x=''):
    N[k]+=1;print(r[0],r[1],r[2],x,lim(r[5]),'|| EN',lim(r[3])[:150],'|| JP',lim(nk(r[4]))[:90],file=O[k])
H={'淳平','セブン','サンタ','一宮','ニルス','ニルス２','ゼロ','本郷','HERO'};M={'紫','八代','四葉','茜','茜２'}
adj=r'(cansad|preocupad|sozinh|enganad|errad|assustad|confus|perdid|surpres|pres|tranquil|convencid|nervos|chei|pront|ferrad|tont|mort|viv|velh|sequestrad|trancad|irritad|animad|aliviad|satisfeit|curios|acostumad|obrigad|ocupad|vigiad|desesperad|chocad|atordoad|bêbad|loc|malu[cq]|louc|segur|cert|distraíd|agradecid|decidid|apavorad|desmaiad|acordad|parad|sentad|deitad|enjoad|ansios|desligad|médic|enfermeir|funcionári|filh|calm|quiet|bobo|idiot)'
eu=r'\b(estou|tô|sou|fiquei|estava|tava|era|fui|me sinto|me senti|ando|acabei|continuo|vou ficar|vou acabar|estive|eu)\s+(?:(?:um pouco|meio|muito|bem|tão|toda|todo|mais|só|até|já|ainda|completamente|totalmente|meio que|uma|um)\s+)*'
for r in R:
    e,j,t=lim(nk(r[3])),lim(nk(r[4])),lim(r[5]);w=r[2]
    f=lambda s:collections.Counter(re.findall(r'\d+',re.sub(r'(?<=\d)[,.](?=\d{3})','',s)))
    if j and f(t)!=f(j) and f(t)!=f(e): p('num',r)
    m=re.search(eu+adj+r'(o|a)s?\b',t,re.I)
    if m and ((w in M and m[3]=='o') or (w in H and m[3]=='a')): p('genero',r,'<'+m[0]+'>')
    m=re.search(r'\bobrigad[oa]\b',t,re.I)
    if m and ((w in M and m[0][-1]=='o') or (w in H and m[0][-1]=='a')): p('genero',r,'<'+m[0]+'>')
    u=re.sub(r'\^',' ',re.sub(r'⑳(?:X\d+\.?|[A-Zf-z]\d*\.?)|⑳|▼','',r[5]))
    if re.search(r'\S  +\S|\w [,.!?;:](?!\.\.)|[,;:][A-Za-zÀ-ÿ]|[!?][A-Za-zÀ-ÿ]|\w\.[A-ZÀ-Ý]\w|,,|(?<!\.)\.\.(?!\.)|\.{4}|\( | \)|\[ | \]',u): p('espaco',r)
    if w and w not in('主観','*') and re.search(r"\b[A-Za-zÀ-ÿ]*[aeioum]-(me|te|se|lhe|lhes|nos|o|a|os|as)\b",t) and not re.search(r'\b(\w)-\1\b|\bO-O|A-A',t): p('enclise',r)
    if re.search(r'\bcês?\b',t,re.I): p('ce',r)
    q=t.rstrip(' ▼"”])').endswith('?');jq=bool(re.search(r'[?？][」』")\]]*$',j.strip()));eq=e.strip(' "\'').endswith('?')
    if q!=jq and q!=eq and j: p('pont',r)
    if t.count('"')%2 and not(e.count('"')+e.count('Ｄ')+r[3].count('Ｄ'))%2: p('pont',r,'ASPAS')
    if t.count('[')!=t.count(']') or t.count('(')!=t.count(')'): p('pont',r,'COLCH')
print(N)
