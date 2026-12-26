"""Padroniza o jeito de falar (24/12): lê saida/pente/tudo.tsv, regrava traducao/pt. Mostra o que mudou em saida/pente/mudou.txt"""
import re,os,collections
R=[l.split('\t') for l in open('saida/pente/tudo.tsv',encoding='utf8').read().split('\n')]
P=collections.defaultdict(dict);tr={}
for r in R:P[r[0]][r[1]]=r[5]
def cx(m,n): return n[0].upper()+n[1:] if m[0][0].isupper() else n
E={'está':'tá','estou':'tô','estão':'tão','estava':'tava','estavam':'tavam','estamos':'tamos','estávamos':'távamos'}
cod=r'(⑳(?:X\d+\.?|[A-Zf-z]\d*\.?))'
def fora(t,f): return ''.join(x if x.startswith('⑳') else f(x) for x in re.split(cod,t))
def ta(t): return re.sub(r'(?<![\w-])(está|estou|estão|estavam|estava|estamos|estávamos)\b(?!-)',lambda m:cx(m,E[m[1].lower()]),t,flags=re.I)
Q={'pro':'para o','pros':'para os','pra':'para','pras':'para as'}
def para(t): return re.sub(r'\b(pro|pros|pra|pras)\b',lambda m:cx(m,Q[m[1].lower()]),t,flags=re.I)
def pra(t):
    t=re.sub(r'\bpara (os?)\b(?= [a-zà-ÿ\[]*)',lambda m:cx(m,'pr'+m[1]),t,flags=re.I)
    t=re.sub(r'\bpara (as?)\b(?= )',lambda m:cx(m,'pra'+m[1][1:]),t,flags=re.I)
    return re.sub(r'(?<!não )(?<!nunca )\bpara (?!de\b|por\b|aí\b|com isso\b|aí\b)',lambda m:cx(m,'pra '),t,flags=re.I)
def ce(t): return re.sub(r'\b(cês?)\b',lambda m:cx(m,'vo'+m[1].lower()),t,flags=re.I)
FIX={('40723','348'):('Acalme-se','Calma'),('40723','702'):('Trata-se do','É sobre o'),('40723','817'):('chega-se ao','a gente chega ao'),('40715','202'):('chega-se ao','a gente chega ao'),('40669','229'):('mexam-se','andem logo'),('40734','12'):('Usava-se','Era usado'),('40685','77'):('células mantendo-as vivas','células sem que elas morram'),('40671','161'):('Mexam-se','Andem'),('40697','202'):('Colocam-se duas cobaias','São colocadas duas cobaias'),('40697','203'):('Mostra-se uma imagem para Q','Uma imagem é mostrada para Q'),('40697','229'):('somando-se a isso o "perigo"','quando o "perigo" se soma a isso'),('40735','85'):('Lembrem-se do Ace','Lembrem do caso do Ace'),('40743','342'):('Passaram-se mais 81 segundos','E mais 81 segundos se passaram'),('40678','480'):('prepare-se','se prepare'),('40723','587'):('abdômen','abdome'),
('40715','400'):('Cradle Farmacêutica','Farmacêutica Cradle'),('40715','404'):('Cradle Farmacêutica','Farmacêutica Cradle')}
o=open('saida/pente/mudou.txt','w',encoding='utf8');N=collections.Counter()
for r in R:
    a,i,w,t0=r[0],r[1],r[2].replace('２',''),r[5];t=t0
    if (a,i) in FIX: x,y=FIX[a,i];assert re.sub(cod,'',t).find(x)>=0 and x in t,(a,i,t);t=t.replace(x,y)
    if a in('40700','40731','40734') and 'ponte de comando' in t: t=t.replace('ponte de comando','casa do leme')
    if '"' not in t and '│' not in t:
        if w in('サンタ','セブン','四葉','桃色髪','銀髪','岩男') and not re.search(r'\b[Ee]-[Ee]st',t): t=fora(t,ta)
        if w=='サンタ': t=fora(t,ce)
        if w in('八代','ニルス','一宮','踊り子','王子'): t=fora(t,para)
        if w in('紫','茜','サンタ','セブン','四葉') or (w=='HERO' and a!='40703' and not re.search(r'^・|[Uu]se |Clique|Toque|Selecione',t)): t=fora(t,pra)
    if t!=t0: N[w]+=1;P[a][i]=t;print(a,i,w,re.sub(cod,'',t0),'=>',re.sub(cod,'',t),file=o)
for a in P: open(f'traducao/pt/{a}.txt','w',encoding='utf8',newline='\n').write('\n'.join(f'{i}|{t}' for i,t in P[a].items())+'\n')
o.close();print(N,sum(N.values()))
