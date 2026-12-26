r"""Telas do computador do VLR: "Inactive: No Data" etc. -> português, com as letras da própria tela -> saida\vlr_img\soltas"""
import sys,os,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vlr_cartaz import *
CW=7.5;rd=lambda n:abre(EN+f'{n:05d}.dds')
def cel(I,x,y,cor=(.42,1,.94)):
    """cobertura de uma célula de letra: fundo = canal vermelho/verde mais escuro da linha"""
    a=I[y:y+18,int(round(x)):int(round(x))+8,1];return a
def so(g):
    # tira manchas encostadas na borda da célula que são da letra vizinha
    n,k=nd.label(g>.1,np.ones((3,3)));o=g.copy()
    for i,q in enumerate(nd.find_objects(n)):
        a,b=q[1].start,q[1].stop
        if (b<=2 or a>=6) and k>1:o[n==i+1]=0
    return o
def letras():
    G=rd(52);C=rd(74);L={};fd=lambda I,y,x:I[y:y+18,x,1][:,None]
    def tira(I,x0,y,txt,xb):
        b=fd(I,y,xb);top=.985
        for k,ch in enumerate(txt):
            if ch!=' ' and ch not in L:
                x=int(round(x0+CW*k));g=np.clip((I[y:y+18,x-1:x+8,1]-b)/(1-b),0,1);g[g<.1]=0;g[:,8:]=0;g[:,0]=0;L[ch]=so(g)
    tira(G,553.5,37,'GTM-OM-B-514: Inactive: No Data',810);tira(G,528.5,9,'GAULEM Status',800)
    for n,t in enumerate(('4abdb4qr','tneb3gvr','dfmsvw8g')):tira(C,273.5,63+21*n,'CAMERA-'+t+' ',500)
    P=rd(263);ys=37+21*9;tira(P,553.5,ys,'GTF-FM-P-RTY: Inactive: No Data',810);return L
def escreve_cel(B,L,txt,x,y,cor):
    for k,ch in enumerate(txt):
        if ch!=' ':
            i=int(round(x+CW*k));g=L[ch][...,None];s=(slice(y,y+18),slice(i-1,i+8));B[s][...,:3]=B[s][...,:3]*(1-g)+np.array(cor)*g
if __name__=='__main__':
    L=letras();G=rd(52);M={'I':(G[38:54,660:788,:3],'Parado: Sem registro',-1.5),'N':(rd(74)[64:80,401:455,:3],'Sem registro',-.5)}
    r=next(y for y in range(37,400) if (G[y:y+14,660:780,0]>.7).any() and (G[y:y+14,660:780,1]<.3).all(-1).sum()>4 and (G[y+4:y+9,600:780,0]-G[y+4:y+9,600:780,1]).max()>.5)
    M['A']=(None,'Ativo : Com registro',0);o=np.zeros((18*2,9*len(L),1))
    ids=[int(os.path.basename(f)[:5]) for f in glob.glob(EN+'0*.dds')];tot={};feitas=[]
    for n in sorted(ids):
        I=rd(n)
        if I.shape[:2]!=(544,960):continue
        B=I.copy();c=0;u=(I[...,:3]*255).astype(np.uint8);ocup=[]
        for k in('I','N'):
            t=(M[k][0]*255).astype(np.uint8);R=cv2.matchTemplate(u,t,cv2.TM_CCOEFF_NORMED);ys,xs=np.where(R>.93)
            for y,x in sorted(zip(ys,xs),key=lambda q:-R[q]):
                if any(abs(y-a)<10 and x-b<140 and x-b>-20 for a,b in ocup):continue
                if k=='N' and any(abs(y-a)<10 for a,b in ocup):continue
                ocup.append((y,x));xf=x+(150 if k=='I' else 105);B[y-1:y+17,x-3:x+(130 if k=='I' else 60),:3]=np.median(I[y-1:y+17,xf-10:xf,:3],1)[:,None];escreve_cel(B,L,M[k][1],x+M[k][2]+.0,y-1,(.42,1,.94));c+=1
        # linha vermelha
        v=(I[...,0]-I[...,1]>.35);v[:,:500]=False;ys=np.where(v.sum(1)>8)[0]
        if len(ys) and len(ocup)>2 and ys[-1]-ys[0]<20:
            y=min((q for q,_ in ocup),key=lambda q:0);y=round((ys[0]-ocup[0][0])/21)*21+ocup[0][0];x=660
            cor=np.array([1,0,0.]);B[y-1:y+17,657:848,:3]=np.median(I[y-1:y+17,840:846,:3],1)[:,None];escreve_cel(B,L,M['A'][1],658.5,y-1,cor);c+=1
        if c:solta(n,B);feitas.append(n);tot[n]=c
    print(len(feitas),tot)
    A=lambda n:abre(SAI+f'soltas/{n:05d}.dds')[...,:3]
    q=np.concatenate([np.concatenate([G[:230,505:880,:3],A(52)[:230,505:880]],1),np.concatenate([rd(74)[20:200,230:605,:3],A(74)[20:200,230:605]],1)]);Image.fromarray((np.clip(q,0,1)*255).astype('uint8')).resize((1500,820),0).save(RAIZ+'/saida/vlr_f/z2.png')
