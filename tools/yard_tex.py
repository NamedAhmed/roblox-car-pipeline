"""python tools/yard_tex.py   materials for the yard from CC0 Poly Haven scans -> art/skyline/up/yard_*.png"""
import numpy as np,cv2,os,urllib.request,json
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/'; G=A+'yard/src/'; os.makedirs(G,exist_ok=True); U=A+'skyline/up/yard_'
q=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'curl'}),timeout=300).read()
def get(n):
    o=[]; f=None
    for k,s in(('Diffuse','C'),('nor_gl','N'),('Rough','R')):
        p=G+f'{n}_{s}.jpg'
        if not os.path.exists(p): f=f or json.loads(q('https://api.polyhaven.com/files/'+n)); open(p,'wb').write(q(f[k]['2k']['jpg']['url']))
        o.append(cv2.resize(cv2.imread(p).astype(np.float32)/255,(1024,1024),interpolation=cv2.INTER_AREA))
    return o
def tone(c,rgb,keep=.4,even=.6,con=1.): # pull a scan to a chosen colour, keep some of its own hue, flatten big blotches
    big=cv2.GaussianBlur(np.tile(c,(3,3,1)),(0,0),110)[1024:2048,1024:2048]; c=c*(c.mean((0,1))/big.clip(.03))**even
    g=c.mean(-1,keepdims=True); g=(g/g.mean()); g=np.clip(1+(g-1)*con,0,3); t=np.array(rgb[::-1],np.float32)/255; h=c/c.mean(-1,keepdims=True).clip(.02); h=h/h.mean((0,1)); return np.clip(g*t*(1+(h-1)*keep),0,1)
def save(n,c,nm,r,ns=1.):
    nm=nm*2-1; nm[...,1:]*=ns; nm/=np.linalg.norm(nm,axis=-1,keepdims=True).clip(.01)
    for k,a in(('C',c),('N',nm*.5+.5),('R',r)): cv2.imwrite(U+f'{n}_{k}.png',(a*255+.5).clip(0,255).astype(np.uint8))
if __name__=='__main__':
    os.makedirs(A+'skyline/up',exist_ok=True)
    c,n,r=get('concrete_floor_01'); save('slab',tone(c,(172,158,138),.35,.9,.38),n,np.clip(.82+(r-r.mean())*.5,0,1),.6)
    c,n,r=get('leafy_grass'); save('lawn',tone(c,(92,101,52),.2,.85,.8),n,np.full_like(r,.9),.8)
    c,n,r=get('forest_leaves_03'); save('floor',tone(c,(124,100,76),.3,.7,.9),n,np.full_like(r,.92))
    c,n,r=get('roof_slates_02'); save('roof',tone(c,(118,104,92),.4,.6,.9),n,np.clip(r,.75,1))
    c,n,r=get('yellow_stone_wall'); save('stone',tone(c,(168,150,130),.9,.5,.9),n,np.clip(r,.75,1))
    c,n,r=get('bark_brown_02'); save('bark',tone(c,(126,112,98),.25,.7,.9),n,np.full_like(r,.9))
    # clapboard siding, 8 boards to the tile
    y=(np.arange(1024)%128)/128.; rng=np.random.default_rng(2); grain=cv2.GaussianBlur(rng.random((1024,1024)).astype(np.float32),(0,0),sigmaX=30,sigmaY=.8); grain=(grain-grain.mean())/grain.std()
    s=np.where(y>.93,.45,1-.06*(1-y))[:,None]+grain*.012; c=np.stack([s*.70,s*.77,s*.82],-1); nn=np.zeros((1024,1024,3),np.float32); nn[...,2]=.5; nn[...,1]=np.where(y>.93,-.35,.06)[:,None]; nn[...,0]=1; nn[...,2]=0; nn=nn/np.linalg.norm(nn,axis=-1,keepdims=True); save('siding',np.clip(c,0,1),nn*.5+.5,np.full((1024,1024,3),.75))
    # lawn blade palette: across = blade colour, down = root to tip
    P=np.array([(104,116,54),(118,128,64),(92,106,48),(132,136,78),(102,120,58),(168,156,106),(138,104,66),(166,124,80)],np.float32)[:,::-1]/255; g=np.linspace(1.22,.62,64)[:,None,None]; pal=np.repeat((P[None]*g),32,1); cv2.imwrite(U+'blade_C.png',(np.clip(cv2.resize(pal,(256,256),interpolation=cv2.INTER_NEAREST),0,1)*255).astype(np.uint8))
    # twig sprays, 4 to a sheet
    S=2048; img=np.zeros((S,S),np.uint8); val=np.zeros((S,S),np.float32); rng=np.random.default_rng(7)
    def grow(cx,p,a,L,w,d):
        n=max(3,int(L/72)); kids=[]
        for i in range(n):
            a+=rng.normal(0,.13)+(-np.pi/2-a)*.05; e=p+np.array([np.cos(a),np.sin(a)])*L/n; t=max(3.,w*(1-.65*i/n))
            v=int(120+rng.random()*110); cv2.line(img,tuple(int(q*16) for q in p),tuple(int(q*16) for q in e),255,max(1,round(t)),cv2.LINE_AA,4); cv2.line(val,tuple(int(q) for q in p),tuple(int(q) for q in e),v/255,max(3,round(t)+4)); p=e
            if i>0 and d<3: kids.append((p.copy(),a,(n-i)/n))
        for k,(p2,a2,f) in enumerate(kids):
            for _ in range(1): grow(cx,p2,a2+(1 if (k+_)%2 else -1)*rng.uniform(.45,.95),L*rng.uniform(.42,.66)*(.6+.5*f),w*.55,d+1)
    for q in range(4):
        x0,y0=q%2*1024,q//2*1024; hold,hv=img.copy(),val.copy(); img[:]=0; val[:]=0; grow(0,np.array([x0+512.,y0+1018.]),-np.pi/2+rng.normal(0,.08),720,11,0); m=np.zeros_like(img); m[y0+4:y0+1020,x0+4:x0+1020]=1; img[:]=np.maximum(hold,img*m); val[:]=np.where(m>0,val,hv)
    v=np.where(val>0,val,.62); v=cv2.GaussianBlur(v,(0,0),1.2); tw=np.stack([v*78,v*92,v*106],-1); cv2.imwrite(U+'twig_C.png',cv2.resize(np.dstack([tw*1.15,img]).clip(0,255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA)); print('twig cover',(img>90).mean())
    # paint: metallic flake under a glassy coat, with a trace of noise (a perfectly flat grey picture was refused by Roblox)
    z=rng.normal(0,1,(1024,1024)).astype(np.float32)
    for k,m,s in(('M',.66,.010),('R',.035,.004)): cv2.imwrite(A+f'skyline/up/yard_paint_{k}.png',np.repeat(((m+z*s)*255).clip(0,255).astype(np.uint8)[...,None],3,-1))
    # chrome: the bumper map keeps its shading, but bright, fully metal and nearly mirror smooth
    b=cv2.imread(A+'skyline/up/sky_Bumper_C.png',-1).astype(np.float32); g=b[...,:3].mean(-1,keepdims=True); m=cv2.imread(A+'skyline/up/sky_Bumper_M.png').astype(np.float32)[...,:1]/255
    b[...,:3]=b[...,:3]*(1-m)+np.clip(g/np.percentile(g[m>.5],70)*214,0,226)*np.array([1.,.985,.97])*m if (m>.5).any() else b[...,:3]; cv2.imwrite(U+'chrome_C.png',b.astype(np.uint8)); r=cv2.imread(A+'skyline/up/sky_Bumper_R.png').astype(np.float32); cv2.imwrite(U+'chrome_R.png',np.clip(r*(1-m)+r*.25*m+4,0,255).astype(np.uint8))
    names=['slab','lawn','floor','roof','stone','bark','siding']; cv2.imwrite(A+'yard/tex.jpg',np.hstack([cv2.resize(cv2.imread(U+n+'_C.png'),(230,230)) for n in names]+[cv2.resize(255-img,(230,230),interpolation=cv2.INTER_AREA)[...,None].repeat(3,-1)]))
