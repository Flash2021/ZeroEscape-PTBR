r"""Grava arquivos novos no fim de ze1_data.bin e regrava a tabela no lugar (mesmo tamanho). A tabela original fica em <bin>.ptbr_original.
Uso: grava_bin.py aplica <bin> <pasta com NNNNN_id.ext> | desfaz <bin>"""
import sys, os, struct, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ze_bin import Pacote, cripta
def cab(pk):
    pk.f.seek(0); return struct.unpack_from('<IIQQ', cripta(pk.f.read(0x20), pk.chave, 0), 4)
def desfaz(b):
    o = b + '.ptbr_original'
    if not os.path.exists(o): return False
    d = open(o, 'rb').read(); tam, ini = struct.unpack_from('<QQ', d)
    with open(b, 'r+b') as f: f.truncate(tam); f.seek(ini); f.write(d[16:])
    os.remove(o); return True
def aplica(b, pasta):
    desfaz(b); pk = Pacote(b); o1, o2, o3, o4 = cab(pk); tam = os.path.getsize(b)
    pk.f.seek(o2); orig = pk.f.read(o4 - o2); tab = bytearray(cripta(orig, pk.chave, o2)); lst = struct.unpack_from('<I', tab)[0]
    open(b + '.ptbr_original', 'wb').write(struct.pack('<QQ', tam, o2) + orig)
    fs = sorted(glob.glob(pasta + '/**/[0-9]*_*.*', recursive=True)); pos = tam
    with open(b, 'r+b') as f:
        for c in fs:
            i = int(os.path.basename(c)[:5]); e = pk.ent[i]; d = open(c, 'rb').read(); assert f'{e["id"]:08x}' in c
            pos += -(pos - o4) % 16; f.seek(pos); f.write(cripta(d, e['chave'], 0))
            struct.pack_into('<Q', tab, lst + i * 32, pos - o4); struct.pack_into('<I', tab, lst + i * 32 + 12, len(d)); pos += len(d)
        f.flush(); f.seek(o2); f.write(cripta(bytes(tab), pk.chave, o2))
    p2 = Pacote(b)
    for c in fs: assert p2.le(p2.ent[int(os.path.basename(c)[:5])]) == open(c, 'rb').read(), c
    print(len(fs), 'arquivos gravados e relidos; +', pos - tam, 'bytes')
if __name__ == '__main__':
    print(desfaz(sys.argv[2])) if sys.argv[1] == 'desfaz' else aplica(*sys.argv[2:4])
