"""linhas que cada fala ocupa na caixa do modo Aventura (fonte 40664), PT x EN"""
import sys,glob,os,re,collections
sys.path.insert(0,'ferramentas');import fonte,puzzle
from pareia import falas
_,G=fonte.abre(open(glob.glob('saida/fontes/40664_*')[0],'rb').read());W={x[0]:x[3].shape[1] for x in G}
W[0x8272]=W[39];W[0x8263]=W[34]
def cods(b):
    i=0;r=[]
    while i<len(b):
        c=b[i]
        if (0x81<=c<=0x9f or 0xe0<=c<=0xfc) and i+1<len(b): r.append(c<<8|b[i+1]);i+=2
        else: r.append(c);i+=1
    return r
def larg(b): return sum(W.get(c,30) for c in cods(b))
H='⑳h⑲'.encode('cp932')
def limpa(b): return re.sub(rb'\x87S(?:w\d+\.|[fSC]\d\.?|[A-Za-z])|\x87R|\x81\xa5','',b) if 0 else re.sub(rb'\x87S(?:w\d+\.|[fSC]\d\.?|[A-Zac-z])|\x87R|\x81\xa5',b'',b)
def linhas(b,L):
    n=1;x=0;e=W[32]
    for p in b.split(b' '):
        w=larg(p)
        if x and x+e+w>L: n+=1;x=w
        else: x+=(e if x else 0)+w
    return n
if __name__=='__main__':
    ref=fonte.codifica('Um terremoto...? Mas o tremor é miudinho demais pra isso.');print('ref',larg(ref),'-> 1410 px; escala',1410/larg(ref))
    L=1546/(1410/larg(ref));print('largura da caixa',L)
    cE=collections.Counter();cP=collections.Counter();R=[];QR=[];qE=collections.Counter();qP=collections.Counter()
    for p in sorted(glob.glob('traducao/pt/*.txt')):
        a=int(os.path.basename(p)[:5])
        if a in puzzle.PAR:
            import insere
            S=puzzle.cab(a)[5]
            for l in open(p,encoding='utf8'):
                if '|' not in l or '⑳C5' in l: continue
                i,t=l.rstrip('\n').split('|',1);i=int(i);v=insere.bytes_pt(t,S[i])
                e=max(linhas(limpa(s),L) for s in S[i].split(H));q=max(linhas(limpa(s),L) for s in v.split(H))
                qE[e]+=1;qP[q]+=1
                if q>2: QR.append((q,e,a,i,t))
            continue
        F=falas(open(puzzle.fs[a],'rb').read());N=falas(open(glob.glob(f'saida/textos/{a}_*')[0],'rb').read())
        for l in open(p,encoding='utf8'):
            if '|' not in l: continue
            i=int(l.split('|')[0]);sp=F[i][2]
            if not sp: continue
            e=max(linhas(limpa(s),L) for s in F[i][3].split(H));q=max(linhas(limpa(s),L) for s in N[i][3].split(H))
            cE[e]+=1;cP[q]+=1
            if q>max(2,0): R.append((q,e,a,i,l.split('|',1)[1].strip(),sp))
    print('EN',sorted(cE.items()),'PT',sorted(cP.items()))
    print(len(R));print(*R[:25],sep='\n')

    print('quebra-cabecas EN',sorted(qE.items()),'PT',sorted(qP.items()));print(len(QR));print(*QR[:60],sep='\n')
