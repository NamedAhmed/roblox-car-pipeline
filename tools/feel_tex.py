"""python tools/feel_tex.py make     paints the smoke, spray, grass and skid pictures into RobloxExport/CarPipeline/feel
   python tools/turn.py Feel "python tools/feel_tex.py up"    uploads the new ones, ids land in tools/feel_images.json"""
import sys,os,json,hashlib,threading,functools,http.server,time
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as blur,map_coordinates as sample
OUT=os.path.expanduser('~/Downloads/RobloxExport/CarPipeline/feel/'); DB=os.path.dirname(os.path.abspath(__file__))+'/feel_images.json'
R=np.random.default_rng(7)
def norm(a): return (a-a.mean())/a.std()
def fbm(shape,s,oct=4,gain=.55,rng=R): return norm(sum(norm(blur(rng.standard_normal(shape).astype(np.float32),[max(.6,q/2**o) for q in (s if hasattr(s,'__len__') else [s]*len(shape))],mode='wrap'))*gain**o for o in range(oct)))
def save(n,rgb,a): os.makedirs(OUT,exist_ok=True); Image.fromarray((np.clip(np.dstack([rgb,a]),0,1)*255+.5).astype(np.uint8)).save(OUT+n+'.png')

def smoke(): # a rolling ball of real 3D smoke, lit from above so it shades itself, 16 moments of its life
    N=112; g=np.linspace(-1,1,N,dtype=np.float32); y,x,z=np.meshgrid(g,g,g,indexing='ij') # y down
    n1,n2=fbm((N,)*3,11,4,.62),fbm((N,)*3,5,3,.6); w=[fbm((N,)*3,14,2)*.12 for _ in range(3)]
    sheet=np.zeros((1024,1024,4),np.float32)
    for f in range(16):
        t=f/15; rho=np.hypot(x,z)+1e-4; ry=.46 # rolls like a doughnut: up through the middle, down the outside
        dx,dy=rho-ry,y; a=1.7*t*np.exp(-(dx*dx+dy*dy)*3.2); c,s=np.cos(a),np.sin(a)
        r2=dx*c-dy*s+ry; y2=dx*s+dy*c; k=r2/rho
        P=[(q+o*(.5+1.2*t))/2*N+N/2 for q,o in((y2,w[0]),(x*k,w[1]),(z*k,w[2]))]
        d1,d2=sample(n1,P,order=1,mode='wrap'),sample(n2,P,order=1,mode='wrap')
        rad=.74+.20*t**.6; r=np.sqrt(x*x+(y*1.08)**2+z*z)
        body=(rad-r)/rad*1.9+.30*d1+.15*d2-.12-.42*t**1.4
        d=np.clip(body*(1.25-.5*t),0,1)**1.7*np.clip((.97-r)*9,0,1)
        dens=d*(8.5*(1-t)**1.2+2.6)*(2/N)
        light=np.exp(-np.cumsum(np.roll(dens,1,0),0)*.75) # sun straight above
        T=np.exp(-np.cumsum(dens,2)); a_=1-np.exp(-dens); front=np.concatenate([np.ones((N,N,1),np.float32),T[...,:-1]],2)
        col=(.56+.50*light)*a_*front; A=1-T[...,-1]; C=np.where(A>1e-3,col.sum(2)/np.maximum(A,1e-3),.8)
        up=lambda q:np.asarray(Image.fromarray(q.astype(np.float32)).resize((240,240),3))
        m=np.zeros((256,256)); cc=np.full((256,256),.8); m[8:248,8:248]=up(A); cc[8:248,8:248]=up(C)
        q=blur(np.where(m>.02,cc,0),6)/np.maximum(blur((m>.02)*1.,6),1e-3); cc=np.where(m>.05,cc,np.where(q>.1,q,.8))
        i,j=divmod(f,4); sheet[i*256:i*256+256,j*256:j*256+256]=np.dstack([cc,cc,cc*1.0,np.clip(m,0,1)])
    save('smoke',sheet[...,:3],sheet[...,3])

def spray(): # mist torn into threads, with drops
    s=np.zeros((1024,1024)); g=np.linspace(-1,1,256); x,y=np.meshgrid(g,g)
    for f in range(16):
        r=np.hypot(x*1.05,y*1.05); m=np.clip(.35+.42*fbm((256,256),(26,12),4,.7)+.12*fbm((256,256),(9,3),2)-r*.75,0,1)
        dr=np.zeros((256,256))
        for _ in range(130):
            a,q=R.uniform(0,6.28),R.uniform(.05,.86); px,py=int(128+q*122*np.cos(a)),int(128+q*122*np.sin(a)); h=R.integers(1,6); dr[max(0,py-h):py+h,px:px+R.integers(1,3)]=R.uniform(.4,1)
        i,j=divmod(f,4); s[i*256:i*256+256,j*256:j*256+256]=np.clip(m*.75+blur(dr,.8)*.8,0,1)*np.clip((.96-r)*8,0,1)
    save('spray',np.full((1024,1024,3),.95),s)

def bits(): # torn blades and crumbs of soil, 16 kinds, tinted in game
    im=Image.new('RGBA',(2048,2048),(150,150,150,0)); d=ImageDraw.Draw(im)
    for f in range(16):
        i,j=divmod(f,4); cx,cy=j*512+256,i*512+256
        for _ in range(4 if f%2 else 2):
            a=R.uniform(0,6.28); L=R.uniform(70,150); b=R.uniform(-.9,.9); w=R.uniform(7,13); ox,oy=cx+R.uniform(-60,60),cy+R.uniform(-60,60); p,q=[],[]
            for k in range(13):
                t=k/12; an=a+b*t; ox+=np.cos(an)*L/12; oy+=np.sin(an)*L/12; ww=w*(1-t**2.2)+.6; p.append((ox-np.sin(an)*ww,oy+np.cos(an)*ww)); q.append((ox+np.sin(an)*ww,oy-np.cos(an)*ww))
            v=int(R.uniform(140,245)); d.polygon(p+q[::-1],fill=(v,v,int(v*.86),255))
        for _ in range(9):
            px,py,s=cx+R.uniform(-170,170),cy+R.uniform(-170,170),R.uniform(5,20 if f%2==0 else 11); v=int(R.uniform(70,130))
            d.polygon([(px+np.cos(a)*s*R.uniform(.6,1.1),py+np.sin(a)*s*R.uniform(.6,1.1)) for a in np.linspace(0,6.28,9)[:-1]],fill=(v,int(v*.86),int(v*.66),255))
    im=im.resize((1024,1024),3); a=np.asarray(im,np.float32)/255; save('bits',np.where(a[...,3:]>.02,a[...,:3],.5),a[...,3])

def skids(): # length runs left to right and repeats, then turned: a Beam runs along the height of its picture
    save=lambda n,c,a: globals()['save'](n,c.transpose(1,0,2),a.T)
    H,W=256,1024; v=np.linspace(-1,1,H)[:,None]; e=np.abs(v); grain=fbm((H,W),1.4,2,.8); lane=fbm((H,W),(5,260),3,.8); patch=fbm((H,W),(26,60),3)
    chip=np.clip(1.1+grain*.42+patch*.16,.12,1) # stones the rubber did not reach
    wob=fbm((1,W),(0,40),3)[0]*.02
    smear=np.clip((.93+wob-e)*7,0,1)*np.clip(.72+.24*lane,.12,1)*chip
    save('smear',np.full((H,W,3),1.),smear)
    band=np.exp(-((e-.74-wob)/.13)**2); ribs=np.clip(np.cos(v*np.pi*4.5)*2.2,0,1)*np.clip((.8-e)*8,0,1); u=np.arange(W)/W
    block=np.clip(np.sin((u[None]*64+np.abs(v)*1.6)*2*np.pi)*3+1.6,0,1)
    save('edge',np.full((H,W,3),1.),np.clip(band*np.clip(.86+.2*lane,0,1)+ribs*block*.17,0,1)*chip)
    lug=np.clip(np.sin((u[None]*46+e*1.1+wob*6)*2*np.pi)*1.4+.5,0,1)*np.clip((.8-e)*9,0,1); lip=np.exp(-((e-.86-wob*2)/.08)**2)
    a=np.clip((.95+wob*2+.05*patch-e)*6,0,1)*np.clip(.66+.24*patch+.12*lug+.14*grain,0,1); c=np.clip(.55-.13*lug+.34*lip+.13*grain+.07*patch,0.1,1)
    save('rut',np.dstack([c,c*.97,c*.92]),a)

if sys.argv[1]=='make':
    for f in (smoke,spray,bits,skids):
        if not [a for a in sys.argv[2:] if '.' not in a] or f.__name__ in sys.argv: f()
    ims=[Image.open(OUT+n+'.png').convert('RGBA') for n in('smoke','spray','bits')]+[Image.open(OUT+n+'.png').convert('RGBA').transpose(Image.TRANSPOSE) for n in('smear','edge','rut')]
    S=Image.new('RGB',(1536,1300),(96,98,100)) # contact sheet
    for k,im in enumerate(ims[:3]): im=im.resize((512,512)); im=im if k else im; S.paste(im,(k*512,0),im)
    for k,im in enumerate(ims[3:]): im=Image.merge('RGBA',[c.point(lambda p:p//9 if k<2 else p//2) for c in im.split()[:3]]+[im.split()[3]]); S.paste(im,(0,530+k*256),im)
    S.save(sys.argv[-1] if sys.argv[-1].endswith('.png') else OUT+'../feel_sheet.png')
else:
    from studio import Studio
    H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=OUT); H.func.log_message=lambda *a:None
    srv=http.server.ThreadingHTTPServer(('localhost',8797),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
    D=json.load(open(DB)) if os.path.exists(DB) else {}; old={n:d['id'] for n,d in D.items()}; s=Studio(); s.limit=100
    for n in('smoke','spray','bits','smear','edge','rut'):
        h=hashlib.md5(open(OUT+n+'.png','rb').read()).hexdigest()
        if D.get(n,{}).get('h')==h: continue
        u=f'http://localhost:8797/{n}.png?v={h[:6]}'; r=s.call('upload_image',imagePaths=[u])
        try: D[n]={'id':json.loads(r)[u].split('//')[1],'h':h}
        except Exception: print(n,r[:300])
        json.dump(D,open(DB,'w'),indent=0)
    s.close(); G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/client/Ground.luau'; g=open(G,encoding='utf8').read()
    for n,d in D.items(): g=g.replace('@'+n+'@',d['id']).replace(old.get(n,'@'),d['id'])
    open(G,'w',encoding='utf8',newline='\n').write(g); print({k:v['id'] for k,v in D.items()}) # the game file follows by itself
