r"""Prepara o instalador a partir de teste\ze1_data.bin (grava_bin.py aplica teste\ze1_data.bin saida\tudo) e de saida\dll\d3d9.dll.
 arquivos\ptbr.bin = o que vem depois do tamanho original; tabela_ptbr.bin / tabela_original.bin = cabeçalho + tabela; dados.iss = tamanhos e SHA-1"""
import os,sys,struct,hashlib,shutil,glob
from PIL import Image
sys.path.insert(0,'ferramentas');from ze_bin import Pacote,cripta
O='C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/ze1_data.bin';B='teste/ze1_data.bin';A='instalador/arquivos/'
sha=lambda b:hashlib.sha1(b).hexdigest()
p=Pacote(O);p.f.seek(0);c=struct.unpack_from('<IIQQ',cripta(p.f.read(32),p.chave,0),4);fim=c[3];tam=os.path.getsize(O);tot=os.path.getsize(B)
o=open(O,'rb').read(fim);n=open(B,'rb').read(fim);assert o[:c[1]]==n[:c[1]] and o!=n
q=Pacote(B);fs=glob.glob('saida/tudo/*');ids={int(os.path.basename(f)[:5]) for f in fs}
for f in fs:assert q.le(q.ent[int(os.path.basename(f)[:5])])==open(f,'rb').read(),f
assert all(a==b for a,b in zip(p.ent,q.ent) if a['i'] not in ids);print(len(fs),'arquivos conferidos; o resto da tabela é igual ao original')
open(A+'tabela_original.bin','wb').write(o);open(A+'tabela_ptbr.bin','wb').write(n)
with open(B,'rb') as f: f.seek(tam);d=f.read()
open(A+'ptbr.bin','wb').write(d);shutil.copyfile('saida/dll/d3d9.dll',A+'d3d9.dll')
open('instalador/dados.iss','w',encoding='utf-8-sig').write(f"""// gerado por ferramentas\\build_instalador.py
const
  // acima de 2 GiB: como texto, porque constante numérica do Pascal Script é de 32 bits
  TXT_ORIG = '{tam}';
  TXT_PTBR = '{tot}';
  TAB_TAM = {fim};
  SHA_TAB_ORIG = '{sha(o)}';
  SHA_TAB_PTBR = '{sha(n)}';
  SHA_BIN = '{sha(d)}';
  SHA_DLL = '{sha(open(A+'d3d9.dll','rb').read())}';
""")
h=Image.open('C:/Program Files (x86)/Steam/appcache/librarycache/477740/library_hero.jpg').convert('RGB');print(h.size,len(d))
G='instalador/imagens/'
h.crop((560,0,884,620)).resize((410,785),Image.LANCZOS).save(G+'wizard.bmp');h.crop((1060,0,1680,620)).resize((138,138),Image.LANCZOS).save(G+'wizard_pequena.bmp')
