r"""Separa as imagens do VLR que diferem entre ze2_data_en_us.bin e ze2_data_jp.bin -> extraido\ze2_img\{en,jp}\<NNNNN>\<caminho>.dds e dados\ze2_img.tsv"""
import sys,os,io,zipfile,struct,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from ze_bin import Pacote
from vlr_textos import RAIZ
J='C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/'
def pack(d):
    return None
if __name__=='__main__':
    a,b=Pacote(J+'ze2_data_en_us.bin'),Pacote(J+'ze2_data_jp.bin');L=[]
    for e,j in zip(a.ent,b.ent):
        if e['tam']==j['tam'] and e['tam']>3e6 and a.le(e,65536)==b.le(j,65536):continue
        x,y=a.le(e),b.le(j)
        if x==y:continue
        i=e['i']
        if x[:2]==b'PK':
            zx,zy=zipfile.ZipFile(io.BytesIO(x)),zipfile.ZipFile(io.BytesIO(y));ny=set(zy.namelist())
            for n in zx.namelist():
                p=zx.read(n);q=zy.read(n) if n in ny else b''
                if p==q or n.endswith('/'):continue
                L.append((i,'zip',n,len(p),len(q)))
                for l,w in(('en',p),('jp',q)):
                    f=f'{RAIZ}/extraido/ze2_img/{l}/{i:05d}/{n}';os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'wb').write(w)
            for n in ny-set(zx.namelist()):L.append((i,'so_jp',n,0,0))
        else:
            L.append((i,x[:4].decode('latin1'),'',len(x),len(y)))
            if x[:4] in(b'PACK',b'DDS ',b'RIFF'):
                for l,w in(('en',x),('jp',y)):
                    f=f'{RAIZ}/extraido/ze2_img/{l}/{i:05d}.{x[:4].decode().strip().lower()}';os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'wb').write(w)
    open(RAIZ+'/dados/ze2_img.tsv','w',encoding='utf8').write('\n'.join('\t'.join(map(str,l)) for l in L)+'\n');print(len(L))
