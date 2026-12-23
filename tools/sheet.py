"""python tools/sheet.py out a b c d   join shots two across"""
import sys
from PIL import Image
L=[Image.open(f'shots/{i}.jpg').convert('RGB') for i in sys.argv[2:]]; w=900; L=[i.resize((w,round(i.height*w/i.width))) for i in L]; h=max(i.height for i in L); o=Image.new('RGB',(w*2,h*((len(L)+1)//2)))
for n,i in enumerate(L): o.paste(i,((n%2)*w,(n//2)*h))
o.save(f'shots/{sys.argv[1]}.jpg',quality=88)
