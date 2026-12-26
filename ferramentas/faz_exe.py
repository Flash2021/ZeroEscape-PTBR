import sys,os
sys.path.insert(0,'ferramentas');import fonte
o='C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/ze1.exe'
T={1260660:('chart room and wheelhouse','sala de cartas e leme'),1260720:('Capt. quarters and comm. office','cabine do capitão e comunicação'),1260784:('A Deck central staircase','escadaria do convés A'),1260860:('2nd class cabin','2ª classe'),1260900:('kitchen','cozinha'),1260936:('1st class cabin','1ª classe'),1260980:('casino','cassino'),1261020:('B Deck central staircase','escadaria do convés B'),1261092:('operating room','sala cirúrgica'),1261132:('laboratory','laboratório'),1261172:('shower room','chuveiros'),1261216:('C Deck central staircase','escadaria do convés C'),1261268:('storage','porão'),1261300:('large hospital room','enfermaria'),1261364:('chapel','capela'),1261616:('Yes','Sim'),1261620:('No','Não'),1262804:('No Data','Vazio')}
a=open(o,'rb').read();b=bytearray(a)
for p,(e,t) in T.items():
    e=e.encode();assert a[p:p+len(e)+1]==e+b'\0',p
    n=p+len(e)
    while a[n]==0:n+=1
    t=fonte.codifica(t);assert len(t)<n-p,(t,n-p);b[p:n]=t+bytes(n-p-len(t))
assert len(a)==len(b);os.makedirs('saida/exe',exist_ok=True);open('saida/exe/ze1.exe','wb').write(b);print('exe ok',sum(x!=y for x,y in zip(a,b)),'bytes trocados')
