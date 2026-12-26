"""Gera ferramentas/dll/textos.h e compila saida/dll/d3d9.dll (32 bits): troca na memória os 18 textos do ze1.exe depois que o jogo abre."""
import sys,os,struct,subprocess
sys.path.insert(0,'ferramentas');import fonte
EXE='C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/ze1.exe'
T={1260660:('chart room and wheelhouse','cartas náuticas e leme'),1260720:('Capt. quarters and comm. office','cabine do capitão e comunicação'),1260784:('A Deck central staircase','escadaria do Convés A'),1260860:('2nd class cabin','cabine de 2ª classe'),1260900:('kitchen','cozinha'),1260936:('1st class cabin','cabine de 1ª classe'),1260980:('casino','cassino'),1261020:('B Deck central staircase','escadaria do Convés B'),1261092:('operating room','sala de cirurgia'),1261132:('laboratory','laboratório'),1261172:('shower room','sala dos chuveiros'),1261216:('C Deck central staircase','escadaria do Convés C'),1261268:('storage','porão de carga'),1261300:('large hospital room','enfermaria'),1261364:('chapel','capela'),1261616:('Yes','Sim'),1261620:('No','Não'),1262804:('No Data','Vazio')}
d=open(EXE,'rb').read();pe=struct.unpack_from('<I',d,60)[0]
R,F=0x131000,0x12fc00;DR,DF=0x183000,0x181000
q=lambda b:'"'+''.join('\\%03o'%x for x in b)+'"'
L=[]
for p,(e,t) in T.items():
    e=e.encode();t=fonte.codifica(t);assert d[p:p+len(e)+1]==e+b'\0'
    rva=p-F+R;x=struct.pack('<I',0x400000+rva);k=[i for i in range(DF,DF+0x5800,4) if d[i:i+4]==x]
    n=p+len(e)
    while d[n]==0:n+=1
    assert len(k)==1 or (not k and len(t)<n-p),(e,k)
    L.append('  {0x%x, 0x%x, %s, %s},'%(rva,k[0]-DF+DR if k else 0,q(e),q(t)))
open('ferramentas/dll/textos.h','w').write('#define CARIMBO 0x%xu\n#define TAMANHO 0x%xu\n#define N_TEXTOS %d\nstruct T { DWORD texto, ponteiro; const char *en, *pt; };\nstatic const T textos[] = {\n%s\n};\n'%(struct.unpack_from('<I',d,pe+8)[0],struct.unpack_from('<I',d,pe+80)[0],len(L),'\n'.join(L)))
os.makedirs('saida/dll',exist_ok=True)
open('saida/dll/c.bat','w').write('@echo off\r\ncall "C:\\Program Files (x86)\\Microsoft Visual Studio\\2022\\BuildTools\\VC\\Auxiliary\\Build\\vcvars32.bat" >nul\r\nrc /nologo /fo saida\\dll\\versao.res ferramentas\\dll\\versao.rc\r\ncl /nologo /O1 /MT /W3 /LD /Fo"%~dp0\\" ferramentas\\dll\\d3d9.cpp saida\\dll\\versao.res /link /DEF:ferramentas\\dll\\d3d9.def /OUT:saida\\dll\\d3d9.dll /DYNAMICBASE /NXCOMPAT\r\ncl /nologo /O1 /MT /W3 /Fo"%~dp0\\" ferramentas\\dll\\teste.cpp /link /OUT:saida\\dll\\teste.exe\r\n')
print(subprocess.run(['cmd','/c','saida\\dll\\c.bat'],capture_output=True,text=True,errors='replace').stdout)
print(os.path.getsize('saida/dll/d3d9.dll'))
for x in ([],['errado']): print(subprocess.run([os.path.abspath('saida/dll/teste.exe'),EXE]+x,capture_output=True,text=True).stdout)
