r"""Ajustes automáticos sobre as traduções do VLR (usado por vlr_insere.le_pt):
ps4(t): troca os nomes dos botões do Xbox pelos do controle de PlayStation;  colunas(o,G): recalcula os \t das telas de botões para a coluna do ":" ficar alinhada."""
import re,os,sys,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_textos import RAIZ
TS=50      # px por parada de tabulação na fonte 1550 (26 px), medido pelo inglês: 49,0 a 50,6
BOT={'A':'X','B':'Círculo','X':'Quadrado','Y':'Triângulo','LB':'L1','RB':'R1','START':'OPTIONS','BACK':'SHARE'}
_b='(?:LB|RB|START|BACK|[ABXY])';_r=re.compile(rf'((?:\b(?:[Aa]perte|[Ss]egur\w+|[Ss]olt\w+|com|[Bb]ot(?:ão|ões)|[Uu]se)|:) (?:os botões |o botão )?)({_b}(?:(?:, | e | ou ){_b})*)(?![\wÀ-ÿ])')
def ps4(t):
    f=lambda m:m[1]+re.sub(_b,lambda n:BOT[n[0]],m[2]);return _r.sub(f,t.replace('\\t','\t')).replace('\t','\\t')
def aplica_ps4(o,G):
    n=[]
    for b in('archive','system'):
        J={x[1]:x[4] for x in G[b+'_en_us_steam_joypad']};a=b+'_en_us_steam_joypad_ps4'
        for x in G[a]:
            k=(a,x[1])
            if k in o and J.get(x[1])!=x[4]:
                t=o[k];o[k]=ps4(t);n.append((x[1],x[4],t,o[k]))
    return n
def colunas(o,G):
    from vlr_mede import Med,limpa
    M=Med(1550,RAIZ+'/saida/vlr');larg=lambda t:M.larg(re.sub('<[^>]*>','',t));rel=[]
    def fim(t,x=0):      # posição depois do texto com \t
        for p in re.split(r'(\\t)',t):x=(int(x//TS)+1)*TS if p=='\\t' else x+larg(p)
        return x
    for a in G:
        if not a.startswith('archive_en_us'):continue
        blo=[];pag=None
        for x in G[a]:
            p=x[1].rsplit('/',1)[0]
            if (a,x[1]) not in o or '\\t' not in x[4]:
                if (a,x[1]) in o or x[4]=='':pag=None
                continue
            if p!=pag:blo.append([]);pag=p
            blo[-1].append(x)
        for B in blo:
            rot=[]      # rótulos: texto antes do primeiro \t, em cada linha
            for x in B:
                for l in o[a,x[1]].split('<N>'):
                    if '\\t' in l:rot.append(larg(l.split('\\t')[0]))
            col=int(max(rot)//TS)+1
            if max(rot)>col*TS-4:col+=1
            for x in B:
                L=[]
                for l in o[a,x[1]].split('<N>'):
                    if '\\t' in l:
                        r,d=re.match(r'(.*?)(?:\\t)+(.*)',l).groups();l=r+'\\t'*(col-int(larg(r)//TS))+d
                    L.append(l);
                    e=max(fim(z) for z in x[4].split('<N>'));rel.append((fim(l),e,a,x[1],l))
                o[a,x[1]]='<N>'.join(L)
    return rel
# letreiros que ficam em inglês na tela (já são assim na versão japonesa): o texto cita o que aparece
LETR=[(r'"CONFERIR"','"CHECK"'),(r"'CONFERIR'","'CHECK'"),(r'"REINICIAR"','"RESET"'),(r'"INICIAR"','"START"'),(r'"DUPLA"','"PAIR"'),(r'^NÓS, A e B são','US (nós), A e B são'),(r'"NÓS"','"US" (nós)')]
def letreiros(o):
    n=0
    for q,t in o.items():
        u=t
        for a,b in LETR:u=re.sub(a,b,u)
        if u!=t:o[q]=u;n+=1
    sobra=[(q,t) for q,t in o.items() if re.search(r'\b(CONFERIR|REINICIAR|INICIAR|NÓS|DUPLA)\b',t)]
    return n,sobra
