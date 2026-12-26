"""Junta todas as falas (saida/pente/tudo.tsv: arq id quem EN JP PT) e varre: ortografia, PT-PT, repetições, pontuação, resto de EN/JP."""
import re,os,collections
from spellchecker import SpellChecker
os.makedirs('saida/pente',exist_ok=True);R=[];L={}
for n in sorted(os.listdir('traducao/lotes')):
    a=re.search(r'_(\d{5})_\d+\.txt',n)[1]
    if a not in L: L[a]=dict(x.split('|',1) for x in open(f'traducao/pt/{a}.txt',encoding='utf8').read().strip().split('\n'))
    for x in open('traducao/lotes/'+n,encoding='utf8').read().split('\n'):
        c=(x.split('|')+['']*4)[:4]
        if c[0]: R.append([a]+c+[L[a].get(c[0],'')])
open('saida/pente/tudo.tsv','w',encoding='utf8').write('\n'.join('\t'.join(r) for r in R))
lim=lambda s:re.sub(r'⑳(?:X\d+\.?|[A-Zf-z]\d*\.?)|⑳|▼',' ',s).replace('^',' ')
o=open('saida/pente/achados.txt','w',encoding='utf8');p=lambda *a:print(*a,sep='\t',file=o)
sp=SpellChecker(language='pt');C=collections.Counter();ex={}
for r in R:
    for w in re.findall(r"[A-Za-zÀ-ÿ]+(?:-[A-Za-zÀ-ÿ]+)*",lim(r[5])):
        C[w]+=1;ex.setdefault(w,r)
low=collections.Counter()
for w,k in C.items(): low[w.lower()]+=k
desc=[w for w in low if len(w)>1 and w not in sp and not all(q in sp for q in w.split('-'))]
open('saida/pente/desconhecidas.txt','w',encoding='utf8').write(' '.join(f'{w}{low[w] if low[w]>1 else ""}' for w in sorted(desc)))
T={'dupla':r'\b(\w{2,}) \1\b','ptpt':r"\b(teu|teus|tua|tuas|tu|contigo|estás|vós|comboio|telemóvel|ecrã|autocarro|rapariga|casa de banho|facto|equipa|connosco|pequeno-almoço|frigorífico|gelado|miúd[oa]s?|fixe|gajo|estou a \w+r|está a \w+r|estava a \w+r)\b",
'enclise':r'\b[A-Za-zÀ-ÿ]+-(me|te|se|lo|la|los|las|lhe|lhes|nos|o|a|os|as|no|na)\b','espaco':r' [,.!?;:]|,[A-Za-z]|  +\w|\?\w|!\w|[a-z]\.[A-Z]|,,|\.\.\.\.|(?<!\.)\.\.(?!\.)',
'jp':r'[\u3040-\u30ff\u4e00-\u9fff]','concord':r'\b(o|um|do|no|ao|esse|este|aquele|meu|seu) (porta|chave|pulseira|sala|cabine|mão|vez|coisa|pessoa|mesa|gaveta|caixa|água|parede|senha|luz|tela|palavra)\b|\b(a|uma|da|na|à|essa|esta|aquela|minha|sua) (navio|jogo|número|corpo|quarto|cofre|elevador|corredor|mapa|cartão|armário|papel|espelho|botão|lugar|tempo|homem|problema)\b',
'crase':r'\bà (um|uma|esse|essa|este|ele|ela|você|\w+ar|\w+er|\w+ir)\b|\bas vezes\b|\bvou a (sala|cabine|porta)\b','porque':r'\bpor que\b[^?]*[.!]|\bporque\b[^.!]{0,40}\?$|\bporquê\b(?<!o porquê)','houve':r'\b(haviam|houveram|fazem \w+ anos|a gente \w+mos|nós vai|mim \w+r|menas|seje|esteje|perca de|mais \w+ do que nunca antes|há \w+ \w+ atrás|meia (tonta|morta|estranha|louca|perdida))\b',
'mau':r'\b(mau)\b|\bmal (humor|cheiro|tempo|sinal|pressentimento)\b|\bmas (alto|forte|perto|um pouco|tarde)\b|\ba onde\b|\bafim de\b|\bcom certeza\b\b|\bconcerteza\b|\bderrepente\b|\bencima\b|\bapartir\b','ce':r'\bcê\b|\bpra\b|\bpro\b|\btá\b|\bcês\b','inic':r'^[a-zà-ÿ]'}
for k,x in T.items():
    for r in R:
        t=lim(r[5]).strip();m=re.search(x,t,0 if k in('inic','espaco') else re.I)
        if m: p(k,r[0],r[1],r[2],m[0],t)
o.close();print(len(R),len(desc),len(low))
print(collections.Counter(x.split('\t')[0] for x in open('saida/pente/achados.txt',encoding='utf8')))
