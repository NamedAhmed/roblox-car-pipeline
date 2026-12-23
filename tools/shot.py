"""python tools/shot.py name [Edit|Client] [ex ey ez lx ly lz]   one picture into shots/"""
import sys,os
from studio import Studio
a=sys.argv; s=Studio(); f=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+f'/shots/{a[1]}.png'
v=[float(x) for x in a[3:]]; r=s.shot(f,*( (v[:3],v[3:]) if v else (None,None)),dm=a[2] if len(a)>2 else 'Edit'); s.close()
if r==f:
    from PIL import Image
    im=Image.open(f).convert('RGB'); im.thumbnail((1200,1200)); im.save(f[:-3]+'jpg',quality=82); os.remove(f); print(f[:-3]+'jpg')
else: print(r)
