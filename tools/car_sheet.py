"""python tools/car_sheet.py out.jpg prefix ...   the four look_car.py pictures of each model, one row each"""
from PIL import Image,ImageDraw
import sys
L=sys.argv[2:]; w,h=480,270; o=Image.new('RGB',(4*w,len(L)*h)); d=ImageDraw.Draw(o)
for j,c in enumerate(L):
    for i,x in enumerate('ABCD'): o.paste(Image.open(f'{c}{x}.png').convert('RGB').resize((w,h)),(i*w,j*h))
    d.text((5,j*h+5),c,fill='red')
o.save(sys.argv[1],quality=85)
