r"""Instalador conjunto (999 + VLR): lê teste\ze1_data.bin e teste\ze2_data_en_us.bin já com a tradução e o jogo original (pasta original\, sem a tradução).
 arquivos\<j>_novo.bin = só os pedaços novos; <j>_lista.txt = receita do que vai no fim do pacote:
   O <posição> <tamanho> copia do próprio pacote original; N <tamanho> vem de <j>_novo.bin; H <posição> <tamanho> <sha1> confere o resultado
 <j>_tab_ptbr.bin / <j>_tab_original.bin = cabeçalho + tabela; dados2.iss = tamanhos e SHA-1"""
import os,sys,struct,hashlib,shutil,glob
import numpy as np
sys.path.insert(0,'ferramentas');from ze_bin import Pacote,cripta
G='original/';A='instalador/arquivos/';BL=4096;CH=32<<20
sha=lambda b:hashlib.sha1(b).hexdigest()
def faz(j,bin,pasta):
    O=G+bin;B='teste/'+bin;p=Pacote(O);q=Pacote(B);p.f.seek(0);c=struct.unpack_from('<IIQQ',cripta(p.f.read(32),p.chave,0),4);fim=c[3];tam=os.path.getsize(O);tot=os.path.getsize(B)
    o=open(O,'rb').read(fim);n=open(B,'rb').read(fim);assert o[:c[1]]==n[:c[1]] and o!=n
    fs={int(os.path.basename(f)[:5]):f for f in glob.glob(pasta+'/**/[0-9]*_*.*',recursive=True)}
    for i,f in fs.items():assert q.le(q.ent[i])==open(f,'rb').read(),f
    assert all(a==b for a,b in zip(p.ent,q.ent) if a['i'] not in fs) and len(p.ent)==len(q.ent)
    R=[];pos=tam;novo=open(A+j+'_novo.bin','wb');nt=0
    def N(b):
        nonlocal nt
        if not b:return
        novo.write(b);nt+=len(b)
        if R and R[-1][0]=='N':R[-1][1]+=len(b)
        else:R.append(['N',len(b)])
    for e in sorted((q.ent[i] for i in fs),key=lambda e:e['off']):
        a=p.ent[e['i']];assert a['chave']==e['chave'];ini=q.base+e['off'];assert 0<=ini-pos<16
        q.f.seek(pos);x=q.f.read(ini-pos+e['tam']);N(x[:ini-pos]);x=x[ini-pos:];p.f.seek(p.base+a['off']);y=p.f.read(a['tam']);m=min(len(x),len(y))//BL
        ig=(np.frombuffer(x,np.uint8,m*BL)==np.frombuffer(y,np.uint8,m*BL)).reshape(-1,BL).all(1) if m else np.zeros(0,bool);k=0
        while k<m:
            z=k
            while z<m and ig[z]==ig[k]:z+=1
            if ig[k]:R.append(['O',p.base+a['off']+k*BL,(z-k)*BL])
            else:N(x[k*BL:z*BL])
            k=z
        N(x[m*BL:]);pos=ini+e['tam']
    novo.close();assert pos==tot
    # refaz pela receita e compara com a cópia de teste
    nv=open(A+j+'_novo.bin','rb');q.f.seek(tam)
    for r in R:
        if r[0]=='O':p.f.seek(r[1]);b=p.f.read(r[2])
        else:b=nv.read(r[1])
        assert q.f.read(len(b))==b,r
    H=[];q.f.seek(tam);z=tam
    while z<tot:b=q.f.read(CH);H.append(f'H {z} {len(b)} {sha(b)}');z+=len(b)
    t='\r\n'.join(' '.join(map(str,r)) for r in R)+'\r\n'+'\r\n'.join(H)+'\r\n';open(A+j+'_lista.txt','w',newline='').write(t)
    open(A+j+'_tab_original.bin','wb').write(o);open(A+j+'_tab_ptbr.bin','wb').write(n);h=hashlib.sha1()
    with open(A+j+'_novo.bin','rb') as f:
        while b:=f.read(CH):h.update(b)
    print(bin,len(fs),'arquivos; +',tot-tam,'novo',nt,'trechos',len(R));return dict(PACOTE=bin,TXT_ORIG=tam,TXT_PTBR=tot,TAB_TAM=fim,SHA_TAB_ORIG=sha(o),SHA_TAB_PTBR=sha(n),SHA_BIN=h.hexdigest(),SHA_LISTA=sha(t.encode()))
if __name__=='__main__':
    D=[faz('ze1','ze1_data.bin','saida/tudo'),faz('ze2','ze2_data_en_us.bin','saida/vlr')];shutil.copyfile('saida/dll/d3d9.dll',A+'d3d9.dll')
    s='// gerado por ferramentas\\build_instalador2.py: K = 1 (999) ou 2 (VLR); tamanhos acima de 2 GiB vão como texto\n'
    for k in D[0]:
        num=k=='TAB_TAM';v=[str(d[k]) if num else f"'{d[k]}'" for d in D];s+=f"function {k}(K: Integer): {'Integer' if num else 'String'};\nbegin\n  if K = 1 then Result := {v[0]} else Result := {v[1]};\nend;\n\n"
    s+=f"const\n  SHA_DLL = '{sha(open(A+'d3d9.dll','rb').read())}';\n";open('instalador/dados2.iss','w',encoding='utf-8-sig').write(s)
