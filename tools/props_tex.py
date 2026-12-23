"""python tools/props_tex.py   one painted-metal atlas for the cone, sign, mailbox and garage door: art/props/src/tex/paint_{C,N,R}.jpg"""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/props/src/tex/'; r=np.random.default_rng(3); N=1024
def noise(oct_,n=N):
    a=np.zeros((n,n))
    for k in oct_: a+=np.asarray(Image.fromarray(r.random((k,k)).astype('float32')).resize((n,n),Image.BICUBIC))/len(oct_)
    return a
big,fine=noise([4,9,20]),noise([90,300,700]); C=np.zeros((N,N,3)); R=np.full((N,N),.5); H=fine*.4
def patch(x,y,w,h,col,rough,dirt,dirtcol=(96,84,66)):
    s=np.s_[y:y+h,x:x+w]; g=np.clip((big[s]-.45)*3+(fine[s]-.5)*1.6,0,1)[...,None]*dirt
    C[s]=np.array(col)*(1-g)+np.array(dirtcol)*g+(fine[s][...,None]-.5)*14; R[s]=rough+g[...,0]*.35
patch(0,0,512,512,(214,206,188),.42,.35)          # garage door cream, grime rises from the bottom
yy=np.linspace(0,1,512)[:,None,None]**5*.55; C[:512,:512]=C[:512,:512]*(1-yy)+np.array((92,80,62))*yy
patch(0,512,256,256,(150,154,156),.38,.3,(110,96,84)) # galvanised
patch(256,512,256,256,(26,27,29),.34,.25,(70,62,52))  # black enamel
patch(0,768,256,256,(222,74,22),.55,.4,(84,60,44))    # cone orange
patch(256,768,256,256,(214,214,208),.4,.45,(110,102,92)) # reflective white
patch(512,512,256,256,(168,24,20),.4,.2)              # flag red
im=Image.new('RGB',(512,512),(232,232,226)); d=ImageDraw.Draw(im); f=lambda s:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s)
d.rounded_rectangle((14,14,497,497),28,outline=(18,18,18),width=9)
for t,y,s in(('MAXIMUM',48,84),('40',128,290),('km/h',408,66)): d.text((256-d.textlength(t,f(s))/2,y),t,fill=(18,18,18),font=f(s))
a=np.asarray(im).astype(float); g=np.clip((big[:512,512:]-.5)*2+(fine[:512,512:]-.5),0,1)[...,None]*.4; C[:512,512:]=a*(1-g)+np.array((120,104,84))*g; R[:512,512:]=.4+g[...,0]*.5
gx=np.gradient(H,axis=1)*3; gy=np.gradient(H,axis=0)*3; n=np.dstack([-gx,gy,np.ones_like(H)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(np.clip(C,0,255).astype('uint8')).save(O+'paint_C.jpg',quality=93); Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(O+'paint_N.jpg',quality=93); Image.fromarray(np.clip(R*255,0,255).astype('uint8')).save(O+'paint_R.jpg',quality=93)
