# FARSIDE: original six wheeled moon hauler.
# Mood: fast, exposed, sunbleached. Length 7.3 with tow eye, width 2.95, height 2.35 to the whip tip (cab roof 1.5).
# Axles at y -1.45, .72, 2.28 (gap for saddle cargo). Tyre radius .58 / .62 / .66, so it sits nose down.
# Remember it by: woven wheels you can see the arms through, and a gold faceted cab hung out past the front axle.
# Budget: 60,000 triangles, half of it in the wheels.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from car_kit import *
import random; random.seed(7)
# ---- materials: ceramic, dark (also solar cells), glass, metal, orange, lamp
M.clear()
def dusty(n,base,rough,metal=0,dust=.6,var=.0,bare=None,lowz=1.5):
    q=M[n]=mat(n,base,rough,metal); N,L=q.node_tree.nodes,q.node_tree.links; b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry')
    def noise(s,stretch=(1,1,1)):
        t=N.new('ShaderNodeTexNoise'); p=N.new('ShaderNodeMapping'); p.inputs['Scale'].default_value=stretch; L.new(g.outputs['Position'],p.inputs[0]); L.new(p.outputs[0],t.inputs['Vector']); t.inputs['Scale'].default_value=s; t.inputs['Detail'].default_value=8; return t.outputs[0]
    def rmp(x,a,c,lo=0,hi=1):
        r=N.new('ShaderNodeMapRange'); L.new(x,r.inputs[0])
        for i,v in enumerate((a,c,lo,hi)): r.inputs[i+1].default_value=v
        return r.outputs[0]
    def op(k,x,y):
        m=N.new('ShaderNodeMath'); m.operation=k; m.use_clamp=True
        for i,e in enumerate((x,y)):
            if isinstance(e,(int,float)): m.inputs[i].default_value=e
            else: L.new(e,m.inputs[i])
        return m.outputs[0]
    def mix(f,x,y):
        m=N.new('ShaderNodeMix'); m.data_type='RGBA'; L.new(f,m.inputs[0])
        for i,e in((6,x),(7,y)):
            if isinstance(e,tuple): m.inputs[i].default_value=(*e,1)
            else: L.new(e,m.inputs[i])
        return m.outputs[2]
    col=mix(rmp(g.outputs['Random Per Island'],0,1),tuple(v*(1-var) for v in base),base)
    if bare: # chipped edges
        bv=N.new('ShaderNodeBevel'); bv.samples=4; bv.inputs[0].default_value=.008; d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(bv.outputs[0],d.inputs[0]); L.new(g.outputs['Normal'],d.inputs[1])
        col=mix(op('MULTIPLY',rmp(d.outputs['Value'],.99,.90),rmp(noise(13),.50,.62)),col,bare)
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=4; ao.inputs['Distance'].default_value=.10
    s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0])
    low=op('MULTIPLY',rmp(s.outputs[2],lowz,.45),rmp(noise(3.2,(1,.5,1.6)),.42,.56)); cav=op('MULTIPLY',rmp(ao.outputs['AO'],.75,.3),.8); film=op('MULTIPLY',rmp(noise(2.1,(1.6,.45,1)),.49,.58),.80)
    f=op('MULTIPLY',op('MAXIMUM',op('MAXIMUM',low,cav),film),dust); L.new(mix(f,col,(.15,.145,.14)),b.inputs['Base Color'])
    L.new(op('MULTIPLY',op('SUBTRACT',1,f),metal),b.inputs['Metallic']); L.new(op('ADD',rmp(noise(9),.3,.7,max(.03,rough-.06),rough+.06),op('MULTIPLY',f,.45)),b.inputs['Roughness'])
dusty('ceramic',(.80,.785,.75),.42,0,1.0,.24,(.12,.12,.12)); dusty('dark',(.012,.017,.036),.30,0,.40,.35); dusty('metal',(.44,.43,.41),.34,.9,.60,.15); dusty('orange',(.86,.17,.015),.42,0,.45,.1,(.30,.29,.28))
dusty('glass',(.95,.52,.13),.10,1,.16,.18); M['lamp']=mat('lamp',(1,.95,.86),.3,0,6)
# ---- helpers the kit does not have
def both(n,P,F,m,side=2,**k): # side 2 pair, 1 left only, -1 right only
    if side!=-1: obj(n+'L',P,F,m,**k)
    if side!=1: obj(n+'R',[flip(p) for p in P],F,m,**k)
def inset(Q,d):
    o=[]
    for i,p in enumerate(Q):
        a=(Q[i-1]-p).normalized(); b=(Q[(i+1)%len(Q)]-p).normalized(); o.append(p+(a+b)*(d/max(.2,a.cross(b).length)))
    return o
def nrm(Q): # points away from the car's middle line
    n=sum((Q[i].cross(Q[(i+1)%len(Q)]) for i in range(len(Q))),V((0,0,0))).normalized(); return n
def rings(P,F,R,cap=True):
    b=len(P); k=len(R[0])
    for r in R: P+=r
    F+=[(b+j*k+i,b+j*k+(i+1)%k,b+(j+1)*k+(i+1)%k,b+(j+1)*k+i) for j in range(len(R)-1) for i in range(k)]
    if cap: F.append(tuple(b+(len(R)-1)*k+i for i in range(k)))
def plate(P,F,Q,out,gap=.005,h=.016,ch=.009): # raised tile with a chamfer
    Q=[V(q) for q in Q]; n=nrm(Q); n=n if n.dot(V(out))>0 else -n; a=inset(Q,gap); rings(P,F,[[p-n*.012 for p in a],[p+n*(h-ch*.7) for p in a],[p+n*h for p in inset(Q,gap+ch)]])
def tiled(n,Q,out,nu,nv,m='ceramic',side=2,skip=(),brick=False,h=.014): # fills a four sided face with tiles, nu along a-b, nv along a-d
    a,b,c,d=[V(q) for q in Q]; at=lambda u,v:(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v; P=[];F=[]
    for j in range(nv):
        cuts=[i/nu for i in range(nu+1)]
        if brick and j%2 and nu>1: cuts=[0]+[(i+.5)/nu for i in range(nu)]+[1]
        for i in range(len(cuts)-1):
            if (i,j) in skip: continue
            u,w=cuts[i],cuts[i+1]; plate(P,F,[at(u,j/nv),at(w,j/nv),at(w,(j+1)/nv),at(u,(j+1)/nv)],out,.0032,h+random.uniform(-.0025,.0025),.008)
    both(n,P,F,m,side)
def pane(n,Q,out,b=.045,m='glass',fm='ceramic',side=2): # raised frame, recessed pane
    Q=[V(q) for q in Q]; k=nrm(Q); k=k if k.dot(V(out))>0 else -k; P=[];F=[]; a=inset(Q,.005)
    rings(P,F,[[p-k*.012 for p in a],[p+k*.016 for p in a],[p+k*.026 for p in inset(Q,.015)],[p+k*.026 for p in inset(Q,b)],[p-k*.006 for p in inset(Q,b+.010)]],False); both(n+'Frame',P,F,fm,side)
    both(n,[p+k*.002 for p in inset(Q,b+.004)],[tuple(range(len(Q)))],m,side)
def sweep(n,pts,r,m='metal',k=6,side=2,smooth=True,P=None,F=None): # bent tube, handrail, spring, hose
    own=P is None; P=[] if own else P; F=[] if own else F; pts=[V(p) for p in pts]; u=None; R=[]
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); u=(t.orthogonal() if u is None else u-t*u.dot(t)).normalized(); w=t.cross(u); R.append([p+(u*math.cos(j*2*pi/k)+w*math.sin(j*2*pi/k))*r for j in range(k)])
    b=len(P); rings(P,F,R); F.append(tuple(b+j for j in range(k)))
    if own: both(n,P,F,m,side,smooth=smooth)
def beam(n,pts,m,side=2,bev=0): # pts: (centre, half width in x, half height), chamfered box section along a path
    R=[]; c=[V(p[0]) for p in pts]
    for i,(p,w,h) in enumerate(pts):
        t=(c[min(i+1,len(c)-1)]-c[max(i-1,0)]).normalized(); u=(V((1,0,0))-t*t.x).normalized(); v=t.cross(u); q=.35*min(w,h); R.append([V(p)+u*a+v*b for a,b in((w-q,h),(w,h-q),(w,q-h),(w-q,-h),(q-w,-h),(-w,q-h),(-w,h-q),(q-w,h))])
    P=[];F=[]; rings(P,F,R); F.append(tuple(range(8))); both(n,P,F,m,side,bev=bev)
def capsule(n,x,z,R,m,side=2,c=.42): # R: (y, half width, half height), chamfered section along y
    P=[];F=[]; q=[[V((x+a*w*s,y,z+b*h*t)) for a,b,s,t in((1,1,1-c,1),(1,1,1,1-c),(1,-1,1,1-c),(1,-1,1-c,1),(-1,-1,1-c,1),(-1,-1,1,1-c),(-1,1,1,1-c),(-1,1,1-c,1))] for y,w,h in R]; rings(P,F,q); F.append(tuple(range(8))); both(n,P,F,m,side)
def round_y(n,x,z,R,m,k=16,side=2): # R: (radius, y)
    P=[];F=[]; rings(P,F,[[V((x+r*math.cos(i*2*pi/k),y,z+r*math.sin(i*2*pi/k))) for i in range(k)] for r,y in R]); F.append(tuple(range(k))); both(n,P,F,m,side,smooth=True)
# ---- airless wheel: two families of wire crossing over and under, cleats, bump hoop, open rim
def woven(n,c,R,W,N=36):
    h=W/2; prof=[(-.66,.60),(-1.0,.79),(-.80,.94),(0,.985),(.80,.94),(1.0,.79),(.66,.60)]; K=len(prof)-1; P=[];F=[]
    for fam in(1,-1):
        for i in range(N):
            pts=[]
            for k,(x,r) in enumerate(prof):
                a=(i+fam*k/2)*2*pi/N; q=R*r+.006*fam*(-1)**k*(0<k<K); pts.append((c[0]+x*h,c[1]+q*math.cos(a),c[2]+q*math.sin(a)))
            sweep('',pts,.0068,k=3,P=P,F=F)
    both(n+'Weave',P,F,'metal')
    P=[];F=[] # shoulder hoops tie the weave together
    for X in(-1.0,1.0): sweep('',[(c[0]+X*h*1.01,c[1]+R*.80*math.cos(i*pi/18),c[2]+R*.80*math.sin(i*pi/18)) for i in range(37)],.011,k=4,P=P,F=F)
    both(n+'Bead',P,F,'metal')
    P=[];F=[]; k=22 # cleats: swept, split left and right, half the tread is left open
    for i in range(k):
        for s in(-1,1):
            a0=(i+.0*(s>0))*2*pi/k; pt=lambda x,r,t:V((c[0]+s*x*h,c[1]+R*r*math.cos(a0+t*2*pi/k),c[2]+R*r*math.sin(a0+t*2*pi/k)))
            for x0,x1,r0,r1,t0 in((.06,.80,1.0,.945,0),):
                b=len(P); d=.34; e=t0+.42; P+=[pt(x0,r0,t0),pt(x1,r1,e),pt(x1,r1,e+d),pt(x0,r0,t0+d)]+[pt(x0,r0-.03,t0-.06),pt(x1,r1-.03,e-.06),pt(x1,r1-.03,e+d+.06),pt(x0,r0-.03,t0+d+.06)]; F+=[tuple(b+j for j in f) for f in((0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))]
    both(n+'Cleats',P,F,'metal')
    q=.60*R; lathe(n+'Rim',c,[(q-.030,h*.50),(q+.012,h*.56),(q+.014,h*.70),(q-.020,h*.70),(q-.030,h*.50),(q-.030,-h*.5),(q-.020,-h*.70),(q+.014,-h*.70),(q+.012,-h*.56),(q-.030,-h*.5)],30,'metal')
    lathe(n+'Hoop',c,[(R*.79,-h*.16),(R*.80,-h*.16),(R*.80,h*.16),(R*.79,h*.16),(R*.79,-h*.16)],32,'dark')
    P=[];F=[]
    for i in range(5): # forked spokes, dished inward
        a=i*2*pi/5
        for s in(-1,1):
            f=[]
            for r,t,x,w,d in((.075,s*.12,h*.62,.017,.022),(q*.55,s*.09,h*.50,.012,.017),(q-.028,s*.21,h*.52,.014,.014)):
                e=V((0,math.cos(a+t),math.sin(a+t))); g=V((0,-e.z,e.y)); o=V((c[0]+x,c[1],c[2]))+e*r; f.append([o+g*w+V((d,0,0)),o-g*w+V((d,0,0)),o-g*w*1.2-V((d,0,0)),o+g*w*1.2-V((d,0,0))])
            rings(P,F,f)
    both(n+'Spokes',P,F,'ceramic')
    lathe(n+'Motor',c,[(.0,-h*1.25),(.09,-h*1.25),(.105,-h*1.1),(.105,-h*.75),(.12,-h*.72),(.12,-h*.45),(.105,-h*.42),(.105,h*.05),(.09,h*.3),(.09,h*.55)],20,'metal'); lathe(n+'Hub',c,[(.095,h*.45),(.095,h*.68),(.075,h*.78),(.045,h*.80),(.04,h*.70),(0,h*.70)],14,'metal'); lathe(n+'HubRing',c,[(.078,h*.76),(.080,h*.83),(.060,h*.85),(.056,h*.76)],14,'orange')
AX=[('F',(1.20,-1.45,.58),.42,1),('M',(1.22,.72,.62),.44,-1),('R',(1.22,2.28,.66),.48,-1)]
def corner(t,c,W,s): # s: +1 arm reaches forward from a pivot behind the axle, -1 the other way
    x,y,R=c; woven('Wheel'+t,c,R,W); px,py,pz=.50,y+s*.82,.74; ix=x-W/2-.10
    beam('Arm'+t,[((px+.03,py,pz),.055,.105),((px+.10,y+s*.52,pz+.10),.055,.11),((ix-.03,y+s*.20,R+.25),.046,.09),((ix,y+s*.04,R+.03),.040,.075),((ix,y-s*.05,R-.03),.040,.07)],'ceramic')
    beam('ArmRib'+t,[((px+.092,y+s*.70,pz+.02),.02,.05),((px+.155,y+s*.50,pz+.095),.02,.05),((ix+.025,y+s*.24,R+.27),.02,.04)],'dark')
    lathe('Pivot'+t,(px,py,pz),[(.15,-.06),(.15,.02),(.13,.04),(.13,.10),(.10,.115),(.055,.115),(.05,.09),(0,.09)],18,'metal'); lathe('PivotSeal'+t,(px,py,pz),[(.140,.035),(.152,.045),(.152,.065),(.140,.075)],18,'orange')
    a=V((px+.17,y+s*.36,pz+.20)); b=V((.53,y+s*.16,1.31)); d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); l=(b-a).length
    sweep('Damper'+t,[a,a+d*l*.55],.034,'dark',10); sweep('DamperRod'+t,[a+d*l*.5,b],.015,'metal',8)
    beam('DamperMount'+t,[((.40,y+s*.16,1.27),.05,.06),((.56,y+s*.16,1.30),.035,.04)],'metal')
    sweep('Spring'+t,[a+d*l*(.10+.74*i/50)+(u*math.cos(i*pi/4)+w*math.sin(i*pi/4))*.055 for i in range(51)],.010,'orange',4)
    sweep('Cable'+t,[(.40,y+s*.45,.70),(.56,y+s*.40,.68),(ix-.03,y+s*.22,R+.06),(ix-.05,y+s*.02,R+.10),(ix+.02,y-s*.02,R+.09)],.013,'dark',5)
    G=[]; r=R+.075
    for i,(e,k) in enumerate(((46,.50),(60,.80),(78,.92),(98,.90),(116,.70),(130,.42))): # guard over the front half of the wheel
        e=math.radians(e); f=lambda X,q:(x+X*k*W/2,y-q*math.cos(e),R+q*math.sin(e)); G.append([V(p) for p in(f(-.98,r-.02),f(-.55,r+.022),f(.55,r+.022),f(.98,r-.02))])
    loft('Guard'+t,G,'dark','pair',0,.014); loft('GuardEdge'+t,[[q[1]+V((0,0,.012)),q[2]+V((0,0,.012))] for q in G[1:5]],'ceramic','pair',0,.012)
    for e in(66,108): e=math.radians(e); sweep('GuardStay'+t+str(int(e*9)),[(ix,y,R+.02),(ix-.01,y-.6*R*math.cos(e),R+.7*R*math.sin(e)),(x-W*.36,y-(r+.012)*math.cos(e),R+(r+.012)*math.sin(e))],.011,'metal',5)
for t,c,W,s in AX: corner(t,c,W,s)
# ---- cab: a cut gem, narrow at the nose
N0,N1,P1=(0,-3.86,.575),(0,-3.95,.70),(.27,-3.80,.70); P0=(.23,-3.71,.575); W0,W1=(0,-3.46,.93),(.42,-3.24,.93); T0,T1,T2=(0,-2.62,1.44),(.36,-2.52,1.42),(.57,-2.38,1.37); Q1,Q2=(.79,-2.76,.96),(.84,-2.20,1.00); A1,A2=(.90,-2.84,.78),(.93,-2.18,.82); C1,C2=(.62,-2.84,.44),(.64,-2.18,.42); R0,R1,R2=(0,-2.06,1.50),(.35,-2.08,1.48),(.54,-2.12,1.42)
def shrink(p,k=.022): m=V((0,-2.75,.95)); p=V(p); d=(p-m); e=p-d.normalized()*k; return V((0 if p.x==0 else e.x,e.y,e.z))
cage=[N0,P0,C1,C2,(0,-2.18,.42),N1,P1,A1,A2,W0,W1,Q1,Q2,T0,T1,T2,R0,R1,R2,(0,-2.84,.44)]; f=[(0,1,6,5),(1,2,7,6),(2,3,8,7),(5,6,10,9),(6,7,11,10),(7,8,12,11),(9,10,14,13),(10,11,15,14),(11,12,18,15),(13,14,17,16),(14,15,18,17),(0,19,2,1),(19,4,3,2),(4,16,17,18,12,8,3)]
P=[shrink(p) for p in cage]; obj('CabCore',P+[flip(p) for p in P],f+[tuple(i+20 for i in q[::-1]) for q in f],'dark')
tiled('Hood',[N1,P1,W1,W0],(0,-.5,1),3,4); tiled('NoseSide',[P1,A1,Q1,W1],(1,-1,.5),7,2); tiled('CabSide',[A1,A2,Q2,Q1],(1,0,.3),4,2,brick=False)
tiled('Chin',[P0,C1,A1,P1],(1,-1,-.5),7,2,'dark'); pane('DoorLow',[C1,C2,A2,A1],(1,0,-.5),.035,'ceramic','dark'); H=[V(q) for q in(C1,C2,A2,A1)]; hn=V((.79,0,-.61)); tiled('Hatch',[q+hn*.012 for q in inset(H,.075)],hn,3,2,'ceramic',h=.012)
hp=lambda u,v,o:(H[0]*(1-u)+H[1]*u)*(1-v)+(H[3]*(1-u)+H[2]*u)*v+hn*o
sweep('HatchPull',[hp(.74,.28,.02),hp(.74,.30,.065),hp(.74,.74,.065),hp(.74,.76,.02)],.013,'orange'); [sweep(f'HatchHinge{i}',[hp(.075,v,.035),hp(.075,v+.13,.035)],.018,'metal',8) for i,v in enumerate((.18,.68))]; tiled('CabRoof',[T0,T1,R1,R0],(0,0,1),3,4); tiled('CabRoofSide',[T1,T2,R2,R1],(.5,0,1),1,3)
pane('Windscreen',[W0,W1,T1,T0],(0,-1,1),.022,fm='dark'); pane('Quarterlight',[W1,Q1,T2,T1],(1,-1,.6),.026,fm='dark'); pane('SideGlass',[Q1,Q2,R2,T2],(1,0,.6),.032,fm='dark')
pane('LampBed',[N0,P0,P1,N1],(0,-1,0),.014,'dark')
for i,x in enumerate((.052,.118,.184)): y=-3.915+x*.53; round_y(f'LampRing{i}',x,.638,[(.026,y+.04),(.031,y+.03),(.031,y-.016),(.026,y-.020),(.024,y-.004)],'metal',14); round_y(f'Lamp{i}',x,.638,[(.025,y+.01),(.025,y-.008)],'lamp',12)
loft('Brow',[[(0,-2.80,1.435),(0,-2.44,1.505)],[(.38,-2.69,1.415),(.36,-2.36,1.485)],[(.635,-2.47,1.35),(.56,-2.22,1.445)]],'ceramic','mid',.005,.022)
loft('Skid',[[(0,-3.80,.55),(0,-2.9,.395),(0,-2.1,.38)],[(.20,-3.68,.55),(.46,-2.88,.395),(.48,-2.1,.38)],[(.27,-3.60,.585),(.60,-2.86,.45),(.62,-2.1,.43)]],'metal','mid',.004,.016)
sweep('RailDoor',[(.90,-2.72,1.00),(.955,-2.72,1.03),(.965,-2.30,1.045),(.90,-2.28,1.02)],.014,'orange'); sweep('RailRoof',[(.46,-2.40,1.41),(.46,-2.40,1.51),(.45,-2.12,1.54),(.45,-2.12,1.44)],.014,'orange'); sweep('RailNose',[(.33,-3.40,.85),(.33,-3.44,.94),(.14,-3.55,.94),(.14,-3.52,.85)],.012,'orange')
for i,z in enumerate((.36,.22)): sweep(f'Step{i}',[(.60,-2.66,.47),(.74+.02*i,-2.66,z),(.74+.02*i,-2.36,z),(.60,-2.36,.47)],.012,'orange')
# ---- spine: tiled shell over a truss
SP=[(-2.10,.40,.30,1.36,.72),(-1.60,.38,.28,1.38,.94),(0,.40,.28,1.38,.97),(1.4,.43,.28,1.37,.95),(2.55,.42,.28,1.36,.93),(3.02,.34,.24,1.32,.96)] # y, side half width, roof half width, top, bottom
sec=lambda y,w,r,t,b:[(0,y,t),(r,y,t-.02),(w,y,t-.17),(w,y,b+.13),(w-.13,y,b)]
core('SpineCore',[(y,w-.15,w-.02,b+.02,t-.18) for y,w,r,t,b in SP]); loft('SpineTop',[[(0,y,t-.012),(r-.01,y,t-.032),(w-.012,y,t-.18),(w-.012,y,b+.13),(w-.14,y,b+.01),(0,y,b+.01)] for y,w,r,t,b in SP],'dark','mid',0,0)
for i in range(5):
    a,b=sec(*SP[i]),sec(*SP[i+1]); L=SP[i+1][0]-SP[i][0]; k=max(2,round(L/.19))
    tiled(f'Tile{i}Top',[a[0],b[0],b[1],a[1]],(0,0,1),k,2); tiled(f'Tile{i}Shoulder',[a[1],b[1],b[2],a[2]],(1,0,1),k,1); tiled(f'Tile{i}Side',[a[2],b[2],b[3],a[3]],(1,0,0),k,2,skip={(i_,j_) for i_ in range(1,k-1) for j_ in(0,1)} if i in(1,2) else()); tiled(f'Tile{i}Tuck',[a[3],b[3],b[4],a[4]],(1,0,-1),k,1)
for i,(y0,y1,x) in enumerate(((-1.16,-.44,.392),(.24,1.18,.425))): # bays cut into the hull side
    Z0,Z1=1.115,1.195; loft(f'BayLip{i}',[[(x+.012,y0-.02,1.21),(x+.012,y1+.02,1.21)],[(x+.045,y0,1.225),(x+.045,y1,1.225)]],'metal','pair',0,.008)
P=[];F=[]
for i in range(17): y=.20+i*.062; b=len(P); P+=[V(q) for q in((.405,y,1.09),(.475,y+.03,1.09),(.475,y+.03,1.20),(.405,y,1.20))]; F.append((b,b+1,b+2,b+3))
both('Fins',P,F,'metal',thick=.006)
P=[];F=[] # valve bottles in the front bay
for y in(-1.02,-.80,-.58): rings(P,F,[[V((.40+q*math.cos(a*pi/5),y+t,1.14+q*math.sin(a*pi/5))) for a in range(10)] for q,t in((.012,-.10),(.045,-.075),(.050,-.05),(.050,.05),(.045,.075),(.012,.10))])
both('Bottles',P,F,'glass',smooth=True)
for i in range(4): y=-2.17+i*.052; capsule(f'Bellows{i}',0,.98,[(y,.43,.42),(y+.022,.47,.46),(y+.044,.43,.42)],'dark',1)
# truss under the shell
zs=[(-2.0,.50),(-1.2,.46),(-.35,.46),(.5,.47),(1.4,.50),(2.3,.56),(2.95,.74)]
sweep('Longeron',[(.30,y,z) for y,z in zs],.030,'metal',8)
for i in range(6): (y0,a),(y1,b)=zs[i],zs[i+1]; m=(y0+y1)/2; sweep(f'WebA{i}',[(.30,y0,a),(.42,m,.86+.02*i)],.017,'metal',6); sweep(f'WebB{i}',[(.42,m,.86+.02*i),(.30,y1,b)],.017,'metal',6); sweep(f'Cross{i}',[(.30,y0,a),(0,m,(a+b)/2),(-.30,y0,a)],.014,'metal',5,1)
capsule('Battery',0,.70,[(-.62,.16,.08),(-.55,.20,.11),(.95,.20,.11),(1.02,.16,.08)],'dark',1)
for i in range(9): y=-.45+i*.16; capsule(f'BatFin{i}',0,.70,[(y,.225,.125),(y+.02,.225,.125)],'metal',1)
# ---- folded solar wings: three leaves a side, hinged on the ridge, shut like a beetle's back
def leaf(n,j,m):
    d=j*.040; e=.02*j; return [V((.045,-1.86+e*3,1.565-d)),V((.045,1.20-e,1.565-d)),V((.63-e,.98-e*2,1.455-d)),V((.63-e,-1.10+e*2,1.455-d)),V((.42-e,-1.70+e*3,1.500-d))]
for j in range(3):
    Q=leaf('',j,''); P=[];F=[]; up=V((.18,0,1)).normalized(); rings(P,F,[[p-up*.012 for p in inset(Q,.012)],[p-up*.010 for p in Q],[p+up*.006 for p in Q],[p+up*.010 for p in inset(Q,.008)]]); F.append(tuple(range(5))); both(f'Leaf{j}',P,F,'metal')
Q=leaf('',0,''); P=[];F=[]; zt=lambda x:1.565-(x-.045)*.188+.011
for i in range(14):
    for j in range(3):
        y0,y1=-1.80+i*.2135,-1.80+(i+1)*.2135; x0,x1=.062+j*.183,.062+(j+1)*.183; lim=lambda y,x:x<=.42+(y+1.70)*.35-.02 and x<=.42+(1.20-y)*1.2 or x<.30
        if y1>1.19 or not(lim(y0,x1) and lim(y1,x1)) or (j==2 and y1>.99): continue
        plate(P,F,[(x0,y0,zt(x0)),(x0,y1,zt(x0)),(x1,y1,zt(x1)),(x1,y0,zt(x1))],(0,0,1),.006,.003,.003)
both('Cells',P,F,'dark')
sweep('WingHinge',[(0,-1.88,1.575),(0,1.22,1.575)],.022,'metal',8,1)
for i,y in enumerate((-1.55,-.6,.35,1.0)): capsule(f'HingeKnuckle{i}',0,1.575,[(y,.042,.034),(y+.11,.042,.034)],'ceramic',1)
for i,y in enumerate((-.85,.62)): sweep(f'WingStrut{i}',[(.40,y,1.14),(.58,y+.02,1.30),(.615,y+.03,1.36)],.016,'metal',6); beam(f'WingLatch{i}',[((.625,y-.02,1.41),.012,.055),((.625,y+.08,1.41),.012,.055)],'orange')
# ---- cargo: saddle pods in the long gap, two long pods on the tail, all strapped
# straps bite the bags, so they share the capsule corner size
def pod(n,x,z,y0,y1,w,h,straps,side=2,e=.12):
    a,b=y0+e,y1-e; k=max(3,round((b-a)/.15)); R=[(a,w*.93,h*.93)]
    for i in range(k): u,v=a+(b-a)*i/k,a+(b-a)*(i+1)/k; R+=[(u+.012,w*.985,h*.985),((u+v)/2,w,h),(v-.012,w*.985,h*.985),(v,w*.93,h*.93)]
    capsule(n,x,z,R,'ceramic',side,.5); capsule(n+'ConeF',x,z,[(y0,w*.36,h*.36),(y0+e*.45,w*.74,h*.74),(a-.03,w*.95,h*.95),(a,w*.95,h*.95)],'metal',side,.5); capsule(n+'ConeR',x,z,[(b,w*.95,h*.95),(b+.03,w*.95,h*.95),(y1-e*.45,w*.74,h*.74),(y1,w*.36,h*.36)],'metal',side,.5)
    for i,y in enumerate(straps): capsule(f'{n}Strap{i}',x,z,[(y-.028,w,h),(y-.026,w+.009,h+.009),(y+.026,w+.009,h+.009),(y+.028,w,h)],'orange',side,.5); s=x+w; capsule(f'{n}Buckle{i}',s+.012,z+h*.25,[(y-.040,.013,.045),(y+.040,.013,.045)],'metal',side)
    round_y(n+'Cap',x,z,[(min(w,h)*.30,y0+.01),(min(w,h)*.30,y0-.02),(min(w,h)*.20,y0-.032)],'metal',12,side)
pod('Saddle',.70,1.13,-.80,.06,.20,.175,(-.52,-.22),e=.20); 
for i,y in enumerate((-.60,-.12)): sweep(f'Cradle{i}',[(.30,y,.56),(.55,y,.90),(.80,y,.93),(.91,y,1.06)],.018,'metal',6)
pod('TailPod',.35,1.61,1.36,2.98,.20,.185,(1.83,2.17,2.60),e=.34)
for i,y in enumerate((1.80,2.63)): beam(f'Bunk{i}',[((.35,y-.03,1.40),.24,.035),((.35,y+.03,1.40),.24,.035)],'dark')
sweep('RailTail',[(.57,1.80,1.42),(.63,1.82,1.60),(.63,2.60,1.62),(.57,2.63,1.42)],.014,'orange')
# ---- tail: radiator, foil tanks, tow eye, lamps
pane('RadFrame',[(0,3.04,1.32),(.33,3.03,1.31),(.33,3.03,1.0),(0,3.04,.98)],(0,1,0),.03,'dark')
for i in range(6): z=1.265-i*.055; loft(f'Louvre{i}',[[(.035,3.05,z),(.035,3.085,z-.028)],[(.29,3.04,z),(.29,3.075,z-.028)]],'metal','pair',0,.006)
round_y('Tank',.24,.80,[(0,2.62),(.07,2.635),(.13,2.68),(.165,2.76),(.165,2.80),(.13,2.88),(.07,2.925),(0,2.94)],'glass',16)
for i,y in enumerate((2.78,)): round_y('TankBand',.24,.80,[(.166,y-.02),(.172,y-.018),(.172,y+.018),(.166,y+.02)],'metal',16)
sweep('Bumper',[(0,3.16,.62),(.42,3.14,.62),(.52,3.02,.70),(.44,2.80,.94)],.024,'metal',8); sweep('TowEye',[(-.05,3.16,.62),(-.06,3.27,.62),(.0,3.31,.62),(.06,3.27,.62),(.05,3.16,.62)],.016,'orange',6,1)
capsule('TailLampBed',.385,1.13,[(2.94,.035,.16),(3.06,.030,.15)],'dark'); capsule('TailLamp',.385,1.13,[(3.05,.014,.125),(3.066,.012,.12)],'orange')
# ---- mast and dish, off centre
sweep('Mast',[(-.24,-1.96,1.50),(-.24,-1.90,1.72),(-.24,-1.66,2.05)],.022,'metal',8,1); sweep('MastStay',[(-.42,-1.72,1.50),(-.24,-1.78,1.90)],.010,'metal',5,1); sweep('MastStay2',[(-.08,-1.72,1.56),(-.24,-1.78,1.90)],.010,'metal',5,1)
capsule('MastHead',-.24,2.09,[(-1.80,.10,.045),(-1.77,.115,.055),(-1.62,.115,.055),(-1.56,.08,.035)],'ceramic',1); [round_y(f'Eye{i}',-.24+x,2.09,[(.036,-1.78),(.036,-1.825),(.028,-1.825),(.026,-1.81)],'glass' if i else 'metal',12,1) for i,x in enumerate((-.055,.055))]
sweep('Whip',[(-.32,-1.62,2.12),(-.33,-1.40,2.24),(-.335,-.95,2.36)],.005,'dark',4,1)
def dish(at,aim,r):
    q=V(aim).to_track_quat('Z','Y'); at=V(at); g=lambda a,e,z:at+q@V((e*math.cos(a),e*math.sin(a),z)); k=24; P=[];F=[]
    rings(P,F,[[g(i*2*pi/k,e*r,e*e*r*.34+o) for i in range(k)] for e,o in((.12,-.014),(.55,-.014),(.97,-.012),(1,0),(.97,.004),(.55,0),(.12,0))]); F.append(tuple(range(k))); obj('Dish',P,F,'ceramic',0,0,False)
    P=[];F=[]
    for i in range(8): a=i*pi/4; sweep('',[g(a,e*r,e*e*r*.34-.022) for e in(.12,.55,.94)],.007,k=4,P=P,F=F)
    for i in range(3): a=i*2*pi/3; sweep('',[g(a,.80*r,.22*r),g(a,.05*r,.80*r)],.006,k=4,P=P,F=F)
    obj('DishRibs',P,F,'metal'); P=[];F=[]; rings(P,F,[[g(i*pi/4,e*r,z*r) for i in range(8)] for e,z in((.07,.70),(.10,.78),(.10,.90),(.04,.96))]); obj('DishFeed',P,F,'orange')
    sweep('DishNeck',[g(0,0,-.01),g(0,0,-.10),(at.x,at.y+.10,at.z-.20),(at.x,at.y+.10,1.40)],.026,'metal',8,1); capsule('DishGimbal',at.x,at.z-.17,[(at.y+.03,.05,.05),(at.y+.17,.05,.05)],'dark',1)
dish((0,1.18,1.93),(.55,-.75,.75),.29)
import car_kit; _m=car_kit.mat # grey moon soil under the pictures instead of wet road
car_kit.mat=lambda n,c,r,*a:_m(n,(.085,.084,.082),.95) if n=='road_' else _m(n,c,r,*a)
if os.environ.get('COUNT'):
    dg=bpy.context.evaluated_depsgraph_get(); D={}
    for o in C.objects: m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); k=o.name.rstrip('LR').rstrip('0123456789'); D[k]=D.get(k,0)+len(m.loop_triangles)
    print('>',sorted(D.items(),key=lambda q:-q[1])[:16])
finish('farside',True,(('front34',(4.6,-6.6,1.6),73),('rear34',(4.4,6.6,2.0),66),('side',(12,0,1.0),92),('front',(0,-9.5,1.1),104),('detail',(6.5,-5.5,1.5),170)))
