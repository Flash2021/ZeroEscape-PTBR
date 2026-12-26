r"""Gera traducao\lotes\*.txt (id|quem|EN|JP), na ordem da historia. Traducao vai em traducao\pt\<mesmo nome>: id|texto.
Marcas: ' e " = Ｓ/Ｄ ; [x] = 【x】 ; ^ = \x87Sh\x87R ; resto dos codigos fica como ⑳..."""
import sys,os,re,glob,collections
sys.path.insert(0,'ferramentas');import puzzle
HI=str.maketrans('ｦｧｨｩｪｫｬｭｮｯｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ｡､･','をぁぃぅぇぉゃゅょっあいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわん。、・')
def limpa(s,jp=False):
    s=s.replace('\n','\\n').replace('⑳f1.【⑳f0.','[').replace('⑳f1.】⑳f0.',']').replace('【','[').replace('】',']').replace('⑳h⑲','^')
    return s.translate(HI) if jp else s.replace('Ｓ',"'").replace('Ｄ','"')
ORD='A01b A01d M10a A11b A11d A12b A12d A12e B11b B11d B12b B12d B12e M20a A21b A21d A21e B21b B21d B21e C21b C21d C21e M30a A31b A31d A32b A32d B31b B31d B32b B32d C31b C31d C32b C32d M40a A41d A42b A42d Abad Bbad Aed1 Aed2 Aed3 Bed1 Bed2 Bed3 Bed4 Ced1 PreA PreB common'.split()
if __name__=='__main__':
    os.makedirs('traducao/lotes',exist_ok=True);os.makedirs('traducao/pt',exist_ok=True)
    G=collections.defaultdict(list)
    for l in open('traducao/falas.tsv',encoding='utf8'):
        a,k,c,t,q,e,j=l.rstrip('\n').split('\t')
        if a=='40672' or (a=='40718' and int(k)<71) or not re.sub(r'⑳[A-Z]\d+\.?|⑳n','',e).strip(): continue
        G[a].append((c,f"{k}|{q}{'*' if t=='Select' else ''}|{limpa(e)}|{limpa(j)}"))
    nome=lambda v:next((m[1] for c,_ in v if (m:=re.search(r'([A-Z][a-z]{2,3}\d?|[A-Z]\d\d[a-z])_',c)) and m[1] in ORD),'common')
    tot=0
    for a,v in G.items():
        n=nome(v)
        for i in range(0,len(v),330):
            s='\n'.join(x for _,x in v[i:i+330]);tot+=len(s);open(f'traducao/lotes/{ORD.index(n):02d}_{n}_{a}_{i//330}.txt','w',encoding='utf8').write(s)
    f=lambda x:x.decode('cp932','replace')
    for n in puzzle.PAR:
        D,SA,SB,_,_=puzzle.pares(n);L=[f"{i}|{f(q)[1:]}|{limpa(f(SA[i]))}|{limpa(f(SB[j]),1) if j is not None else ''}" for i,(q,j) in D.items() if re.search(rb'[A-Za-z0-9]|\x81',SA[i]) and SA[i][:1] not in b':$&_']
        for i in range(0,len(L),330):
            s='\n'.join(L[i:i+330]);tot+=len(s);open(f'traducao/lotes/80_puz_{n}_{i//330}.txt','w',encoding='utf8').write(s)
    print(len(os.listdir('traducao/lotes')),'lotes',tot,'caracteres')
