"""python tools/sky.py [polyhaven name]   real sky photo -> 6 faces, turned so its sun sits where the game's sun is"""
import numpy as np,cv2,os,sys,json,urllib.request
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/'; n=sys.argv[1] if len(sys.argv)>1 else 'kloofendal_43d_clear_puresky'; f=A+f'ground/{n}.hdr'
if not os.path.exists(f):
    q=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'curl'}),timeout=300).read(); open(f,'wb').write(q(json.loads(q('https://api.polyhaven.com/files/'+n))['hdri']['4k']['hdr']['url']))
H=cv2.imread(f,cv2.IMREAD_UNCHANGED).astype(np.float32); h,w=H.shape[:2]; lum=cv2.GaussianBlur(H.mean(-1),(0,0),6); y,x=np.unravel_index(lum[:h//2].argmax(),lum.shape)
el=90-180*(y+.5)/h; az=(x+.5)/w*2*np.pi; SUN=np.array([-.785,.602,.148]); want=np.arctan2(SUN[0],-SUN[2]); print(n,'sun height in photo %.1f deg, game %.1f'%(el,np.degrees(np.arcsin(SUN[1]))))
N=1024; t=(np.arange(N)+.5)/N*2-1; X,Y=np.meshgrid(t,-t); o=np.ones_like(X); F={'Ft':(X,Y,-o),'Bk':(-X,Y,o),'Rt':(o,Y,X),'Lf':(-o,Y,-X),'Up':(X,o,Y),'Dn':(X,-o,-Y)}
med=np.median(lum[:h//2]); T={}
WD=cv2.imread(A+'yard/woods.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255; WD[...,:3]=np.clip(WD[...,:3]*1.25,0,1)**2.2; WD[...,:3]*=WD[...,3:]; WD=cv2.resize(WD,(2048,1024),interpolation=cv2.INTER_AREA); WH,WW=WD.shape[:2] # the same bare woods, wrapped round the horizon: Roblox paint reflects only the sky picture
def woods(az,e,n,lo,hi,shift): # premultiplied colour and cover for each direction
    x=((az/(2*np.pi)*n+shift)%1)*WW-.5; y=(1-(e-lo)/(hi-lo))*WH-.5; r=cv2.remap(WD,x.astype(np.float32),np.clip(y,0,WH-1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); r[(e>=hi)|(e<=lo+.002)]=0; return r
for k,d in F.items():
    d=np.stack(d,-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); a=np.arctan2(d[...,0],-d[...,2])-want+az; e=np.arcsin(d[...,1]); e=np.maximum(e,np.radians(.6)) # below the horizon repeats the horizon haze
    c=cv2.remap(H,((a/(2*np.pi)%1)*w-.5).astype(np.float32),((.5-e/np.pi)*h-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    down=np.clip(-d[...,1:2]*14,0,1); c=c*(1-down)+down*med*np.array([.15,.21,.24])# dark ground below the horizon, so paint and chrome show a real horizon line
    er=np.arcsin(d[...,1])
    north=np.clip((d[...,2]/np.hypot(d[...,0],d[...,2]).clip(1e-6)-.6)/.3,0,1)[...,None] # taller woods over the yard, so a parked car's bonnet has trees to mirror
    for n_,lo,hi,sh,fade,m_ in((11,-.004,.085,.37,.55,1),(6,-.006,.165,.0,.18,1),(4,-.006,.40,.2,.12,north)): wd=woods(a,er,n_,lo,hi,sh)*m_; air=np.array([1.,.93,.86])*med*.62; c=c*(1-wd[...,3:])+(wd[...,:3]*med*2.0*(1-fade)+air*wd[...,3:]*fade)
    l=c.mean(-1,keepdims=True)/med; c=c/np.maximum(1,(l/1.15)**.72); c=c*np.array([1.06,1.,.95]) # hold back the glare round the sun, or half the paint goes white
    c=c/med*.36; c=c*(1+c/9)/(1+c); g=c.mean(-1,keepdims=True); c=g+(c-g)*1.12; T[k]=(np.clip(c,0,1)**(1/2.2)*255+.5).astype(np.uint8)
    if k=='Up': T[k]=np.rot90(T[k]) # Roblox lays the top face a quarter turn round
    if k=='Dn': T[k]=np.rot90(T[k],-1)
    cv2.imwrite(A+f'skyline/up/env_{k}.png',T[k])
cv2.imwrite(A+'search/sky.jpg',cv2.resize(np.hstack([T[k] for k in('Lf','Ft','Rt','Bk','Up')]),(1500,300)))
