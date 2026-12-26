"""Põe as pausas (^ = <K>) nas frases novas de um lote, nas mesmas alturas do japonês (ou do inglês).
uso: vlr_poek.py <lote> [...]   só mexe em linha cuja conta de ^ não bate com nenhum dos dois originais"""
import sys,os,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_pt import grupos,indice,D
from vlr_lotes import parte,curto
G=grupos();I=indice()
def pos(o):
    s=re.sub(r'<(?!K>)[^>]*>','',o).strip();s=re.sub(r'(<K>)+$','',s);t=len(s.replace('<K>','')) or 1;r=[];n=0
    for p in s.split('<K>')[:-1]:n+=len(p);r.append(n/t)
    return r
falta=0
for x in sys.argv[1:]:
    for p in sorted(glob.glob(f'{D}/pt/{x}_*.txt')):
        a=I[os.path.basename(p)[:-4]];L=open(p,encoding='utf8').read().split('\n')
        for i,l in enumerate(L):
            n,s,t=l.partition('|')
            if not s:continue
            _,c,q,qj,e,j=G[a][int(n)];e=parte(e)[1];j=parte(j)[1];ce=curto(e).count('^');cj=j.count('<K>')
            if t.count('^') in(ce,cj):continue
            lim=t.replace('^','');alvo=pos(j) or pos(e)
            for forte in(r'(?<=[.!?])["\')§_]*\s+(?=\S)',r'(?<=[.!?,:;])["\')§_]*\s+(?=\S)'):
                C=[m.end() for m in re.finditer(forte,lim)]
                if len(C)>=len(alvo):break
            else:
                if len(C)!=cj!=0 and len(C)!=ce:falta+=1;print('SEM LUGAR',p[-22:],l[:110],'||',re.sub('<(?!K)[^>]*>','',j)[:80]);continue
            usa=[]
            for f in alvo:
                R=[c for c in C if c not in usa]
                if R:usa.append(min(R,key=lambda c:abs(c/len(lim)-f)))
            for c in sorted(usa,reverse=True):lim=lim[:c]+'^'+lim[c:]
            L[i]=f'{n}|{lim}'
        open(p,'w',encoding='utf8',newline='\n').write('\n'.join(L))
print('sem lugar:',falta)
