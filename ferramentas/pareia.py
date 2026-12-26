"""Cruza falas EN (40637+) com JP pelo codigo da fala -> traducao/falas.tsv (arq, n, codigo, tipo, quem, EN, JP) e lista os textos fora das falas."""
import sys,glob,re,os
sys.path.insert(0,'ferramentas');import sir1
TP=(b'Talk',b'Narration',b'Select')
def falas(b):
    T=sir1.ordem(b);s=[t for _,_,t in T];r=[]
    for i in range(len(s)-3):
        if s[i+1] in TP and re.match(rb'\w+$',s[i]): r.append((s[i].decode(),s[i+1].decode(),s[i+2],s[i+3],T[i+3][1]))
    return r
if __name__=='__main__':
    J={};E=[];out=[]
    for f in sorted(glob.glob('extraido/ze1/*.sir1')):
        n=int(os.path.basename(f)[:5]);b=open(f,'rb').read()
        if len(sir1.ptrs(b)[0])<4: continue
        F=falas(b)
        if n<40000:
            for x in F: J.setdefault(x[0],x)
        elif F: E.append((n,F))
    d=lambda x:x.decode('cp932','replace').replace('\n','\\n')
    os.makedirs('traducao',exist_ok=True); o=open('traducao/falas.tsv','w',encoding='utf8')
    for n,F in E:
        w=0
        for k,(c,t,q,e,_) in enumerate(F):
            j=J.get(c); o.write(f"{n}\t{k}\t{c}\t{t}\t{d(q)}\t{d(e)}\t{d(j[3]) if j else ''}\n"); w+=len(d(e).split())
        print(n,len(F),w,F[0][0],F[-1][0],d(F[0][3])[:50])
