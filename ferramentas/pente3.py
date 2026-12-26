"""Pente fino 3: números por extenso x japonês; [n] e (n) exatos; mesma fala JP com PT diferente; termos."""
import re,collections,unicodedata
R=[l.split('\t') for l in open('saida/pente/tudo.tsv',encoding='utf8').read().split('\n')]
cd=lambda s:re.sub(r'⑳(?:X\d+\.?|[A-Zf-z]\d*\.?)|⑳|▼','',s)
def nj(s): return unicodedata.normalize('NFKC',cd(s))
W=dict(zip('zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove vinte trinta quarenta cinquenta sessenta setenta oitenta noventa cem mil'.split(),list(range(21))+[30,40,50,60,70,80,90,100,1000]))
W.update({'uma':1,'duas':2,'primeiro':1,'primeira':1,'segundo':2,'segunda':2,'terceiro':3,'terceira':3,'quarto':4,'quarta':4,'quinto':5,'quinta':5,'sexto':6,'sexta':6,'sétimo':7,'sétima':7,'oitavo':8,'oitava':8,'nono':9,'nona':9,'década':10,'par':2,'dupla':2,'ambos':2,'ambas':2,'metade':2,'meio':2,'trio':3,'dezena':10,'dezenas':10,'centenas':100,'século':100,'dobro':2,'outra':2,'outro':2,'catorze':14,'duzentos':200,'trezentos':300,'dúzia':12,'décima':10,'quarteto':4})
n=0
for r in R:
    if not r[4]: continue
    j=nj(r[4]);t=nj(r[5]).replace('.000','000')
    a=set(int(x) for x in re.findall(r'\d+',re.sub(r'(?<=\d),(?=\d{3})','',j)))-{0,1}
    b=set(int(x) for x in re.findall(r'\d+',re.sub(r'(?<=\d)\.(?=\d{3})','',t)))|{W[w] for w in re.findall(r'[a-zà-ÿ]+',t.lower()) if w in W}
    e=set(int(x) for x in re.findall(r'\d+',nj(r[3])))
    f=[x for x in a if x not in b]
    if f and '│' not in r[5]: n+=1;print('NUM',r[0],r[1],f,t[:150],'|| JP',j[:90])
    for q in(r'\[(\d)\]',r'\((\d)\)'):
        x,y,z=(sorted(re.findall(q,nj(k))) for k in(r[4],r[5],r[3]))
        if set(y)-set(x)-set(z): print('MARCA',r[0],r[1],y,x,t[:150],'|| JP',j[:90])
print(n)
