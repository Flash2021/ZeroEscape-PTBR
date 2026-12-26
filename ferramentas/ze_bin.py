r"""Leitor dos pacotes de Zero Escape: The Nonary Games (PC) — ze1_data.bin, ze2_data_en_us.bin, ze2_data_jp.bin.
Formato (do script QuickBMS de aluigi): XOR com chave de 32 bits + byte = (posição relativa & 0xFF).
  cabeçalho (0x20, rel 0): "bin." off1 off2 off3(u64) off4(u64)      ze1: chave 0xFABACEDA; ze2: chave do nome "ZeroEscapeTNG"
  tabela (de off2 até off4, rel = off2): u32 off_lista, u32 n; entradas 32 B: u64 off, u32 chave, u32 tam, u32 xtam, u32 id, u32 flags, u32 -
  arquivo i: dados em off4 + off, XOR com sua chave, rel 0.
Uso:
  python ze_bin.py lista <bin> <saida.tsv>                 (id, offset, tamanho, assinatura)
  python ze_bin.py extrai <bin> <pasta> [maxMB] [exts]      (extrai os arquivos; por padrão só os que não são ogg/png/dds)"""
import sys, os, struct
import numpy as np

def chave_nome(nome):
    eax = esi = 0
    b = nome.encode()
    i = 0
    while i + 1 < len(b) + 0 and i < (len(b) // 2) * 2:
        eax += b[i] + b[i + 1]
        edx = ((b[i] & 0xdf) + esi * 0x83) & 0xffffffff
        esi = ((b[i + 1] & 0xdf) + edx * 0x83) & 0xffffffff
        i += 2
    for j in range(i, len(b)):
        eax += b[j]; esi = ((b[j] & 0xdf) + esi * 0x83) & 0xffffffff
    return ((eax & 0xf) | ((esi & 0x07ffffff) << 4)) & 0xffffffff

def cripta(dados, chave, rel=0):
    a = np.frombuffer(dados, dtype=np.uint8).copy()
    n = len(a)
    idx = (np.arange(n, dtype=np.uint64) + rel) & 0xff
    kb = np.frombuffer(struct.pack('<I', chave), dtype=np.uint8)
    a ^= idx.astype(np.uint8) ^ np.resize(kb, n)
    return a.tobytes()

class Pacote:
    def __init__(self, caminho):
        self.caminho = caminho
        self.f = open(caminho, 'rb')
        self.chave = 0xFABACEDA if os.path.basename(caminho).lower().startswith('ze1') else chave_nome('ZeroEscapeTNG')
        cab = cripta(self.f.read(0x20), self.chave, 0)
        assert cab[:4] == b'bin.', 'chave errada: ' + cab[:4].hex()
        o1, o2, o3, o4 = struct.unpack_from('<IIQQ', cab, 4)
        self.base = o4
        self.f.seek(o2); tab = cripta(self.f.read(o4 - o2), self.chave, o2)
        off_lista, n = struct.unpack_from('<II', tab, 0)
        p = off_lista                      # relativo ao início da tabela
        self.ent = []
        for i in range(n):
            off, k, tam, xt, iid, fl, _ = struct.unpack_from('<QIIIIII', tab, p + i * 32)
            self.ent.append(dict(i=i, off=off, chave=k, tam=tam, xtam=xt, id=iid, flags=fl))

    def le(self, e, tam=None):
        self.f.seek(self.base + e['off'])
        return cripta(self.f.read(e['tam'] if tam is None else min(tam, e['tam'])), e['chave'], 0)

def assinatura(cab):
    for m, ext in ((b'OggS', 'ogg'), (b'\x89PNG', 'png'), (b'DDS ', 'dds'), (b'SIR0', 'sir0'), (b'SIR1', 'sir1'),
                   (b'GNF ', 'gnf'), (b'\x1bLua', 'lua'), (b'PACK', 'pack'), (b'RIFF', 'riff'), (b'OTTO', 'otf'),
                   (b'\x00\x01\x00\x00', 'ttf'), (b'\xff\xd8', 'jpg')):
        if cab.startswith(m): return ext
    return 'bin'

if __name__ == '__main__':
    cmd, binf = sys.argv[1], sys.argv[2]
    pk = Pacote(binf)
    if cmd == 'lista':
        with open(sys.argv[3], 'w', encoding='utf-8') as s:
            for e in pk.ent:
                c = pk.le(e, 16)
                s.write(f"{e['i']}\t{e['id']:08x}\t{e['off']}\t{e['tam']}\t{e['xtam']}\t{e['flags']:x}\t{assinatura(c)}\t{c.hex()}\n")
        print(len(pk.ent), 'arquivos')
    elif cmd == 'extrai':
        pasta = sys.argv[3]; os.makedirs(pasta, exist_ok=True)
        maxb = float(sys.argv[4]) * 1024 * 1024 if len(sys.argv) > 4 else 8 * 1024 * 1024
        exts = set(sys.argv[5].split(',')) if len(sys.argv) > 5 else None
        n = 0
        for e in pk.ent:
            if e['tam'] > maxb: continue
            c = pk.le(e, 16); ext = assinatura(c)
            if exts is None and ext in ('ogg', 'png', 'dds', 'gnf', 'jpg'): continue
            if exts is not None and ext not in exts: continue
            open(os.path.join(pasta, f"{e['i']:05d}_{e['id']:08x}.{ext}"), 'wb').write(pk.le(e)); n += 1
        print(n, 'extraídos')
