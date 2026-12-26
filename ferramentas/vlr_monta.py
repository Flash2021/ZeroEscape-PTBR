r"""Junta as imagens de saida\vlr_img nos arquivos do jogo: zips (menus, Jogo AB), DDS soltos e PACKs das salas -> saida\vlr\img ; e acerta 2 posições nos scripts do Jogo AB"""
import sys,os,glob,io,zipfile,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ze_bin import Pacote
import vlr_pack as vp,lua51
from vlr_insere import zip_troca
from vlr_cartaz import *
J='C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/';SV=RAIZ+'/saida/vlr/img/'
import os as _os
EN_ORIG=RAIZ+'/original/ze2_data_en_us.bin' if _os.path.exists(RAIZ+'/original/ze2_data_en_us.bin') else J+'ze2_data_en_us.bin'   # pacote inglês SEM a tradução
def poe(p,i,d,ext):
    os.makedirs(SV,exist_ok=True);open(f'{SV}{i:05d}_{p.ent[i]["id"]:08x}.{ext}','wb').write(d)
def monitor():
    o=EN+'00895/monitor_03_on.dds';I=np.rot90(abre(o)).copy();Jp=np.rot90(abre(JP+'00895/monitor_03_on.dds'));B=I
    for c,en,pt in(((112,152,406,180),'A=White powder in medicine bottle','A=Pó branco no frasco de remédio'),((112,190,192,217),'B=Water','B=Água')):
        F=I.copy();x0,y0,x1,y1=c;P=np.minimum(I,Jp)[y0:y1,x0:x1,:3];F[y0:y1,x0:x1,:3]=np.median(P,1)[:,None]*0+np.stack([nd.percentile_filter(P[...,k],20,size=(1,61)) for k in range(3)],-1)
        m=mede(I,F,c,en,('C:/Windows/Fonts/arial.ttf',None),engs=(0,1,2,3));B=B.copy();B[y0:y1,x0:x1]=F[y0:y1,x0:x1];B=escreve(B,m,pt,x=m.cx[0],al='e',mx=294);print(pt,m.er,m.sai[3])
    Image.fromarray((B[...,:3]*255).astype('uint8')).save(RAIZ+'/saida/vlr_f/z5.png');grava(o,np.rot90(B,-1).copy(),SAI+'00895/monitor_03_on.dds');return open(SAI+'00895/monitor_03_on.dds','rb').read()
def main():
    pe=Pacote(EN_ORIG);pj=Pacote(J+'ze2_data_jp.bin');le=lambda i:pe.le(pe.ent[i])
    # zips
    for z in sorted(os.listdir(SAI)):
        if not z.isdigit() or z=='00895':continue
        i=int(z);d=le(i);novo={os.path.relpath(f,SAI+z).replace('\\','/'):open(f,'rb').read() for f in glob.glob(SAI+z+'/**/*.dds',recursive=True)};n=zipfile.ZipFile(io.BytesIO(d)).namelist();assert set(novo)<=set(n),set(novo)-set(n)
        r=zip_troca(d,None,novo);assert zipfile.ZipFile(io.BytesIO(r)).testzip() is None;poe(pe,i,r,'bin');print('zip',i,len(novo),len(d),len(r))
    k=0
    for f in glob.glob(SAI+'soltas/*.dds'):
        i=int(os.path.basename(f)[:5]);r=open(f,'rb').read();a=le(i);assert a[:4]==b'DDS ' and a[:128]==r[:128] and len(a)==len(r),i;poe(pe,i,r,'dds');k+=1
    print('soltas',k)
    TR={866:None,881:None,888:None,897:None,889:None,890:None,905:None,909:None,895:None}
    for i in TR:
        A=vp.abre(le(i));B={n:(b,f) for n,b,f in vp.abre(pj.le(pj.ent[i]))};assert [x[0] for x in A]==list(B);o=[];t=[]
        for n,b,f in A:
            if n.lower().endswith('.dds') and vp.le(b,f)!=vp.le(*B[n]):
                if i==895:assert 'monitor_03_on' in n;x=monitor();q=vp.aperta(x);assert vp.solta(q)==x;b,f=q,1
                else:b,f=B[n]
                t.append(os.path.basename(n))
            o.append((n,b,f))
        r=vp.grava(o);vp.abre(r);poe(pe,i,r,'pack');print('sala',i,t)
def idioma(pe):
    x=lua51.le(pe.le(pe.ent[1603]));T={b'Please select text language.':'Escolha o idioma dos textos.',b'Please select audio language.':'Escolha o idioma das vozes.'};n=0
    for f in lua51.todas(x):
        for i,(t,v) in enumerate(f.k):
            if t==4 and v in T:f.k[i]=(t,T[v].encode());n+=1
    assert n==2;poe(pe,1603,lua51.grava(x),'lua')
def scripts():
    """Cooperar é mais largo que Ally: puxa o ponto de partida para a esquerda copiando a conta já usada em Trair"""
    from vlr_textos import instr
    pe=Pacote(EN_ORIG)
    def troca(d,l0,a,b,ma,mb):
        x=lua51.le(d);f=[f for f in lua51.todas(x) if f.l0==l0];f=[g for g in f if any(v==b'coop_01' or v==b'minigame/ABGAME/coop_01.etc' for t,v in g.k)][0]
        I=list(instr(f.cod));assert (I[a][0],I[a][1])==ma and (I[b][0],I[b][1])==mb,(I[a],I[b]);c=bytearray(f.cod);c[a*4:a*4+4]=c[b*4:b*4+4];f.cod=type(f.cod)(c);r=lua51.grava(x);assert len(r)==len(d) and sum(p!=q for p,q in zip(r,d))<=4;return r
    c=RAIZ+'/saida/vlr/00001_00000001.bin';d=open(c,'rb').read();orig=zipfile.ZipFile(io.BytesIO(pe.le(pe.ent[1]))).read('script/abresult.lua')
    # placar: a palavra passou de 40 para 88 px; x = R28 + 8 vira R28 + (-15), constante nova
    x=lua51.le(orig);f=[f for f in lua51.todas(x) if f.l0==44 and any(v==b'coop_01' for t,v in f.k)][0];I=list(instr(f.cod));op,a,b,k,_=I[304];assert (op,a,b)==(12,28,28) and k>255 and struct.unpack('<d',f.k[k-256][1])[0]==8.0
    f.k.append((3,struct.pack('<d',-15.)));n=len(f.k)-1;assert n<256;w=bytearray(f.cod);v=struct.unpack_from('<I',w,304*4)[0];struct.pack_into('<I',w,304*4,(v&~(511<<14))|((n+256)<<14));f.cod=bytes(w);r=lua51.grava(x);assert len(r)==len(orig)+9 and lua51.grava(lua51.le(r))==r
    open(c,'wb').write(zip_troca(d,'script/abresult.lua',r))
    # janela de salvar vazia
    d=open(c,'rb').read();x=lua51.le(zipfile.ZipFile(io.BytesIO(d)).read('script/save.lua'));k=0
    for f in lua51.todas(x):
        for i,(t,v) in enumerate(f.k):
            if v==b'NO DATA':f.k[i]=(t,b'SEM DADOS');k+=1
    assert k==1;open(c,'wb').write(zip_troca(d,'script/save.lua',lua51.grava(x)))
    g=pe.le(pe.ent[775]);x=lua51.le(g);l0=[f.l0 for f in lua51.todas(x) if any(v==b'minigame/ABGAME/coop_01.etc' for t,v in f.k)][0];poe(pe,775,troca(g,l0,9,27,(0,8),(13,8)),'lua');idioma(pe);print('scripts ok')
if __name__=='__main__':main();scripts()
