"""python tools/surfaces.py make|put   The shared surfaces every car and cabin is made of. Real scans (ambientCG, CC0), tiled at true size.
make  art/surf/dl (scans) -> art/skyline/up/surf_*.png     then python tools/up_images.py "surf_*"     put  one MaterialVariant each in MaterialService (Edit mode)
A scan is turned grey, so the part's colour tints it. rust and solar keep their own colour: leave those parts white. Roblox ignores a tint mask on a MaterialVariant (25 Dec 2026), so chips take the tint too."""
import os,sys,json,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); DL=H+'/../art/surf/dl/'; UP=H+'/../art/skyline/up/surf_'; Z=1024
# name: scan, metres per tile, contrast of the grey, own: how to find what keeps its own colour, metal and rough (None: from the scan, else value or (from, to)), normal strength, base material
S=dict(
 paint=('Plastic010',.5,.25,None,.35,(.16,.24),.35,'Metal'),
 scuff=('PaintedMetal002',1.5,.9,'metal',.30,(.26,.62),1,'Metal'),
 peel=('PaintedMetal006',1.7,.9,'metal',.25,(.40,.85),1,'Metal'),
 plate=('Metal038',1.3,1.3,None,.85,(.26,.62),1.2,'Metal'),
 satin=('Metal032',.6,.8,None,.8,(.26,.40),1,'Metal'),
 steel=('Metal009',.5,.7,None,1,(.20,.42),1,'Metal'),
 iron=('Metal021',1.0,.85,'warm',.75,(.32,.75),1.2,'Metal'),
 rust=('Metal025',1.0,1,'all',.35,(.55,.95),1.3,'Metal'),
 brass=('Metal007',.9,.75,None,1,(.14,.42),1,'Metal'),
 cast=('Rust004',.8,1.2,None,.55,(.55,.85),1.2,'Metal'),
 rubber=('Rubber004',.35,.8,None,0,(.70,.95),1.2,'Plastic'),
 plastic=('Plastic013A',.22,.5,None,0,(.45,.65),1.3,'Plastic'),
 leather=('Leather037',.35,.9,None,0,(.42,.68),1.4,'Leather'),
 fabric=('Fabric061',.22,.9,None,0,(.80,1),1.3,'Fabric'),
 carpet=('Carpet012',.45,1,None,0,(.9,1),1.4,'Fabric'),
 wood=('Wood066',.6,1,None,0,(.18,.40),.6,'Wood'),
 solar=('SolarPanel003',1.1,1,'all',.3,(.10,.35),.7,'Metal'),
 carbon=('',.09,1,None,.1,(.16,.30),1,'Plastic'),
)
def rd(n,k,mode='RGB'):
    f=f'{DL}{n}/{n}_1K-JPG_{k}.jpg'; return np.asarray(Image.open(f).convert(mode).resize((Z,Z),Image.LANCZOS),np.float32)/255 if os.path.exists(f) else None
def wr(n,k,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{UP}{n}_{k}.png')
def norm(a,lo,hi): p,q=np.percentile(a,(2,98)); return lo+(hi-lo)*np.clip((a-p)/max(q-p,1e-4),0,1)
def make(n):
    scan,_,con,own,me,ro,ns,_b=S[n]
    if n=='carbon': # twill weave, two over two
        y,x=np.mgrid[0:Z,0:Z]; k=Z//8; cx,cy=x//k,y//k; over=((cx+cy)%4<2); u=((x%k)/k-.5)*2; v=((y%k)/k-.5)*2; t=np.where(over,u,v); fib=.5+.5*np.sin(np.where(over,y,x)*2*np.pi/ (k/10)); g=.62+.24*np.where(over,1,-1)*.6+.08*(fib-.5); c=np.dstack([g]*3)*(1-.35*t[...,None]**4)
        nx=np.where(over,t*.35,0); ny=np.where(over,0,t*.35); a=np.ones((Z,Z)); r=.2+.1*t**2; m=np.full((Z,Z),me); N=np.dstack([nx,ny,np.sqrt(1-nx**2-ny**2)])
    else:
        c=rd(scan,'Color'); lum=(c**2.2)@np.array([.2126,.7152,.0722]); m0=rd(scan,'Metalness','L'); r0=rd(scan,'Roughness','L'); a=np.ones((Z,Z))
        if own=='metal': a=np.clip(1-m0*1.0,0,1) if m0 is not None else a; d=np.abs(c-np.median(c.reshape(-1,3),0)).max(-1); a=np.minimum(a,1-np.clip((d-.22)*6,0,1)) # chips and rust: not the paint's colour
        if own=='warm': a=1-np.clip((c[...,0]-c[...,2]-.04)*7,0,1)
        if own=='all': a=np.zeros((Z,Z))
        if n=='scuff': q=c.mean(-1,keepdims=True); c=np.clip(q*.55+.22,0,.62)*np.array([1,.99,.97]) # under this paint is plain steel, not the scan's blue primer
        w=a>.5; mean=lum[w].mean() if w.any() else lum.mean(); g=np.clip((lum/mean)**(con*.6),.2,1.25)*.8; g=np.clip(g,0,1)**(1/2.2); g=np.dstack([g]*3)
        c=g*a[...,None]+c*(1-a[...,None]); r=norm(r0,*ro); m=np.full((Z,Z),me,np.float32)
        if own=='metal': m=me*a+.75*(1-a); 
        N=rd(scan,'NormalGL')*2-1; N[...,:2]*=ns; N/=np.linalg.norm(N,axis=-1,keepdims=True)
    wr(n,'C',c); wr(n,'N',N*.5+.5); wr(n,'R',np.dstack([r]*3)); wr(n,'M',np.dstack([m]*3)); return n,round(float(c.mean()),2),round(float(a.mean()),2)
def put():
    sys.path.insert(0,H); from studio import Studio
    I=json.load(open(H+'/images.json')); rows=','.join(f'["{n}"]={{{",".join(f"{chr(34)}rbxassetid://{I[f"surf_{n}_{k}"]["id"]}{chr(34)}" for k in "CNRM")},{v[1]*3.57:.3f},"{v[7]}"}}' for n,v in S.items())
    s=Studio(); print(s.lua('local M={'+rows+'''} local MS=game.MaterialService local f=MS:FindFirstChild("CarSurfaces") or Instance.new("Folder") f.Name="CarSurfaces" f:ClearAllChildren() local n=0
for k,v in M do local m=Instance.new("MaterialVariant") m.Name="Car_"..k m.BaseMaterial=Enum.Material[v[6]] m.ColorMap,m.NormalMap,m.RoughnessMap,m.MetalnessMap=v[1],v[2],v[3],v[4] m.StudsPerTile=v[5] m.Parent=f n+=1 end f.Parent=MS return n.." surfaces"''')); s.close()
if __name__=='__main__':
    if sys.argv[1]=='make': [print(*make(n)) for n in (sys.argv[2:] or S)]
    else: put()
