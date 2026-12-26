"""traducao/pt/<arquivo>.txt -> saida/textos/<arquivo sir1>. Falas: id = ordem em pareia.falas; quebra-cabecas: id = indice da frase."""
import sys,os,re,glob,struct
sys.path.insert(0,'ferramentas');import sir1,fonte,puzzle
from pareia import falas
def bruto(t):
    t=t.replace("'",'Ｓ').replace('"','Ｄ').replace('^','⑳h⑲').replace('\\n','\n')
    return t
def bytes_pt(t,en):
    # [x]: nas falas o destaque usa ⑳f1.【⑳f0.x⑳f1.】⑳f0. ; segue o que o ingles do arquivo usa
    a,f=('⑳f1.【⑳f0.','⑳f1.】⑳f0.') if '⑳f1.【'.encode('cp932') in en else ('【','】')
    return fonte.codifica(bruto(t).replace('[',a).replace(']',f))
if __name__=='__main__':
    os.makedirs('saida/textos',exist_ok=True);n=0
    for p in sorted(glob.glob('traducao/pt/*.txt')):
        a=int(os.path.basename(p)[:5]);f=puzzle.fs[a];b=open(f,'rb').read()
        P=dict(x.split('|',1) for x in open(p,encoding='utf8').read().strip().split('\n'))
        if a in puzzle.PAR:
            B,r,A,Fu,Tb,S=puzzle.cab(a);T={}
            of=lambda i: struct.unpack_from('<Q',b,Tb+8*i)[0]
            for i,t in P.items():
                i=int(i);v=bytes_pt(t,S[i]);assert T.setdefault(of(i),v)==v,(a,i)
            N=sir1.troca(b,T);d=len(N)
            r2=struct.unpack_from('<Q',N,4)[0];A2,F2,k2=struct.unpack_from('<QQI',N,r2);T2=struct.unpack_from('<Q',N,r2+20)[0]
            assert k2==len(S)
            for i in range(k2):
                o=struct.unpack_from('<Q',N,T2+8*i)[0];g=N[o:N.index(b'\0',o)]
                assert g==(T[of(i)] if of(i) in T else S[i]),(a,i)
            # o resto (codigo e tabelas) tem de ser igual, fora os ponteiros
            p0,_=sir1.ptrs(b);p1,_=sir1.ptrs(N);assert len(p0)==len(p1)
            t0=min(q for q in p0 if q>=20);t1=min(q for q in p1 if q>=20)
            e0=struct.unpack_from('<Q',b,12)[0];e1=struct.unpack_from('<Q',N,12)[0]
            x=bytearray(b[t0:e0]);y=bytearray(N[t1:e1]);assert len(x)==len(y)
            for q in p0:
                if q>=20: x[q-t0:q-t0+8]=bytes(8)
            for q in p1:
                if q>=20: y[q-t1:q-t1+8]=bytes(8)
            assert x==y,(a,'codigo mudou')
            open('saida/textos/'+os.path.basename(f),'wb').write(N);n+=len(P);print(a,len(P),'quebra-cabeca gravado e relido',len(b),'->',len(N));continue
        F=falas(b);T={}
        for i,t in P.items():
            _,_,_,e,o=F[int(i)];v=bytes_pt(t,e)
            if o in T and T[o]!=v: print(a,i,'mesma frase original com 2 traducoes:',t)
            T.setdefault(o,v)
        N=sir1.troca(b,T);G=falas(N);assert len(G)==len(F)
        for i,t in P.items(): assert G[int(i)][3]==T[F[int(i)][4]],(a,i)
        for k,(x,y) in enumerate(zip(F,G)):
            assert x[:3]==y[:3]
            if str(k) not in P: assert x[3]==y[3]
        open('saida/textos/'+os.path.basename(f),'wb').write(N);n+=len(P);print(a,len(P),'gravadas e relidas',len(b),'->',len(N))
    print(n)
