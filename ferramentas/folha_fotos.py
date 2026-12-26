import sys
from PIL import Image
n=int(sys.argv[2]);O=Image.new('RGB',(1952,291*((n+3)//4)))
for k in range(n):O.paste(Image.open(f'{sys.argv[1]}{k+1}.png').convert('RGB').resize((488,291)),(k%4*488,k//4*291))
O.save(sys.argv[1]+'f.png')
