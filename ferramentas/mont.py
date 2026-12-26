import sys;from PIL import Image
a=[Image.open(p).convert('RGB').resize((960,540)) for p in sys.argv[2:]];w,h=a[0].size;c=2 if len(a)>1 else 1
o=Image.new('RGB',(w*c,h*((len(a)+c-1)//c)));[o.paste(i,(w*(k%c),h*(k//c))) for k,i in enumerate(a)];o.save(sys.argv[1])
