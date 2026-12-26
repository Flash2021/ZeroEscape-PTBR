import sys
sys.path.insert(0,'ferramentas')
from fino import *
print(DIAG);print(''.join(sorted(FN)))
L=[]
for t in ['Reset to Default Skip Text','Restaurar padrão Pular texto','Velocidade do cursor Idioma das vozes','OPÇÕES VOZES EFEITOS','BAIXA NORMAL ALTA JAPONÊS INGLÊS','Começar com as memórias','Memórias das fugas','Apagar dados salvos','Continuar Iniciar Opções Prévia','Clique para carregar','arquivo examinar fluxo sair acelerar']:
    try: L.append(linha(t,22)[0]);
    except KeyError as e: print(t,e)
a=pre(107)[8:40,100:360,:3].min(2);L.insert(0,(a-a.min())/(a.max()-a.min()));a=pre(99)[10:52,40:200,:3].min(2);L.insert(1,(a-a.min())/(a.max()-a.min()))
o=np.zeros((sum(l.shape[0]+3 for l in L),max(l.shape[1] for l in L)));y=0
for l in L: o[y:y+l.shape[0],:l.shape[1]]=l;y+=l.shape[0]+3
im=Image.fromarray((o*255).astype('uint8'));im.resize((im.width*3,im.height*3),3).save('saida/folhas/fino.png');print(im.size)
