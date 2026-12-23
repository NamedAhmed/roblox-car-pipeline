"""python tools/tex_skyline.py   raw maps + baked contact shadows -> art/skyline/up/*.png|jpg for upload. Paint areas keep a mask in alpha so one car can be any colour."""
import numpy as np,os
from PIL import Image
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/skyline/'; os.makedirs(A+'up',exist_ok=True)
L=lambda f,m='RGB':np.asarray(Image.open(f).convert(m).resize((1024,1024)),np.float32)/255
def W(n,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(A+'up/sky_'+n+'.png')
for n in ('Body','Parts','Bumper','Body_Inside','Wheels','Dash','Interior_Parts','material','Roll_Cage','Steering_Wheels','Seats','Floor_Fire','Rear_Seat','Doors'):
    c=L(A+f'raw/{n}_C.png'); mr=L(A+f'raw/{n}_MR.png'); ao=L(A+f'tex/ao_{n}.png','L')
    if n in('Parts','Bumper'): g=c.mean(-1,keepdims=True); w=(np.clip((mr[...,2:3]-.6)*4,0,1)*np.clip(1-(c.max(-1,keepdims=True)-c.min(-1,keepdims=True)-.18)*6,0,1)); c=c*(1-w)+np.clip(g*1.05,0,.86)*np.array([1,.99,.97])*w # chrome is grey, the sky makes it blue
    inside=n not in('Body','Bumper','Parts','Wheels')
    k=(.32 if inside else .45)+(1-(.32 if inside else .45))*ao[...,None] # never pitch black: Roblox adds its own shade on top
    if n in('Body','Bumper'):
        pink=np.clip((c[...,0]-c[...,1]-.25)*5,0,1); base=np.where(pink[...,None]>.5,np.ones(3)*.9,c)*k
        W(n+'_C',np.dstack([base,pink]))
        W(n+'_T',np.dstack([c*(1-pink[...,None]) if n=='Body' else c*0,np.maximum(1-k[...,0],1-pink if n=='Body' else 0)])) # plain texture: clear where the part's own colour shows, black only for contact shade
        r=mr[...,1]*(1-pink)+.1*pink; m=mr[...,2]*(1-pink)+.72*pink
    else: W(n+'_C',c*k); r,m=mr[...,1],mr[...,2]
    if n=='Wheels': r=np.where(m<.5,np.maximum(r,.72),r) # rubber
    W(n+'_R',np.dstack([r]*3)); W(n+'_M',np.dstack([m]*3))
    f=A+f'raw/{n}_N.png'
    if os.path.exists(f): W(n+'_N',L(f))
    print(n,'rough %.2f metal %.2f ao %.2f'%(r.mean(),m.mean(),ao.mean()))
