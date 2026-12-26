"""Pente fino do VLR: junta as falas como vão para o jogo (saida/vlr_pente/saida/pente/tudo.tsv) e passa as três varreduras do 999 com os personagens do VLR"""
import os,sys,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/ferramentas')
from vlr_insere import le_pt
from vlr_pt import grupos
G=grupos();O=le_pt();D=R+'/saida/vlr_pente';os.makedirs(D+'/saida/pente',exist_ok=True)
li=lambda s:re.sub(r'<N>|\\n|\n',' ',s) ;tira=lambda s:re.sub(r'<[^>]*>|\\t|\t','',li(s)).strip()
L=[]
for a in G:
    for k,(_,c,q,qj,e,j) in enumerate(G[a]):
        if (a,c) in O and not('_en_us' in a and a.startswith(('system','archive','language')) and '_steam' not in a):L.append('\t'.join((a.replace('_en_us',''),str(k),q or '',tira(e or ''),tira(j or ''),tira(O[a,c]))))
v=set();L=[x for x in L if not(x.split('\t',2)[2] in v or v.add(x.split('\t',2)[2]))]
open(D+'/saida/pente/tudo.tsv','w',encoding='utf8').write('\n'.join(L));os.chdir(D);print(len(L),'falas diferentes')
H="{'Sigma','Tenmyouji','Dio','K','Quark','Kyle','Zero','Young Boy','Old Man','Masked Man'}";M="{'Phi','Clover','Luna','Alice','Akane','Girl','Old Woman'}"
s=open(R+'/ferramentas/pente.py',encoding='utf8').read();i=s.index('for n in sorted(');j=s.index("open('saida/pente/tudo.tsv'")
exec(compile(s[:i]+"R=[l.split('\\t') for l in open('saida/pente/tudo.tsv',encoding='utf8').read().split('\\n')]\n"+s[s.index('\n',j)+1:],'pente','exec'),{})
s=open(R+'/ferramentas/pente2.py',encoding='utf8').read();s=re.sub(r"^H=\{.*?\};M=\{.*?\}$",f"H={H};M={M}",s,flags=re.M)
exec(compile(s,'pente2','exec'),{})
s=open(R+'/ferramentas/pente3.py',encoding='utf8').read();sys.stdout=open('saida/pente/p3.txt','w',encoding='utf8');exec(compile(s,'pente3','exec'),{});sys.stdout=sys.__stdout__
