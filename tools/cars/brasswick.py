# Brasswick. Mood: hot, stubborn, fast. 6.4 long, 2.1 wide, 1.6 high over the stacks.
# Wheelbase 3.75. Wire wheels, front 1.08 m tall and 0.13 wide, rear 1.32 tall and 0.17 wide.
# Low red boiler that swells toward the driver, cockpit just ahead of the rear axle, knife tail.
# Remembered for: a caged brass lantern nose with the fire showing through, and long side rods turning the rear wheels.
# Budget 60,000 triangles (high). Materials: paint, brass, copper, iron, tyre, ember.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car_kit import *
sin,cos=math.sin,math.cos; X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
# ---- own shape helpers: each returns (points, faces); emit() joins them into one object
def axes(d): d=V(d).normalized(); u=(X if abs(d.x)<.8 else Z).cross(d).normalized(); return d,u,d.cross(u)
def turned(o,d,prof,k=24,a0=0): # prof (radius, distance along d)
    k=k if k<=10 else round(k*.68); d,u,w=axes(d); o=V(o); P=[o+d*t+(u*cos(a0+i*2*pi/k)+w*sin(a0+i*2*pi/k))*r for r,t in prof for i in range(k)]
    return P,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(prof)-1) for i in range(k)]
def rod(a,b,r,k=8,r2=None): a,b=V(a),V(b); L=(b-a).length; return turned(a,b-a,[(0,0),(r,0),(r2 or r,L),(0,L)],k)
def curve(pts,n=5,closed=False):
    p=[V(q) for q in pts]; N=len(p); g=(lambda i:p[i%N]) if closed else (lambda i:p[max(0,min(N-1,i))]); R=[]
    for i in range(N if closed else N-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for j in range(n): t=j/n; R.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return R if closed else R+[p[-1]]
def pipe(pts,r,k=8,n=4,closed=False,flat=1): # r number or function of 0..1; flat squashes the section vertically
    q=curve(pts,n,closed) if n else [V(p) for p in pts]; N=len(q); P=[]; u=None
    for i in range(N):
        d=(q[(i+1)%N]-q[i-1] if closed else q[min(i+1,N-1)]-q[max(i-1,0)]).normalized()
        u=(d.orthogonal() if u is None else u-d*u.dot(d)).normalized(); w=d.cross(u); R=r(i/(N-1)) if callable(r) else r
        for j in range(k): e=(u*cos(j*2*pi/k)+w*sin(j*2*pi/k))*R; e.z*=flat; P.append(q[i]+e)
    F=[(i*k+j,i*k+(j+1)%k,(i+1)%N*k+(j+1)%k,(i+1)%N*k+j) for i in range(N if closed else N-1) for j in range(k)]
    return P,F+([] if closed else [tuple(range(k)),tuple((N-1)*k+j for j in range(k))])
def beam(a,b,side,w,h,w2=None,h2=None): # square bar, w along side, h across it
    a,b=V(a),V(b); d=(b-a).normalized(); s=V(side); s=(s-d*s.dot(d)).normalized(); t=d.cross(s); w2,h2=w2 or w,h2 or h
    P=[e+s*i*W/2+t*j*H/2 for e,W,H in((a,w,h),(b,w2,h2)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; return P,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
def studs(L,r,h,k=5): # list of (position, normal): domed rivets
    P,F=[],[]
    for p,n in L: a,b=turned(p,n,[(r,-.002),(r*.62,h*.85)],k); i=len(P); P+=a; F+=[tuple(j+i for j in f) for f in b]+[tuple(range(i+k,i+2*k))]
    return P,F
def emit(n,parts,m,pair=False,ang=38,bev=0,thick=0):
    P,F=[],[]
    for p,f in parts: i=len(P); P+=[V(q) for q in p]; F+=[tuple(j+i for j in g) for g in f]
    for s,q in(('',1),) if not pair else (('L',1),('R',-1)):
        o=obj(n+s,[(p.x*q,p.y,p.z) for p in P],F,m,bev,thick,True); o.data.set_sharp_from_angle(angle=math.radians(ang))
def spline(tab,y): # smooth lookup in a table whose first column is y
    i=max(0,min(len(tab)-2,sum(r[0]<=y for r in tab)-1)); a,b=tab[i],tab[i+1]; t=max(0,min(1,(y-a[0])/(b[0]-a[0]))); q=[]
    for c in range(1,len(a)):
        m0=(b[c]-tab[max(i-1,0)][c])/(b[0]-tab[max(i-1,0)][0]); e=tab[min(i+2,len(tab)-1)]; m1=(e[c]-a[c])/(e[0]-a[0]); h=b[0]-a[0]
        q.append((2*t**3-3*t*t+1)*a[c]+(t**3-2*t*t+t)*h*m0+(3*t*t-2*t**3)*b[c]+(t**3-t*t)*h*m1)
    return q
# ---- materials
def look(n,base,bare,r,wear,grime,metal,bump=.35):
    M[n]=mat(n,base,r,metal); worn(n,base,bare,r,wear,grime); T=M[n].node_tree
    for l in T.links:
        if l.to_socket.name=='Metallic': l.from_node.inputs[0].default_value=metal
        if l.to_socket.name=='Normal' and l.to_node.type=='BSDF_PRINCIPLED': l.from_node.inputs['Strength'].default_value=bump
look('paint',(.115,.006,.008),(.26,.17,.10),.33,1,.85,.10,.15)
look('brass',(.40,.225,.065),(.90,.62,.24),.34,.6,1,.95)
look('copper',(.36,.125,.055),(.85,.38,.20),.36,.6,1,.95)
look('iron',(.045,.045,.05),(.42,.40,.38),.36,.8,.5,.85)
M['ember']=mat('ember',(1,.24,.035),.5,0,1); M['ember'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.62,.50,.33,1); M['tyre']=mat('tyre',(.011,.010,.009),.66)
def nodes(n): # small maths helper for extra stains
    T=M[n].node_tree; N,L=T.nodes,T.links; pos=N.new('ShaderNodeNewGeometry').outputs['Position']; sp=N.new('ShaderNodeSeparateXYZ'); L.new(pos,sp.inputs[0])
    def rng(x,a,b,lo=0,hi=1): q=N.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; [setattr(q.inputs[i+1],'default_value',v) for i,v in enumerate((a,b,lo,hi))]; L.new(x,q.inputs[0]); return q.outputs[0]
    def mul(*a):
        r=a[0]
        for x in a[1:]: q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(r,q.inputs[0]); L.new(x,q.inputs[1]) if hasattr(x,'node') else setattr(q.inputs[1],'default_value',x); r=q.outputs[0]
        return r
    def noise(st,sc=1): m=N.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=st; L.new(pos,m.inputs[0]); q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=7; L.new(m.outputs[0],q.inputs['Vector']); return q.outputs[0]
    def over(sock,f,c):
        s=N['Principled BSDF'].inputs[sock]; q=N.new('ShaderNodeMix'); col=sock=='Base Color'; q.data_type='RGBA' if col else 'FLOAT'; L.new(f,q.inputs[0]); a,b,o=(6,7,2) if col else (2,3,0)
        if s.links: L.new(s.links[0].from_socket,q.inputs[a])
        else: q.inputs[a].default_value=s.default_value
        q.inputs[b].default_value=(*c,1) if col else c; L.new(q.outputs[o],s)
    return sp.outputs,rng,mul,noise,over
(x,y,z),rng,mul,noise,over=nodes('paint')          # soot blown back from the stacks, oil running down
f=mul(rng(y,-2.1,-1.7),rng(y,.3,-1.3),rng(z,.80,1.05),rng(noise((5,.8,5)),.32,.62),.85); over('Base Color',f,(.012,.010,.009)); over('Roughness',f,.75)
f=mul(rng(noise((9,9,.5)),.54,.68),rng(z,1.05,.55),.75); over('Base Color',f,(.020,.010,.007)); over('Roughness',f,.22)
(x,y,z),rng,mul,noise,over=nodes('iron')           # rods and guides are kept polished
ax=M['iron'].node_tree.nodes.new('ShaderNodeMath'); ax.operation='ABSOLUTE'; M['iron'].node_tree.links.new(x,ax.inputs[0]); f=mul(rng(ax.outputs[0],.895,.905),rng(y,-.44,-.42),rng(noise((3,3,3)),.2,.5,.55,1)); over('Base Color',f,(.42,.40,.37)); over('Roughness',f,.24)
_,rng,mul,noise,over=nodes('paint'); f=mul(rng(noise((26,26,26)),.60,.625),rng(noise((2.6,2.6,2.6)),.50,.60)); over('Base Color',f,(.20,.155,.12)); over('Roughness',f,.6); f=mul(rng(noise((40,1.6,40)),.66,.69),rng(noise((3,3,3)),.5,.6),.7); over('Base Color',f,(.25,.12,.08))
for m,c in(('brass',(.085,.048,.018)),('copper',(.060,.030,.022))): _,rng,mul,noise,over=nodes(m); f=mul(rng(noise((4,4,2.2)),.44,.66),.8); over('Base Color',f,c); over('Roughness',f,.52)
(x,y,z),rng,mul,noise,over=nodes('ember'); over('Base Color',rng(y,-2.5,-2.52),(.02,.008,.004)); q=M['ember'].node_tree; e=q.nodes['Principled BSDF'].inputs['Emission Strength']; f=mul(rng(noise((11,6,11)),.40,.66,.03,1),rng(y,-2.46,-2.52)); a=q.nodes.new('ShaderNodeMix'); a.data_type='FLOAT'; q.links.new(rng(y,-2.52,-2.50),a.inputs[0]); q.links.new(mul(f,6),a.inputs[2]); q.links.new(rng(y,-2.36,-2.34,2.4,.35),a.inputs[3]); q.links.new(a.outputs[0],e)
# ---- body line: y, centre z, half width, half height
B=[(-2.66,.630,.275,.275),(-2.2,.650,.325,.325),(-1.5,.690,.375,.375),(-.6,.735,.420,.420),(.3,.768,.448,.448),(.85,.775,.455,.455),(1.3,.775,.440,.450),(1.8,.782,.375,.430),(2.35,.805,.245,.350),(2.8,.850,.125,.235),(3.05,.888,.055,.130),(3.22,.905,.004,.018)]
def on(y,a,out=0): z,rx,rz=spline(B,y); n=V((sin(a)/rx,0,-cos(a)/rz)).normalized(); return V((rx*sin(a),y,z-rz*cos(a)))+n*out,n  # a from the belly, 180 on top
def barrel(ys,out,k=40):
    P=[on(y,i*2*pi/k,o)[0] for y,o in ys for i in range(k)]; return P,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(ys)-1) for i in range(k)]
def skin(n,a,b,m,k=4): ys=[a+(b-a)*i/k for i in range(k+1)]; emit(n,[barrel([(a,-.03)]+[(y,0) for y in ys]+[(b,-.03)],0)],m)
D=math.radians
emit('Core',[barrel([(y,-.035) for y in(-2.6,-2,-1,0,.9)],0,32)],'iron')
bands=[-2.62,-2.02,-1.36,-.66,.08,.80]; names=['Smokebox','BonnetFront','Bonnet','BonnetRear','Firebox']
for i,n in enumerate(names): skin(n,bands[i]+.008,bands[i+1]-.008,'iron' if i==0 else 'copper' if i==4 else 'paint')
emit('Bands',[barrel([(y-.030,-.004),(y-.024,.015),(y+.024,.015),(y+.030,-.004)],0) for y in bands],'brass')
rv=[]
for i,y in enumerate(bands):
    for e in(-.055,.055):
        if -2.6<y+e<.8: rv+=[on(y+e,j*2*pi/30) for j in range(30)]
for a,b,c in((-1.98,-1.40,118),(-1.32,-.70,133),(-.62,.04,118)):   # lapped seams along each plate
    n=round((b-a)/.085)
    for s in(1,-1): rv+=[on(a+.03+(b-a-.06)*j/n,D(c)*s) for j in range(n+1)]
emit('Rivets',[studs(rv,.0095,.008)],'brass',ang=60)
# ---- lantern nose: curved brass ribs over the fire
def nose(t): return -2.66-.62*t,.632-.045*t*t,.285*max(0,1-t**2.1)**.62
R=[]; k=9
for i in range(22):
    a=i*2*pi/22; P=[];F=[]; q=V((sin(a),0,cos(a))); w=V((cos(a),0,-sin(a)))
    for j in range(k):
        t=j/(k-1)*.965; y,z,r=nose(t); th=.0085*(1-.45*t); c=V((0,y,z))
        for dr,e in((0,-1),(0,1),(-.055,1),(-.055,-1)): P.append(c+q*max(r+dr,.004)+w*th*e)
    for j in range(k-1): F+=[(4*j+m,4*j+(m+1)%4,4*j+4+(m+1)%4,4*j+4+m) for m in range(4)]
    R.append((P,F+[(0,1,2,3)]))
emit('NoseCage',R,'brass')
def hoop(t,w): y,z,r=nose(t); return turned((0,y,z),Y,[(r-.03,-w),(r+.007,-w),(r+.012,0),(r+.007,w),(r-.03,w),(r-.03,-w)],44)
emit('NoseHoops',[hoop(.04,.03),hoop(.50,.013),hoop(.80,.011)],'brass')
y,z,_=nose(1); emit('NoseTip',[turned((0,y-.075,z),Y,[(0,0),(.012,.003),(.026,.03),(.045,.075),(.075,.10),(.088,.125),(.070,.135),(.03,.14)],24)],'copper')
emit('Fire',[turned((0,-2.60,.625),-Y,[(.22,0),(.20,.18),(.13,.38),(.0,.50)],20)],'ember')
# ---- tub and tail with an open cockpit
cy,ch=1.35,.45; ys=[.812,.87]+[cy-ch*cos(i*pi/12) for i in range(13)]+[1.92,2.1,2.3,2.5,2.65,2.8,2.95,3.08,3.17,3.22]; rows=[]
def half(y): return .315*math.sqrt(max(0,1-((y-cy)/ch)**2))*(1 if y<cy else 1)
for y in ys: e=pi-math.asin(min(.95,half(y)/spline(B,y)[1])); rows.append([on(y,e*j/13)[0] for j in range(14)])
tub=loft('Tub',rows,'paint','mid',0,0); [setattr(p,'use_smooth',True) for p in tub.data.polygons]
rim=[]
for i in range(28): t=i*2*pi/28; yy=cy-ch*cos(t); w=.315*sin(t); r=spline(B,yy); rim.append(V((w,yy,r[0]+r[2]*math.sqrt(1-(w/r[1])**2)+.006)))
emit('Coaming',[pipe(rim,.021,8,2,True)],'tyre')
rows=[]
for y in ys[2:15]: e=pi-math.asin(min(.95,half(y)/spline(B,y)[1])); rows.append([on(y,e*j/7,-.035)[0] for j in range(8)])
loft('CockpitLiner',rows,'iron','mid',0,0)
rv=[on(y,D(a)*s,.001) for y in(.845,) for a in range(20,176,10) for s in(1,-1)]+[on(1.92+i*.06,D(58)*s) for i in range(16) for s in(1,-1)]+[on(1.97,D(a)*s) for a in range(25,165,10) for s in(1,-1)]+[on(2.5,D(a)*s) for a in range(25,165,14) for s in(1,-1)]
emit('TailRivets',[studs(rv,.009,.007)],'brass',ang=60)
emit('TailBands',[barrel([(y-.018,-.004),(y-.014,.009),(y+.014,.009),(y+.018,-.004)],0) for y in(1.93,2.62)],'brass')
emit('TailKeel',[pipe([on(y,pi,.004)[0] for y in(2.95,3.05,3.14,3.20)]+[(0,3.245,.905)]+[on(y,0,.004)[0] for y in(3.20,3.14,3.05,2.9,2.7,2.5,2.25,2.0)],.013,6,2)],'brass')
LV=[]
for i in range(7):
    y=2.08+i*.072; q=[on(y+t*.055,D(a),o)[0] for t,o in((0,.002),(1,.026),(1,-.004)) for a in(74,88,102,112)]; LV.append((q,[(r*4+j,r*4+j+1,r*4+j+5,r*4+j+4) for r in range(2) for j in range(3)]+[(0,4,8),(3,7,11)]))
emit('TailLouvres',LV,'paint',True)
emit('FillerCap',[turned(on(2.36,D(148))[0],on(2.36,D(148))[1],[(.062,-.01),(.062,.012),(.048,.016),(.048,.04),(.03,.05),(0,.052)],18)],'brass',True)
# headrest fairing, sunk into the tail
P=[];F=[];k=20;st=[(1.80,1.235,.105,.155),(1.83,1.235,.135,.185),(1.95,1.215,.140,.200),(2.2,1.165,.120,.195),(2.5,1.10,.082,.17),(2.75,1.035,.052,.115),(3.0,.955,.022,.075),(3.14,.925,.006,.02)]
for y,z,a,b in st: P+=[V((a*sin(i*2*pi/k),y,z+b*cos(i*2*pi/k))) for i in range(k)]
emit('HeadFairing',[(P,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(st)-1) for i in range(k)]+[tuple(range(k))])],'paint')
emit('SeatPads',[pipe([(x*.95,1.60,.62),(x*.9,1.645,.82),(x*.8,1.68,1.0),(x*.7,1.70,1.17-abs(x)*.9)],.036,7,3) for x in(-.21,-.14,-.07,0,.07,.14,.21)]+[pipe([(x,1.24,.60),(x,1.5,.585),(x,1.62,.60)],.040,6,2) for x in(-.21,-.14,-.07,0,.07,.14,.21)]+[turned((0,1.815,1.27),-Y,[(.10,0),(.10,.03),(.075,.055),(0,.062)],18)],'tyre')
emit('FairingTrim',[pipe([(0,y,z+b+.002) for y,z,a,b in st[1:]],.009,6,3)],'brass')
# ---- cowl, dials, steering
rows=[]
for i in range(9):
    t=i/8*1.45; y0=cy-ch*cos(t)*1.05; w=.33*sin(t); r=spline(B,y0); z=r[0]+r[2]*math.sqrt(1-(w/r[1])**2); h=.175*cos(t*.95); rows.append([(w,y0-.02,z-.01),(w*.99,y0+h*.22,z+h*.55),(w*.96,y0+h*.75,z+h)])
loft('WindCowl',rows,'brass','mid',.003,.009)
def dial(c,d,r): return turned(c,d,[(0,-.05),(r*.7,-.05),(r*.9,-.03),(r,0),(r*1.12,.004),(r*1.12,.016),(r*.95,.018),(r*.93,.006)],22),turned(c,d,[(r*.93,.007),(0,.008)],20),beam(V(c)+V(d).normalized()*.012-Z*r*.2,V(c)+V(d).normalized()*.012+V((.45*r,0,.62*r)),d,.003,.007)
L=[dial((0,1.00,1.135),(0,1,.18),.072),dial((.16,1.03,1.105),(-.1,1,.18),.052),dial((-.16,1.03,1.105),(.1,1,.18),.052),dial((.255,1.08,1.035),(-.2,1,.2),.036),dial((-.255,1.08,1.035),(.2,1,.2),.036),dial((0,1.05,.97),(0,1,.15),.055),dial((.13,1.06,.95),(0,1,.15),.04),dial((-.13,1.06,.95),(0,1,.15),.04)]
emit('Dials',[a for a,_,_ in L],'brass'); emit('DialFaces',[b for _,b,_ in L],'ember'); emit('DialHands',[c for *_,c in L],'iron')
loft('Dash',[[(0,.99,1.17),(0,1.03,.80)],[(.2,1.02,1.12),(.2,1.05,.80)],[(.33,1.07,1.02),(.32,1.09,.80)]],'copper','mid',.003,.012)
sd=V((0,1,.52)).normalized(); sc=V((0,1.27,1.12)); _,u,w=axes(sd)
emit('SteeringRim',[pipe([sc+(u*cos(i*pi/6)+w*sin(i*pi/6))*.185 for i in range(12)],.013,8,3,True)],'tyre')
emit('SteeringSpokes',[rod(sc-sd*.02,sc+(u*cos(i*pi/2+pi/4)+w*sin(i*pi/2+pi/4))*.18,.007,6) for i in range(4)]+[turned(sc-sd*.04,sd,[(0,0),(.03,0),(.034,.03),(.02,.05),(0,.055)],12),rod(sc,sc-sd*.42,.013,8)],'brass')
emit('Levers',[rod((.35,1.30,.80),(.43,1.42,1.23),.010,6),rod((.39,1.36,.80),(.45,1.50,1.17),.010,6),turned((.424,1.41,1.21),(.08,.12,.43),[(0,0),(.018,.01),(.020,.05),(.012,.09),(0,.095)],10),turned((.447,1.49,1.15),(.06,.14,.37),[(0,0),(.018,.01),(.020,.05),(.012,.09),(0,.095)],10)],'brass')
# ---- stacks: six fluted pipes, raked back and splayed, tallest in front
S1=[];S2=[]
for i,(y,h) in enumerate(((-2.36,.86),(-2.18,.72),(-2.00,.58))):
    p,n=on(y,D(155)); d=V((.17,.66,.72)).normalized(); o=p-d*.05
    S1.append(turned(o,d,[(.050,0),(.050,h*.55),(.044,h*.6),(.044,h),(.050,h+.01),(.040,h+.01),(.036,h-.10),(0,h-.10)],16))
    S2+=[turned(o,d,[(.085,.02),(.085,.075),(.062,.095),(.052,.10)],16),turned(o,d,[(.046,h*.60-.02),(.058,h*.60-.012),(.058,h*.60+.012),(.046,h*.60+.02)],16),turned(o,d,[(.046,h-.07),(.056,h-.06),(.056,h-.03),(.078,h+.03),(.070,h+.032),(.044,h-.01)],16)]
emit('Stacks',S1,'copper',True); emit('StackCrowns',S2,'brass',True)
# ---- steam dome and safety valve on the bonnet
def dome(y,s): z,_,rz=spline(B,y); return turned((0,y,z+rz-.03),Z,[(.17*s,0),(.17*s,.035),(.135*s,.055),(.125*s,.12*s),(.105*s,.185*s),(.06*s,.225*s),(0,.24*s)],28)
emit('Dome',[dome(-.95,1),dome(.40,.62)],'brass'); z=spline(B,.40)[0]+.448
emit('Whistle',[rod((0,.40,z+.10),(0,.40,z+.17),.010,8),turned((0,.40,z+.16),Z,[(0,0),(.024,0),(.024,.014),(.015,.018),(.022,.026),(.022,.085),(.012,.10),(0,.115)],12),rod((0,.40,z+.13),(0,.95,z+.045),.0035,5)],'copper')
# ---- pipes
def lay(a,ys,out): return [on(y,D(a),out)[0] for y in ys]
CP=[]
for i,a in enumerate((104,96,88)): CP.append(pipe(lay(a,(-1.95+.10*i,-1.9+.10*i,-1.6,-1.2,-.8,-.4,0,.4+.08*i),.034)+[on(.55+.08*i,D(a-6),.03)[0],on(.62+.08*i,D(a-20),-.03)[0]],.0125,6,2))
CP.append(pipe([(.10,-.95,1.245),(.24,-.95,1.26),(.42,-.94,1.20),(.60,-.90,1.10),(.74,-.84,1.02),(.80,-.80,.93)],.040,12,5))
CP.append(pipe([(.93,-.36,.55),(.92,-.22,.40),(.82,-.02,.335),(.62,.22,.33),(.53,.6,.33),(.50,1.3,.34),(.46,2.0,.37),(.40,2.5,.42),(.36,2.86,.45)],.046,12,5))
CP.append(pipe([on(-.05,D(60),.0)[0],(.55,-.02,.52),(.60,-.18,.50),(.70,-.35,.60),(.82,-.45,.70)],.022,8,4))
emit('CopperPipes',CP,'copper',True)
fit=[]
for y in(-1.45,-.75,-.25,.22): fit.append(beam(on(y,D(83),.036)[0],on(y,D(109),.036)[0],Y,.030,.036))
for p,d in(((.42,-.94,1.20),(1,.1,-.4)),((.80,-.80,.955),(0,0,-1)),((.62,.22,.33),(-.4,1,0)),((.50,1.3,.34),(-.05,1,0)),((.36,2.85,.45),(-.1,1,.1))): fit.append(turned(V(p)-V(d).normalized()*.02,d,[(.03,0),(.064,0),(.064,.016),(.055,.018),(.055,.022),(.064,.024),(.064,.04),(.03,.04)],14))
emit('PipeFittings',fit,'brass',True)
# side gauge and hand valves on the boiler
p,n=on(-.40,D(112)); g=dial(p+n*.075,n,.062); emit('SideDial',[g[0],rod(p,p+n*.05,.014)],'brass',True); emit('SideDialFace',[g[1]],'ember',True); emit('SideDialHand',[g[2]],'iron',True)
W=[]
for y,a in((-1.66,128),(.30,118)):
    p,n=on(y,D(a)); _,u,w=axes(n); c=p+n*.10; W+=[rod(p,c+n*.02,.010),pipe([c+(u*cos(i*pi/4)+w*sin(i*pi/4))*.055 for i in range(8)],.008,6,2,True)]+[rod(c,c+(u*cos(i*2*pi/3)+w*sin(i*2*pi/3))*.055,.005,5) for i in range(3)]
emit('HandValves',W,'brass',True)
# ---- frame, springs, axles
FA,RA=(.80,-2.02,.54),(.80,1.73,.66)
emit('Frame',[beam((.40,-2.30,.36),(.42,-1.2,.34),X,.045,.10),beam((.42,-1.2,.34),(.44,1.05,.34),X,.045,.12),beam((.44,1.05,.34),(.43,1.55,.42),X,.045,.12,.045,.10),beam((.43,1.55,.42),(.33,2.55,.56),X,.045,.10,.04,.06),pipe([(.40,-2.28,.36),(.40,-2.48,.35),(.40,-2.62,.30),(.40,-2.68,.25)],lambda t:.042-.015*t,7,3)],'iron',True)
emit('CrossTubes',[rod((-.40,-2.62,.29),(.40,-2.62,.29),.020,10),rod((-.44,-.2,.34),(.44,-.2,.34),.028,10),rod((-.44,.9,.34),(.44,.9,.34),.028,10)]+[beam((0,-1.7,.29),(0,1.0,.27),X,.42,.03)],'iron')
def leaf(c,L,x,n,sag): return [pipe([(x,c[1]-L*f,c[2]+sag*(f*f)-i*.013),(x,c[1]-L*f*.5,c[2]+sag*f*f*.25-i*.013),(x,c[1],c[2]-i*.013),(x,c[1]+L*f*.5,c[2]+sag*f*f*.25-i*.013),(x,c[1]+L*f,c[2]+sag*(f*f)-i*.013)],.030,4,3,flat=.18) for i in range(n) for f in [1-i*.16]]
emit('SpringF',leaf((0,-2.02,.375),.50,.50,5,.0)+[beam((.50,-2.02,.27),(.50,-2.02,.40),X,.075,.06),beam((.40,-1.53,.36),(.52,-1.53,.37),Y,.05,.05),beam((.40,-2.50,.345),(.52,-2.50,.37),Y,.05,.05)],'iron',True)
emit('SpringR',leaf((0,1.73,.60),.52,.565,5,-.10)+[beam((.565,1.73,.52),(.565,1.73,.70),X,.075,.07),beam((.42,1.22,.45),(.60,1.22,.50),Y,.05,.05),beam((.38,2.24,.50),(.60,2.24,.50),Y,.05,.05)],'iron',True)
emit('AxleF',[pipe([(-.74,-2.02,.54),(-.64,-2.02,.52),(-.52,-2.02,.34),(-.36,-2.02,.265),(.36,-2.02,.265),(.52,-2.02,.34),(.64,-2.02,.52),(.74,-2.02,.54)],.030,8,3),rod((-.64,-1.86,.42),(.64,-1.86,.42),.013,8)],'iron')
emit('SteerArm',[rod((.66,-2.02,.50),(.64,-1.86,.42),.015),rod((.66,-1.88,.46),(.50,-.95,.50),.013),turned((.68,-2.02,.44),Z,[(.0,0),(.034,0),(.034,.2),(0,.2)],12)],'iron',True)
emit('AxleR',[rod((-.76,1.73,.66),(.76,1.73,.66),.050,16),turned((-.12,1.73,.66),X,[(.05,-.12),(.12,-.05),(.165,.05),(.165,.19),(.12,.29),(.05,.36)],24)],'iron')
emit('Drum',[turned((.52,1.73,.66),X,[(.05,.055)]+[q for i in range(4) for q in((.215,.055+i*.022),(.235,.060+i*.022),(.235,.068+i*.022),(.215,.073+i*.022))]+[(.05,.165)],36)],'copper',True)
emit('Damper',[turned((.47,-2.02,.60),X,[(0,0),(.062,0),(.062,.03),(.05,.04),(.05,.055),(.018,.06),(0,.075)],18),beam((.52,-2.02,.60),(.52,-1.78,.50),X,.012,.03),beam((.52,-1.78,.50),(.52,-2.0,.385),X,.012,.03),turned((.40,1.28,.76),X,[(0,0),(.07,0),(.07,.035),(.055,.045),(.055,.06),(.018,.065),(0,.08)],18)],'brass',True)
# ---- wheels
def wire(n,c,R,W,sp):
    h=W/2; rb=R-W*1.02; ty=[(rb,-h*.62),(rb+.02,-h*.86),(R-h*1.0,-h),(R-h*.42,-h*.90),(R-.010,-h*.62)]
    for x in(-.38,0,.38): ty+=[(R-.002,h*(x-.13)),(R-.002,h*(x+.13)),(R-.012,h*(x+.15)),(R-.012,h*(x+.22))]
    ty+=[(R-.010,h*.62),(R-h*.42,h*.90),(R-h*1.0,h),(rb+.02,h*.86),(rb,h*.62)]
    emit(n+'Tyre',[turned(c,X,ty,64)],'tyre',True,30)
    emit(n+'Rim',[turned(c,X,[(rb+.016,h*.70),(rb+.020,h*.82),(rb+.004,h*.84),(rb-.010,h*.62),(rb-.032,h*.30),(rb-.036,0),(rb-.032,-h*.30),(rb-.010,-h*.62),(rb+.004,-h*.84),(rb+.020,-h*.82),(rb+.016,-h*.7),(rb+.016,h*.70)],58)],'brass',True)
    L=[]; hr=.060; C0=V(c)
    for i in range(sp):
        for s in(1,-1): # outer and inner cones, crossed pairs
            a=(i+.25*(s<0))*2*pi/sp; b=a+(.42 if i%2 else -.42); L.append(rodtri(C0+V((h*(1.25 if s>0 else -.95),hr*cos(b),hr*sin(b))),C0+V((s*h*.12,(rb-.030)*cos(a),(rb-.030)*sin(a))),.0042))
    emit(n+'Spokes',L,'iron',True,80)
    emit(n+'Hub',[turned(c,X,[(.03,-h*1.1),(.072,-h*1.1),(.072,-h*.85),(.045,-h*.6),(.045,h*.9),(.070,h*1.12),(.070,h*1.38),(.044,h*1.45),(.044,h*1.75),(0,h*1.8)],24)],'brass',True)
def rodtri(a,b,r): r*=1.15; P,F=turned(a,b-a,[(r,0),(r,(b-a).length)],3); return P,F
wire('WheelF',FA,.54,.135,28); wire('WheelR',RA,.66,.175,34)
emit('Knock',[beam((.905,-2.02-.10,.54),(.905,-2.02+.10,.54),X,.018,.030)],'brass',True)
# ---- engine: cylinder, crosshead, rods. Left and right cranks are a quarter turn apart
cx=.945; ez=.66; r0=.23; Lr=1.62
E1=turned((cx,-1.12,ez),Y,[(.0,-.05),(.055,-.05),(.065,-.02),(.10,-.012),(.158,0),(.158,.035),(.128,.040),(.128,.20),(.128,.62),(.158,.625),(.158,.66),(.10,.672),(.06,.70),(.045,.76),(.0,.76)],32)
emit('CylinderBands',[turned((cx,-1.12,ez),Y,[(.12,t-.014),(.137,t-.014),(.137,t+.014),(.12,t+.014)],32) for t in(.10,.33,.56)]+[studs([(V((cx+.138*cos(i*pi/6),y,ez+.138*sin(i*pi/6))),V((0,s,0))) for i in range(12) for y,s in((-1.12,-1),(-.46,1))],.012,.013)],'brass',True)
emit('Cylinder',[E1],'iron',True)
emit('CylinderJacket',[turned((cx,-1.12,ez),Y,[(.131,.045),(.133,.05),(.133,.61),(.131,.615)],32)],'paint',True)
emit('ValveChest',[turned((.83,-1.00,.875),Y,[(0,-.04),(.035,-.03),(.075,0),(.075,.03),(.062,.035),(.062,.40),(.075,.405),(.075,.435),(.035,.46),(.02,.50),(0,.50)],22),beam((.83,-.92,.80),(.83,-.68,.80),X,.13,.09,.13,.09)],'iron',True)
emit('CylinderMount',[beam((.42,-1.0,.40),(.84,-1.0,.60),Y,.05,.08),beam((.42,-.55,.40),(.84,-.55,.60),Y,.05,.08),beam((.40,-.95,.66),(.80,-.95,.78),Y,.04,.05),beam((.42,.36,.40),(.93,.36,.525),Y,.05,.07)],'iron',True,bev=0)
emit('SlideBars',[beam((cx,-.42,ez+q),(cx,.42,ez+q),X,.060,.028) for q in(.105,-.105)]+[beam((cx,.40,ez-.13),(cx,.40,ez+.13),X,.075,.03),beam((cx-.06,.40,ez),(cx-.40,.40,ez-.12),Y,.04,.05)],'iron',True,bev=0)
for s,ph in((1,D(215)),(-1,D(305))):
    n='L' if s>0 else 'R'; m=lambda parts:[([V((p[0]*s,p[1],p[2])) for p in P],F) for P,F in parts]
    pin=V((cx,RA[1]+r0*cos(ph),RA[2]+r0*sin(ph))); dz=pin.z-ez; cr=V((cx,pin.y-math.sqrt(Lr*Lr-dz*dz),ez)); d=(pin-cr).normalized(); up=X.cross(d)
    emit('PistonRod'+n,m([rod((cx,-.40,ez),cr,.022,12),turned(cr-Y*.13,Y,[(.02,0),(.036,.01),(.036,.05),(.02,.06)],12)]),'brass')
    emit('Crosshead'+n,m([beam(cr+Z*.062-Y*.09,cr+Z*.062+Y*.09,X,.085,.050),beam(cr-Z*.062-Y*.09,cr-Z*.062+Y*.09,X,.085,.050),beam(cr-Y*.06,cr+Y*.05,X,.07,.14)]),'iron',bev=0)
    a,b=cr+d*.05,pin-d*.07
    emit('MainRod'+n,m([beam(a,b,X,.014,.080,.014,.118),beam(a+up*.036,b+up*.056,X,.046,.017),beam(a-up*.036,b-up*.056,X,.046,.017),turned(pin-X*.028,X,[(.03,0),(.096,0),(.102,.006),(.102,.05),(.096,.056),(.03,.056)],24),turned(cr-X*.05,X,[(.0,0),(.045,0),(.048,.006),(.048,.094),(.045,.10),(0,.10)],18)]),'iron')
    emit('RodBrasses'+n,m([turned(pin-X*.034,X,[(.02,0),(.046,0),(.046,.070),(.036,.082),(0,.084)],18),turned(pin+up*.085,up,[(.016,0),(.020,.004),(.020,.035),(.008,.05),(0,.05)],10),turned(cr+X*.045,X,[(.03,0),(.03,.014),(.0,.02)],12)]),'brass')
    hub=V((cx-.052,RA[1],RA[2])); q=V((0,cos(ph),sin(ph)))
    emit('Crank'+n,m([beam(hub-q*.05,hub+q*(r0+.03),X,.034,.19,.034,.12),turned(hub-X*.017,X,[(0,0),(.095,0),(.095,.034),(.05,.046),(0,.048)],24),turned(hub+q*r0-X*.017,X,[(0,0),(.055,0),(.055,.034),(.024,.036),(.024,.09),(0,.09)],18)]),'iron',bev=0)
    # valve gear: return crank, eccentric rod, rocking link, valve stem
    rc=pin+X*.055; ec=rc+(V((cx,RA[1],RA[2]))-pin).normalized()*.17+q.cross(X)*.05; ec.x=rc.x; lk=V((cx+.055,.30,.93)); st=V((.83,.05,.90))
    emit('ValveGear'+n,m([beam(rc,ec,X,.016,.04),turned(ec-X*.02,X,[(0,0),(.036,0),(.036,.034),(0,.036)],16),beam(ec,lk-Z*.13,X,.014,.030),turned(lk-Z*.13-X*.02,X,[(0,0),(.028,0),(.028,.034),(0,.036)],14),pipe([lk-Z*.15,lk-Y*.03,lk+Z*.12],.016,6,4),rod(lk+Z*.02,st,.011,8),rod(st,(.83,-.52,.885),.013,8)]),'iron')
    emit('LinkPost'+n,m([beam((.42,.36,.40),(.50,.34,.93),X,.03,.06),rod((.46,.31,.93),lk-X*.0,.018,10)]),'iron')
# ---- fishtails, lamps
emit('Fishtail',[([V((.36+x*w-.012*t,2.86+t*.30,.45+t*.035+z*h)) for t,w,h in((0,.046,.046),(.5,.040,.085),(1,.030,.135)) for x,z in[(cos(i*pi/8),sin(i*pi/8)) for i in range(16)]],[(j*16+i,j*16+(i+1)%16,(j+1)*16+(i+1)%16,(j+1)*16+i) for j in range(2) for i in range(16)])],'copper',True,thick=.006)
lc=V((.52,-2.46,.70)); ld=V((.02,-1,-.03))
emit('LampBody',[turned(lc,-ld,[(.105,-.055),(.112,-.055),(.112,-.02),(.100,-.015),(.098,.03),(.075,.09),(.04,.125),(.02,.13),(0,.135)],28),turned(lc,-ld,[(.105,-.055),(.09,-.01),(.05,.015),(0,.018)],28),turned(lc+V((0,.02,.095)),Z,[(.03,0),(.03,.03),(.042,.035),(.042,.045),(0,.06)],12)]+[beam(lc+ld*.052+V((x,0,-.104)),lc+ld*.052+V((x,0,.104)),X,.006,.008) for x in(0,)],'brass',True)
emit('Lamp',[turned(lc-ld*.0,-ld,[(0,-.040),(.03,-.036),(.055,-.012),(.055,.0)],18)],'ember',True)
emit('LampStalk',[pipe([(.50,-2.42,.62),(.47,-2.40,.52),(.41,-2.36,.40)],.018,8,4),beam((.50,-2.42,.64),(.50,-2.42,.585),X,.05,.05)],'iron',True)
p,n=on(2.55,D(95)); emit('TailLampBody',[turned((.20,2.78,.86),Y,[(0,-.10),(.03,-.08),(.045,-.02),(.045,.02),(.036,.022),(.034,.0)],16),rod((.08,2.70,.86),(.20,2.72,.86),.012)],'brass',True); emit('TailLamp',[turned((.20,2.78,.86),Y,[(.034,.004),(.02,.014),(0,.018)],14)],'ember',True)
finish('brasswick')
