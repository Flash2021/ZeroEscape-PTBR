import sys,os,glob
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,'ferramentas')
from ver import abre;from PIL import Image,ImageDraw,ImageFont
F=sorted(glob.glob('fontes_livres/*.ttf'));F+=['C:/Windows/Fonts/'+f for f in('segoepr.ttf','Inkfree.ttf','comic.ttf','timesbi.ttf')]
o=Image.new('RGB',(1560,2300),(225,225,225));d=ImageDraw.Draw(o)
J=[(51612,(260,80,480,180)),(51720,(260,340,840,544)),(51688,(280,40,830,390)),(51708,(180,60,400,200)),(51636,(200,0,740,380)),(51644,(400,430,940,520))]
x=0
for i,b in J: m=abre(i).convert('RGB').crop(b);z=250/m.width if i!=51612 else 1.1;m=m.resize((int(m.width*z),int(m.height*z)),1);o.paste(m,(x,0));x+=m.width+5
y=185
for k,f in enumerate(F):
    X=(k%2)*780;q=ImageFont.truetype(f,40);d.text((X,y),os.path.basename(f)[:22],fill=(200,0,0));d.text((X+120,y),'Truth had gone, Remaining... Door C-deck Sea é ã',font=ImageFont.truetype(f,28),fill=(30,30,30))
    if k%2: y+=62
o.crop((0,0,1560,y+70)).save('saida/folhas/cf.png')
