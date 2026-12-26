"""traducao/menus/*.txt (ingles=portugues, ou #ordem=portugues) -> saida/textos/<arquivo sir1>; rele tudo e avisa o que ficou em ingles"""
import sys,os,re,glob,struct
sys.path.insert(0,'ferramentas');import sir1,fonte
ARQ={40644:'40644',40647:'salas',40650:'40650',40652:'40652',40656:'40656',40658:'40658',40660:'40660',40661:'40661',40662:'salas'}
def cod(t): return fonte.codifica(t.replace("'",'Ｓ').replace('"','Ｄ')) if '[A]' not in t else fonte.codifica(t)
def titulo(k): return k%10==5 if k>=450 else k%6==5
def chave(t):   # separa no '=' certo: os textos podem ter '=' no meio
    return t
if __name__=='__main__':
    for n,nome in ARQ.items():
        f=glob.glob(f'extraido/ze1/{n}_*')[0];b=open(f,'rb').read();O=sir1.ordem(b)
        en={t.decode('cp932') for _,_,t in O};D={}
        for l in open(f'traducao/menus/{nome}.txt',encoding='utf8').read().strip().split('\n'):
            m=re.match(r'#(\d+)=(.*)',l)
            if m: D[int(m[1])]=m[2];continue
            c=[l[:i] for i,x in enumerate(l) if x=='=' and l[:i] in en]
            if not c:
                if nome!='salas': print(n,'chave que nao existe:',l[:90])
                continue
            D[c[-1]]=l[len(c[-1])+1:]
        T={};fal=[]
        for k,(p,o,t) in enumerate(O):
            s=t.decode('cp932')
            if n==40644 and not titulo(k): continue
            if n==40658 and k%4!=1: continue
            v=D.get(k,D.get(s))
            if v is None:
                if re.search('[A-Za-z]{2}',s) and s not in fal: fal.append(s)
                continue
            v=cod(v); assert T.setdefault(o,v)==v,(n,k,s)
        N=sir1.troca(b,T);O2=sir1.ordem(N);assert len(O2)==len(O)
        for x,y in zip(O,O2): assert y[2]==T.get(x[1],x[2])
        open('saida/textos/'+os.path.basename(f),'wb').write(N)
        print(n,len(T),'textos gravados; ficou como estava:',[x for x in fal if not re.match(r'[$&:]|FILE_|home_|[A-D]\d\d|(STEAM|VITA|PS4|ALL$)',x)][:60] if n!=40656 else len(fal))
