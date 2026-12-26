"""imagens novas x originais: nome, tamanho, tipo, copias, diferenca"""
import sys,glob,io,os,json,collections
sys.path.insert(0,'ferramentas');from ver import pk,T,abre;import numpy as np
from PIL import Image
C=json.load(open('dados/copias.json'));F={int(os.path.basename(f)[:5]):f for f in glob.glob('saida/imagens/*')};bad=0;K=collections.Counter();pal=[]
for i,f in F.items():
    d=open(f,'rb').read();e=pk.le(pk.ent[i]);im=Image.open(f);im.load();w,h=map(int,T[i][1:]);assert os.path.basename(f)[6:14]==f"{pk.ent[i]['id']:08x}"
    if im.size!=(w,h) or f[-3:]!=T[i][0] or (T[i][0]=='dds' and (len(d)!=len(e) or d[:128]!=e[:128])): print('FORMATO',i);bad+=1
    if T[i][0]=='png':
        K[('novo',d[24:29].hex(),'orig',e[24:29].hex())]+=1
        if e[25]==3: pal.append(i)
    if (np.asarray(im.convert('RGBA'))==np.asarray(abre(i))).all(): print('IGUAL',i);bad+=1
    for j in C[str(i)]:
        if j not in F or open(F[j],'rb').read()!=d: print('COPIA',i,j);bad+=1
print(len(F),'imagens; problemas',bad);print(K);print('paleta',len(pal),[(i,T[i][1:]) for i in pal[:12]])
