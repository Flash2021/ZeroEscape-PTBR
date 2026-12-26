"""Cópia de teste do VLR: vlr_teste.py normal | telas  (telas = abre direto as telas listadas em vlr_teste.lua; nunca vai para o instalador)"""
import sys,os,shutil,subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/ferramentas')
from vlr_insere import zip_troca
def compila(t):
    """texto Lua -> formato do VLR (size_t de 4 bytes; o jogo tem 2 instruções a mais, então de 23 em diante soma 2)"""
    import struct,lua51
    g=sys.path[:];sys.path[:]=[x for x in g if 'ferramentas' not in x or 'site-packages' in x or 'venv' in x];import lupa.lua51 as l;sys.path[:]=g   # existe um lupa.py meu na pasta
    L=l.LuaRuntime(encoding=None);d=L.eval(b'function(s) return string.dump(assert(loadstring(s,"teste"))) end')(t);p=12;o=bytearray(b'\x1bLua\x51\x00\x01\x04\x04\x04\x08\x00')
    def u(n=4):
        nonlocal p
        r=d[p:p+n];p+=n;o.extend(r);return int.from_bytes(r,'little')
    def S():
        nonlocal p
        n=int.from_bytes(d[p:p+8],'little');p+=8;o.extend(struct.pack('<I',n));u(n)
    def f():
        nonlocal p
        S();u();u();u()
        for _ in range(u()):
            w=int.from_bytes(d[p:p+4],'little');p+=4;op=w&63;o.extend(struct.pack('<I',(w&~63)|(op+2 if op>=23 else op)))
        for _ in range(u()):
            t=u(1);u(1) if t==1 else u(8) if t==3 else S() if t==4 else 0
        for _ in range(u()):f()
        for _ in range(u()):u()
        for _ in range(u()):S();u();u()
        for _ in range(u()):S()
    f();assert p==len(d);r=bytes(o);assert lua51.grava(lua51.le(r))==r;return r
b=R+'/teste/ze2_data_en_us.bin'
assert 'ze2.exe' not in subprocess.run(['tasklist'],capture_output=True,text=True,errors='replace').stdout,'jogo aberto'
if sys.argv[1]=='normal':p=R+'/saida/vlr'
else:
    p=R+'/saida/vlr_telas';os.makedirs(p,exist_ok=True)
    for r,_,F in os.walk(R+'/saida/vlr'):
        for f in F:
            if f[:5].isdigit():
                d=p+'/'+f
                if os.path.exists(d):os.remove(d)
                shutil.copy(r+'/'+f,d) if f.startswith('00001_') else os.link(r+'/'+f,d)
    z=p+'/00001_00000001.bin';d=zip_troca(open(z,'rb').read(),'script/test_script.lua',compila(open(R+'/ferramentas/vlr_teste.lua','rb').read()));open(z,'wb').write(d)
import grava_bin;grava_bin.aplica(b,p)
