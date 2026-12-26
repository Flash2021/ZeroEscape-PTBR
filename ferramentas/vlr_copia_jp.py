r"""Imagens em que vale a arte da versão japonesa (letreiro já em inglês, igual ao que os textos citam)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_letra import *
for n in(375,378,487,852):
    a=open(EN+f'{n:05d}.dds','rb').read();b=open(JP+f'{n:05d}.dds','rb').read();assert a[:128]==b[:128] and len(a)==len(b);os.makedirs(SAI+'soltas',exist_ok=True);open(SAI+f'soltas/{n:05d}.dds','wb').write(b);print(n,'ok')
