# Brief: soft, sunny, tidy. 2.6 x 1.55 x 1.8 m with luggage. Wheelbase 1.62, tyres 0.58 x 0.17.
# Remember it by: a cream dome that pours down over the mint tub like custard, luggage strapped on top.
# Budget 12,000 triangles. Palette: cream, mint, coral, tinted glass, rubber, lamp.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from car_kit import *
import numpy as np
M['cream']=mat('cream',(.90,.74,.50),.32); M['mint']=mat('mint',(.16,.56,.42),.3); M['coral']=mat('coral',(.75,.10,.055),.42); M['glass']=mat('glass',(.025,.085,.10),.07); M['tyre']=mat('tyre',(.022,.022,.026),.7); M['lamp']=mat('lamp',(1,.86,.6),.2,0,1.6)
# ---- helpers the kit lacks
def sweep(n,pts,r,m,k=8,closed=False,both=False):
    pts=[V(p) for p in pts]; N=len(pts); P=[]; u=None
    for i,p in enumerate(pts):
        d=(pts[(i+1)%N]-pts[i-1] if closed or 0<i<N-1 else pts[min(i+1,N-1)]-pts[max(i-1,0)]).normalized(); u=(d.orthogonal() if u is None else u-d*u.dot(d)).normalized(); w=d.cross(u)
        P+=[p+(u*math.cos(j*2*pi/k)+w*math.sin(j*2*pi/k))*(r[i] if isinstance(r,list) else r) for j in range(k)]
    if closed: # line the last ring up with the first
        a=P[-k:]; off=min(range(k),key=lambda s:(a[s]-P[0]).length)
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(N-1) for j in range(k)]
    F+=[((N-1)*k+(j+off)%k,(N-1)*k+(j+1+off)%k,(j+1)%k,j) for j in range(k)] if closed else [tuple(range(k)),tuple(range((N-1)*k,N*k))]
    obj(n+('L' if both else ''),P,F,m,0,0,True)
    if both: obj(n+'R',[flip(p) for p in P],F,m,0,0,True)
def smooth(o,deg=40):
    for q in (o if isinstance(o,tuple) else (o,)):
        bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active=q; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(deg))
def outward(o): # single sheets must face out, Roblox hides backs
    c=V((0,.1,.7)); d=o.data
    if sum((p.center-c).dot(p.normal)*p.area for p in d.polygons)<0: d.flip_normals()
    return o
def grid(n,rows,m,thick=.022,loop=False):
    w=len(rows[0]); smooth(outward(obj(n,[p for r in rows for p in r],[(i*w+j,i*w+(j+1)%w,(i+1)*w+(j+1)%w,(i+1)*w+j) for i in range(len(rows)-1) for j in range(w if loop else w-1)],m,0,thick,True)))
def ball(n,c,r,m,k=12,q=7,z0=-pi/2,both=False):
    P=[(c[0]+r[0]*math.cos(a)*math.cos(b),c[1]+r[1]*math.cos(a)*math.sin(b),c[2]+r[2]*math.sin(a)) for a in np.linspace(z0,pi/2,q) for b in np.arange(k)*2*pi/k]
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(q-1) for j in range(k)]
    if z0>-pi/2: F.append(tuple(range(k)))
    a=obj(n+('L' if both else ''),P,F,m,0,0,True); smooth(a)
    if both: smooth(obj(n+'R',[flip(p) for p in P],F,m,0,0,True))
# ---- the whole skin is one smooth function: t runs round the car (0 nose, pi tail), z is height
K=np.array([(.17,-1.10,1.13,.60),(.30,-1.24,1.24,.68),(.46,-1.30,1.29,.715),(.62,-1.275,1.29,.72),(.76,-1.16,1.24,.705),(.88,-.98,1.17,.685),(1.06,-.80,1.09,.66),(1.24,-.685,.985,.625),(1.41,-.535,.83,.555),(1.53,-.33,.60,.42),(1.598,-.12,.37,.255),(1.625,.10,.11,.004)])
ZZ=np.linspace(.17,1.625,400)
def herm(col):
    x,y=K[:,0],K[:,col]; d=np.gradient(y,x); d[-1]*=2.2; i=np.clip(np.searchsorted(x,ZZ)-1,0,len(x)-2); h=x[i+1]-x[i]; q=(ZZ-x[i])/h
    return y[i]*(1+2*q)*(1-q)**2+d[i]*h*q*(1-q)**2+y[i+1]*q*q*(3-2*q)+d[i+1]*h*q*q*(q-1)
Y0,Y1,HW=herm(1),herm(2),herm(3)
FA,RA,TR=(-.80,.29),(.82,.29),.29
def B(t,z,off=0):
    f,b,w=(float(np.interp(z,ZZ,a)) for a in(Y0,Y1,HW)); s,c=math.sin(t),math.cos(t); n=2.45; q=(abs(s)**n+abs(c)**n)**(-1/n); ym=.10
    x=w*s*q; y=ym-(ym-f)*c*q if c>0 else ym-(b-ym)*c*q
    for cy,cz in(FA,RA): x+=math.copysign(.105*math.exp(-((y-cy)/.34)**2-((z-.43)/.23)**2),s)*min(1,abs(s)*1.6) # soft pontoon over each wheel
    if off:
        e=1e-3; n_=(V(B(t+e,z))-V(B(t-e,z))).cross(V(B(t,min(z+e,1.6249)))-V(B(t,z-e))).normalized(); return tuple(V((x,y,z))+n_*off)
    return (x,y,z)
def split(t): # colour line: high at the doors, pours down over nose and tail
    a=abs(((t+pi)%(2*pi))-pi); g=lambda m,w:1/(1+math.exp((a-m)/w)); return .855-.30*g(.50,.085)-.27*(1-g(pi-.52,.085))
def low(t):
    z=.20; 
    for cy,cz in(FA,RA):
        for q in np.linspace(.66,.17,120):
            y=B(t,q)[1]
            if abs(math.sin(t))>.5 and math.hypot(y-cy,q-cz)<TR+.055: z=max(z,q); break
    return z
def tat(y,z): # angle where the skin crosses y at height z, left side
    a,b=.05,pi-.05
    for _ in range(40): c=(a+b)/2; a,b=(c,b) if B(c,z)[1]<y else (a,c)
    return a
Ra=TR+.055; cols=set(np.linspace(0,.62,8))|set(np.linspace(pi-.62,pi,8))
for cy,cz in(FA,RA): cols|={tat(cy-Ra*math.cos(a),max(.20,cz+Ra*math.sin(a))) for a in np.linspace(-.24,pi+.24,13)}
d0,d1=tat(-.36,.6),tat(.38,.6); cols|=set(np.linspace(d0,d1,6)); cols=sorted(cols); cols=[c for i,c in enumerate(cols) if i==0 or c-cols[i-1]>.012 or c in(d0,d1)]
def tub(n,ts):
    R=[]
    for q in (0,.1,.28,.5,.72,.9,1): R.append([B(t,low(t)*(1-q)+split(t)*q) for t in ts])
    grid(n,[[B(t,low(t),-.028) for t in ts]]+R,'mint',0)
g=.006; front=[c for c in cols if c<d0-1e-6]+[d0-g]; mid=[d0+g]+[c for c in cols if d0+1e-6<c<d1-1e-6]+[d1-g]; rear=[d1+g]+[c for c in cols if c>d1+1e-6]
tub('Nose',[-c for c in front[::-1]][:-1]+front); tub('DoorL',mid); tub('DoorR',[-c for c in mid[::-1]]); tub('Tail',rear+[2*pi-c for c in rear[::-1]][1:])
# ---- cream dome: four window patches in one ring, cap above, custard below
zb,zt=.90,1.43; tA,tB=.80,2.36; nh,nv=12,5
def patch(t0,t1,cz,h,wd,e=3.2):
    tc,ht=(t0+t1)/2,(t1-t0)/2; Bd=[(t0+(t1-t0)*i/nh,zb) for i in range(nh)]+[(t1,zb+(zt-zb)*i/nv) for i in range(nv)]+[(t1-(t1-t0)*i/nh,zt) for i in range(nh)]+[(t0,zt-(zt-zb)*i/nv) for i in range(nv)]
    H=[]
    for t,z in Bd: a,b=(t-tc)/ht,(z-(zb+zt)/2)/((zt-zb)/2); q=(abs(a)**e+abs(b)**e)**(-1/e); H.append((tc+a*q*wd,cz+b*q*h))
    return Bd,H
W=dict(Front=patch(-tA,tA,1.15,.205,.62),SideL=patch(tA,tB,1.15,.212,.67),Back=patch(tB,2*pi-tB,1.165,.175,.53),SideR=patch(-tB,-tA,1.15,.212,.67))
P=[];F=[]
for n,(Bd,H) in W.items():
    b=len(P); k=len(Bd)
    for q in(0,.5,1): P+=[B(a[0]*(1-q)+c[0]*q,a[1]*(1-q)+c[1]*q) for a,c in zip(Bd,H)]
    P+=[B(t,z,-.03) for t,z in H]; F+=[(b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j) for i in range(3) for j in range(k)]
    sweep('Seal'+n,[B(t,z,-.004) for t,z in H],.011,'tyre',5,True)
    tc=sum(a for a,_ in H)/k; c=sum(z for _,z in H)/k; G=[B(tc+(t-tc)*q,c+(z-c)*q,-.012) for q in(1.02,.55) for t,z in H]+[B(tc,c,-.012)]
    smooth(outward(obj('Windscreen' if n=='Front' else 'RearGlass' if n=='Back' else 'SideGlass'+n[-1],G,[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)]+[(k+j,k+(j+1)%k,2*k) for j in range(k)],'glass',0,0,True)))
ring=[tA*(-1+2*i/nh) for i in range(nh)]+[tA+(tB-tA)*i/nh for i in range(nh)]+[tB+(2*pi-2*tB)*i/nh for i in range(nh)]+[2*pi-tB+(tB-tA)*i/nh for i in range(nh)]; w=len(ring)
def band(Zs,F=F,P=P):
    b=len(P)
    for zf in Zs: P.extend(B(t,zf(t)) for t in ring)
    F+=[(b+i*w+j,b+i*w+(j+1)%w,b+(i+1)*w+(j+1)%w,b+(i+1)*w+j) for i in range(len(Zs)-1) for j in range(w)]
band([lambda t,z=z:z for z in(zt,1.485,1.533,1.568,1.594,1.611,1.625)]); band([lambda t,q=q:(split(t)-.012)*(1-q)+zb*q for q in(0,.25,.5,.75,1)]); smooth(outward(obj('Roof',P,F,'cream',0,0,True)))
fine=[t for t in np.linspace(-pi,pi,65)[:-1]]
sweep('Bead',[B(t,split(t)-.004,.004) for t in fine],.012,'cream',6,True)
# ---- arch rolls, sill, dark inside
for n,(cy,cz) in(('ArchF',FA),('ArchR',RA)): sweep(n,[(lambda y,z:B(tat(y,z),z,-.002))(cy-Ra*math.cos(a),cz+Ra*math.sin(a)) for a in np.linspace(-.2,pi+.2,14)],.017,'mint',6,both=True)
core('Core',[(-1.16,.34,.36,.24,.48),(-1.0,.40,.42,.20,.60),(-.46,.44,.46,.18,.86),(-.42,.62,.64,.18,.86),(.44,.62,.64,.18,.86),(.48,.44,.46,.18,.86),(1.0,.40,.42,.20,.66),(1.18,.36,.38,.24,.48)],'tyre')
# ---- wheels: whitewall, mint dish, cream cap
for n,(cy,cz) in(('F',FA),('R',RA)):
    c=(.60,cy,TR); lathe('Wheel'+n+'Tyre',c,[(.17,-.07),(.25,-.085),(.283,-.066),(.29,0),(.283,.062),(.262,.082),(.238,.088)],28,'tyre'); lathe('Wheel'+n+'Wall',c,[(.238,.088),(.19,.088),(.178,.070)],28,'cream')
    lathe('Wheel'+n+'Rim',c,[(.178,.070),(.165,.076),(.145,.045),(.10,.050)],28,'mint'); lathe('Wheel'+n+'Cap',c,[(.10,.045),(.098,.070),(.07,.090),(.03,.100),(.0,.102)],16,'cream')
# ---- lamps: deep cream bowls sunk into the shoulders
def bowl(n,c,d,R,lens,m='cream',both=True,k=18):
    d=V(d).normalized(); u=V((0,0,1)).cross(d).normalized(); w=d.cross(u); c=V(c)
    def rev(nm,pr,mm):
        Q=[c+(u*math.cos(i*2*pi/k)+w*math.sin(i*2*pi/k))*r*R+d*x*R for r,x in pr for i in range(k)]; f=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(pr)-1) for i in range(k)]
        smooth(obj(nm+('L' if both else ''),Q,f,mm,0,0,True)); both and smooth(obj(nm+'R',[flip(p) for p in Q],f,mm,0,0,True))
    rev(n+'Bowl',[(.35,-1.5),(.80,-.95),(1.0,-.2),(1.03,.05),(.96,.12),(.86,.02),(.84,-.08)],m); rev(n,[(.85,-.06),(.6,.10),(.3,.17),(.0,.19)],lens)
bowl('Lamp',(.525,-1.095,.60),(.20,-1,.12),.108,'lamp'); bowl('TailLamp',(.56,1.13,.60),(.40,1,.05),.07,'coral',k=14)
bowl('SpotLamp',(.24,-1.36,.415),(0,-1,.05),.062,'lamp','coral',False,14)
# ---- bumpers follow the skin, handles, mirrors, wiper
for n,a,z in(('BumperF',0,.33),('BumperR',pi,.35)): T=np.linspace(-.62,.62,13); sweep(n,[B(a+t,z,.055-.05*(abs(t)>.6)) for t in T],[.018]+[.034]*11+[.018],'cream',8)
sweep('Handle',[B(t,.76,o) for t,o in zip(np.linspace(d1-.21,d1-.06,5),(0,.022,.026,.022,0))],.011,'cream',6,both=True)
sweep('MirrorArm',[B(.86,.93,-.01),B(.86,.945,.05),B(.86,.985,.075)],.012,'cream',6,both=True); a=B(.86,1.015,.09); ball('Mirror',a,(.075,.035,.055),'cream',10,6,both=True)
sweep('Wiper',[B(.12,.925,.012),B(.02,1.0,.014),B(-.14,1.13,.014)],.007,'tyre',5)
sweep('Pipe',[(-.34,.95,.20),(-.34,1.20,.20),(-.34,1.31,.215)],.026,'coral',8)
# ---- rack and the strapped case
rz=1.625
for y in(-.12,.36): sweep(f'RackFoot{y}',[(x,y,z) for x,z in((-.47,1.42),(-.435,1.56),(-.40,rz),(0,rz+.004),(.40,rz),(.435,1.56),(.47,1.42))],.019,'cream',6)
q=[(.42,-.26),(.42,.50),(.34,.58),(-.34,.58),(-.42,.50),(-.42,-.26),(-.34,-.34),(.34,-.34)]; sweep('RackRail',[(x,y,rz+.03) for x,y in q],.019,'cream',6,True)
def case(n,c,s,m,bev=.05,seg=3):
    v=[(c[0]+a*s[0]/2,c[1]+b*s[1]/2,c[2]+d*s[2]/2) for a in(-1,1) for b in(-1,1) for d in(-1,1)]; o=obj(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bev); o.modifiers['b'].segments=seg
cc=(.02,.12,rz+.135); case('Case',cc,(.68,.54,.25),'coral',.055); case('CaseLip',cc,(.694,.554,.02),'cream',.008,1)
for x in(-.17,.21): case(f'Strap{x}',(x,.12,cc[2]),(.055,.558,.266),'cream',.05,2)
sweep('CaseGrip',[(-.05,-.145,cc[2]-.01),(-.04,-.20,cc[2]-.01),(.08,-.20,cc[2]-.01),(.09,-.145,cc[2]-.01)],.012,'cream',6)
if __name__=='__main__': finish('pudding',night=False)
