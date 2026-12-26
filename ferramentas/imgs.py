"""lista as imagens do pacote: dados/imgs.tsv = indice, tipo, largura, altura, tamanho"""
import sys,struct
sys.path.insert(0,'ferramentas');from ze_bin import Pacote
pk=Pacote('C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/ze1_data.bin');o=open('dados/imgs.tsv','w')
for e in pk.ent:
    h=pk.le(e,140)
    if h[:4]==b'\x89PNG': o.write('%d\tpng\t%d\t%d\t%d\n'%(e['i'],*struct.unpack_from('>II',h,16),e['tam']))
    elif h[:4]==b'DDS ': a,l=struct.unpack_from('<II',h,12);o.write('%d\tdds\t%d\t%d\t%d\n'%(e['i'],l,a,e['tam']))
