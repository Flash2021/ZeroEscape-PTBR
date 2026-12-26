"""Desmonta uma função Lua do VLR: vlr_dis.py <script> [linha inicial da função] (nome dentro do zip 00001 ou número do arquivo)"""
import sys,os,zipfile,struct,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import lua51
from vlr_textos import instr,RAIZ
N={0:'MOVE',1:'LOADK',2:'LOADBOOL',3:'LOADNIL',4:'GETUPVAL',5:'GETGLOBAL',6:'GETTABLE',7:'SETGLOBAL',8:'SETUPVAL',9:'SETTABLE',10:'NEWTABLE',11:'SELF',32:'RETURN',36:'SETLIST'}
def abre(n):
    if n.isdigit():return lua51.le(open(glob.glob(f'{RAIZ}/extraido/ze2/{n}_*')[0],'rb').read())
    return lua51.le(zipfile.ZipFile(RAIZ+'/extraido/ze2/00001_00000001.bin').read(n))
def dis(f):
    K=[('"'+v.decode('utf8','replace')+'"') if t==4 else struct.unpack('<d',v)[0] if t==3 else v if t else None for t,v in f.k];q=lambda n:str(K[n-256]) if n>255 else f'R{n}'
    L=[l[0].decode() for l in f.locais]
    print(f'-- função {f.l0}-{f.l1} parâmetros {f.npar} locais {L[:12]}')
    for j,(op,a,b,c,bx) in enumerate(instr(f.cod)):
        s=N.get(op,f'op{op}')
        if op in(1,5,7):r=K[bx] if bx<len(K) else bx
        elif op==6:r=f'R{b}[{q(c)}]'
        elif op==9:r=f'[{q(b)}]={q(c)}'
        else:r=f'{q(b) if b>255 else b} {q(c) if c>255 and c-256<len(K) else c}   (sbx {bx-131071})'
        print(f'{j:4d} {s:9s} R{a} {r}')
if __name__=='__main__':
    x=abre(sys.argv[1])
    for f in lua51.todas(x):
        if len(sys.argv)<3 or f.l0==int(sys.argv[2]):dis(f)
