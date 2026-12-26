"""miniaturas (160x90) e hash das imagens grandes; parte g de 4 -> saida/mini_g.npz"""
import sys,io,hashlib
sys.path.insert(0,'ferramentas');from ze_bin import Pacote
from PIL import Image
import numpy as np
pk=Pacote('C:/Program Files (x86)/Steam/steamapps/common/Zero Escape The Nonary Games/ze1_data.bin');g=int(sys.argv[1])
R=[l.split('\t') for l in open('dados/imgs.tsv')];R=[(int(a),int(w),int(h)) for a,t,w,h,s in R if int(w)*int(h)>=960*500 or t=='dds' and int(w)>90 and int(h)>90]
I=[];M=[];H=[];D=[]
for i,w,h in R[g::4]:
    b=pk.le(pk.ent[i])
    try: im=Image.open(io.BytesIO(b)).convert('RGBA')
    except Exception as e: print(i,w,h,e);continue
    f=Image.new('RGBA',im.size,(70,90,70,255));f.alpha_composite(im)
    I.append(i);H.append(hashlib.md5(b).hexdigest());D.append((w,h));M.append(np.asarray(f.convert('RGB').resize((192,109),Image.BOX)))
np.savez(f'saida/mini_{g}.npz',I=I,H=H,D=D,M=np.array(M));print(g,len(I))
