"""despejo dos textos de menu: menus.py <n> -> k|texto (k = ordem em sir1.ordem, uma linha por offset)"""
import sys,glob
sys.path.insert(0,'ferramentas');import sir1
def lista(n):
    b=open(glob.glob(f'extraido/ze1/{n:05d}_*')[0],'rb').read();v={}
    for k,(p,o,t) in enumerate(sir1.ordem(b)): v.setdefault(o,(k,t))
    return b,[(k,o,t.decode('cp932','replace').replace('\n','\\n')) for o,(k,t) in sorted(v.items())]
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        _,L=lista(n);print('#####',n,len(L))
        for k,o,t in L: print(f'{k}|{t}')
