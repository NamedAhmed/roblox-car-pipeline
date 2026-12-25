# Fathom. Mood: patient, heavy, barnacled. 4.7 long, 2.3 wide, 2.0 high.
# Wheelbase 2.60. Chunky block tyres, 1.14 m tall and 0.40 wide.
# Teardrop pressure hull, big glass bubble in front, long ballast tanks for shoulders, ducted propeller for a tail.
# Remembered for: a lit bubble cabin inside a bolted ring, with a work arm folded across the chin.
# Budget 35,000 triangles (medium). Materials: paint, iron, steel, glass, tyre, lamp.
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
def look(n,base,bare,r,wear,grime,metal,bump=.35):
    M[n]=mat(n,base,r,metal); worn(n,base,bare,r,wear,grime); T=M[n].node_tree
    for l in T.links:
        if l.to_socket.name=='Metallic': l.from_node.inputs[0].default_value=metal
        if l.to_socket.name=='Normal' and l.to_node.type=='BSDF_PRINCIPLED': l.from_node.inputs['Strength'].default_value=bump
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
# ---- materials
look('paint',(.40,.215,.022),(.17,.15,.13),.50,.95,.75,.05,.25)
look('iron',(.035,.040,.043),(.30,.28,.26),.50,.7,.7,.6)
look('steel',(.24,.245,.24),(.55,.54,.50),.34,.5,.7,.9)
M['tyre']=mat('tyre',(.012,.012,.012),.72); M['lamp']=mat('lamp',(1,.80,.50),.4,0,3.2)
M['glass']=mat('glass',(.86,.96,.95),.02); q=M['glass'].node_tree.nodes['Principled BSDF']; q.inputs['Transmission Weight'].default_value=1; q.inputs['IOR'].default_value=1.25
(x,y,z),rng,mul,noise,over=nodes('paint')
f=mul(rng(noise((3,3,2)),.42,.66),.55); over('Base Color',f,(.50,.36,.13))                                   # sun faded
ax=M['paint'].node_tree.nodes.new('ShaderNodeMath'); ax.operation='ABSOLUTE'; M['paint'].node_tree.links.new(x,ax.inputs[0]); wob=M['paint'].node_tree.nodes.new('ShaderNodeMath'); wob.operation='MULTIPLY_ADD'; wob.inputs[1].default_value=.05; M['paint'].node_tree.links.new(noise((7,7,7)),wob.inputs[0]); M['paint'].node_tree.links.new(z,wob.inputs[2])
f=mul(rng(wob.outputs[0],.875,.862),rng(ax.outputs[0],.80,.78),rng(y,-1.28,-1.26),rng(noise((12,12,12)),.30,.36),.96); over('Base Color',f,(.115,.026,.016)); over('Roughness',f,.72)   # red oxide belly
f=mul(rng(noise((19,19,.45)),.51,.62),rng(noise((2.6,2.6,1.6)),.42,.54),.92); over('Base Color',f,(.17,.050,.013)); over('Roughness',f,.85)  # rust runs
f=mul(rng(noise((24,24,24)),.665,.69),.95); over('Base Color',f,(.055,.022,.012)); over('Roughness',f,.9)     # rust pits
f=mul(rng(noise((34,34,1.4)),.53,.66),rng(noise((1.8,1.8,1.8)),.44,.60),.5); over('Base Color',f,(.62,.62,.56)); over('Roughness',f,.9)  # salt runs
f=mul(rng(z,.98,.66),rng(noise((9,9,3)),.46,.68),.55); over('Base Color',f,(.55,.56,.50)); over('Roughness',f,.92)   # salt tide mark
for n in('iron','steel'): (x,y,z),rng,mul,noise,over=nodes(n); f=mul(rng(noise((9,9,4)),.54,.68),.8); over('Base Color',f,(.15,.050,.018)); over('Roughness',f,.85)
# ---- hull: y, centre z, half width, half height
B=[(-1.10,1.12,.665,.665),(-.70,1.13,.735,.700),(-.2,1.14,.760,.715),(.35,1.15,.735,.690),(.95,1.16,.620,.590),(1.5,1.17,.465,.445),(1.95,1.18,.305,.295),(2.33,1.18,.180,.180),(2.48,1.18,.150,.150)]
D=math.radians
def on(y,a,out=0): z,rx,rz=spline(B,y); n=V((sin(a)/rx,0,-cos(a)/rz)).normalized(); return V((rx*sin(a),y,z-rz*cos(a)))+n*out,n
def barrel(ys,k=40): P=[on(y,i*2*pi/k,o)[0] for y,o in ys for i in range(k)]; return P,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(ys)-1) for i in range(k)]
seams=[-1.10,-.42,.42,1.20,2.40]
for i,n in enumerate(('HullFront','HullMid','HullRear','HullTail')): a,b=seams[i]+.006,seams[i+1]-.006; emit(n,[barrel([(a,-.02)]+[(a+(b-a)*j/5,0) for j in range(6)]+[(b,-.02)])],'paint')
emit('Core',[barrel([(y,-.03) for y in(-1.05,-.4,.4,1.2,2.35)],32)],'iron')
emit('HullRibs',[barrel([(y-.045,-.004),(y-.040,.030),(y+.040,.030),(y+.045,-.004)]) for y in seams[1:4]],'paint')
st=[]
for y in seams[1:4]: st+=[on(y,j*2*pi/24,.029) for j in range(24)]
emit('RibBolts',[studs(st,.017,.016,5)],'steel',ang=30)
# ---- dome in its bolted ring
dy,dz,dr=-1.10,1.12,.60
def ring(c,d,pr,k): return turned(c,d,pr,k)
emit('DomeRing',[turned((0,dy,dz),-Y,[(.665,-.02),(.735,-.015),(.750,0),(.750,.075),(.735,.088),(.655,.095),(.625,.150),(.600,.150),(.590,.0)],64)],'paint')
emit('DomeClamp',[turned((0,dy,dz),-Y,[(.720,.085),(.715,.112),(.645,.118),(.640,.09)],64)],'steel')
emit('DomeBolts',[turned((.683*sin(i*2*pi/26),dy-.112,dz+.683*cos(i*2*pi/26)),-Y,[(.031,0),(.029,.026),(.014,.030),(0,.046)],6) for i in range(26)],'steel',ang=30)
emit('Windscreen',[turned((0,dy-.13,dz),-Y,[(.605*cos(a),.605*sin(a)) for a in[i*pi/2/9 for i in range(10)]],56)],'glass')
def cage(x,a): return (x,dy-.13-math.sqrt(max(0,.632**2-x*x-(math.sqrt(.632**2-x*x)*sin(a))**2)),dz+math.sqrt(.632**2-x*x)*sin(a))
emit('DomeGuard',[pipe([cage(x,D(a)) for a in range(-90,91,15)],.013,6,0) for x in(-.30,.30)],'steel')
# ---- cabin seen through the glass
emit('Bulkhead',[turned((0,-.60,dz),-Y,[(0,0),(.56,0),(.60,.05),(.60,.60)],40)],'paint')
emit('CabinRibs',[turned((0,-.60,dz),-Y,[(.60,t),(.56,t+.01),(.56,t+.04),(.60,t+.05)],40) for t in(.12,.34)],'steel')
emit('Seat',[pipe([(x,-1.10,.78),(x,-.86,.77),(x,-.78,.92),(x,-.74,1.12),(x,-.72,1.25)],.048,7,3) for x in(-.12,-.04,.04,.12)]+[pipe([(-.08,-.73,1.36),(.08,-.73,1.36)],.055,8,2)],'tyre')
emit('Console',[pipe([(-.44,-.98,.86),(-.36,-1.22,.84),(-.15,-1.36,.82),(.15,-1.36,.82),(.36,-1.22,.84),(.44,-.98,.86)],.055,8,3),rod((0,-1.34,.60),(0,-1.36,.82),.05,10)]+[rod((s*.22,-1.20,.86),(s*.20,-1.16,1.02),.012,6) for s in(1,-1)]+[turned((s*.20,-1.16,1.0),Z,[(0,0),(.022,.01),(.026,.04),(.016,.07),(0,.075)],8) for s in(1,-1)],'steel')
emit('CabinLight',[pipe([(.545*sin(a),-1.02,dz+.545*cos(a)) for a in[D(t) for t in(-75,-50,-25,0,25,50,75)]],.022,6,2)]+[turned((x,-1.285+abs(x)*.38,.885),(0,.5,.8),[(.034,0),(0,.004)],12) for x in(-.27,-.16,-.05,.05,.16,.27)]+[turned((x,-.612,z),-Y,[(.035,0),(0,.004)],10) for x,z in((.36,1.38),(.45,1.26),(-.36,1.38),(-.45,1.26))],'lamp')
# ---- ballast tanks on saddles
tx,tz=.865,1.36
T=[(-.98,0),(-.97,.055),(-.92,.125),(-.82,.185),(-.66,.215),(-.2,.225),(.55,.225),(1.00,.200),(1.45,.140),(1.80,.070),(1.92,0)]
emit('Ballast',[turned((tx,0,tz),Y,[(r,y) for y,r in T],30)],'paint',True)
emit('BallastStraps',[turned((tx,y,tz),Y,[(.21,-.032),(.238,-.030),(.238,.030),(.21,.032)],30) for y in(-.52,.18,.86)],'iron',True)
emit('BallastFittings',[turned((tx,.50,tz+.20),Z,[(.07,0),(.07,.045),(.045,.05),(.045,.085),(.06,.09),(.06,.11),(0,.115)],16),turned((tx,-.985,tz),-Y,[(.05,-.03),(.05,.02),(.03,.025),(.03,.06),(0,.062)],12),pipe([(tx,.50,tz+.29),(tx-.06,.40,tz+.33),(tx-.24,.30,tz+.24),(.52,.26,1.60)],.022,7,4),pipe([(tx,-1.03,tz),(tx-.02,-1.13,tz-.02),(tx-.08,-1.12,tz-.17),(tx-.17,-.96,tz-.25)],.020,7,4)]+[studs([(V((tx+.236*cos(a),y,tz+.236*sin(a))),V((cos(a),0,sin(a)))) for y in(-.52,.18,.86) for a in[D(t) for t in(-20,25,70)]],.016,.014,5)],'steel',True)
emit('TankSaddles',[beam((.60,y,1.20),(.80,y,1.26),Y,.10,.07) for y in(-.52,.18,.86)],'iron',True)
# keel weights between the axles
KW=[(-.52,0),(-.50,.07),(-.40,.125),(-.2,.150),(.45,.150),(.62,.11),(.70,0)]
emit('KeelPod',[turned((.62,.08,.52),Y,[(r,y) for y,r in KW],20)],'paint',True)
emit('KeelStraps',[turned((.62,y,.52),Y,[(.14,-.025),(.163,-.022),(.163,.022),(.14,.025)],20) for y in(-.08,.42)]+[beam((.42,y,.70),(.62,y,.58),Y,.07,.05) for y in(-.08,.42)]+[beam((.60,-.42,.40),(.60,.74,.40),X,.07,.05)],'iron',True)
# ---- portholes, hatch, sail
p,n=on(-.02,D(143)); 
emit('PortRing',[turned(p-n*.03,n,[(.165,0),(.165,.055),(.150,.068),(.108,.068),(.100,.03)],26)],'steel',True); emit('PortBolts',[studs([(p+n*.036+(axes(n)[1]*cos(i*pi/5)+axes(n)[2]*sin(i*pi/5))*.130,n) for i in range(10)],.013,.012,5)],'iron',True); emit('PortGlow',[turned(p-n*.012,n,[(.104,0),(0,.004)],20)],'lamp',True)
emit('Hatch',[turned((0,.10,1.80),Z,[(.33,-.02),(.31,.05),(.300,.12),(.330,.125),(.330,.150),(.300,.158),(.20,.205),(.07,.225),(0,.226)],36)],'paint')
c=V((0,.10,2.055)); emit('HatchWheel',[rod((0,.10,2.0),c,.020,8),pipe([c+V((.125*cos(i*pi/5),.125*sin(i*pi/5),0)) for i in range(10)],.012,6,2,True)]+[rod(c,c+V((.125*cos(i*pi/2+.5),.125*sin(i*pi/2+.5),0)),.009,5) for i in range(4)]+[studs([(V((.315*cos(i*pi/6),.10+.315*sin(i*pi/6),1.949)),Z) for i in range(12)],.014,.013,5)],'steel')
emit('LiftEyes',[pipe([(0,y-.07,z-.03),(0,y-.06,z+.06),(0,y,z+.10),(0,y+.06,z+.06),(0,y+.07,z-.03)],.020,7,3) for y,z in((-.62,1.835),(.82,1.785))],'steel')
# ---- lamp bar over the dome
def dive(c,d,R): d=V(d).normalized(); c=V(c); return turned(c,d,[(0,-.17),(R*.45,-.165),(R*.62,-.13),(R*.62,-.07),(R*.95,-.03),(R,.0),(R,.05),(R*1.1,.055),(R*1.1,.075),(R*.9,.078),(R*.85,.02)],16),turned(c,d,[(R*.86,.024),(0,.03)],14)
L=[dive((x,-1.16+abs(x)*.25,1.985-abs(x)*.22),(x*.35,-1,-.16),R) for x,R in((.15,.095),(.42,.095))]+[dive((.63,-1.42,.60),(.10,-1,-.05),.075)]
emit('LampPods',[a for a,_ in L],'iron',True); emit('Lamp',[b for _,b in L],'lamp',True)
emit('LampBar',[pipe([(.60,-1.05,1.55),(.60,-1.06,1.72),(.44,-1.05,1.84),(.15,-1.10,1.90),(-.15,-1.10,1.90),(-.44,-1.05,1.84),(-.60,-1.06,1.72),(-.60,-1.05,1.55)],.024,8,4)]+[rod((s*x,-1.10+x*.1,1.89-x*.12),(s*x,-1.16+x*.25,1.985-x*.22),.020,6) for s in(1,-1) for x in(.15,.42)],'steel')
# ---- tail: four fins, duct, propeller
sy=2.48
emit('PropDuct',[turned((0,sy,1.18),Y,[(.500,-.17),(.535,-.16),(.560,-.10),(.565,.0),(.545,.12),(.515,.21),(.500,.215),(.492,.20),(.478,.06),(.470,-.05),(.480,-.14),(.500,-.17)],40)],'paint')
emit('DuctBands',[turned((0,sy,1.18),Y,[(.55,-.095),(.574,-.092),(.574,-.055),(.55,-.05)],44),turned((0,sy,1.18),Y,[(.47,.10),(.545,.115),(.550,.135),(.535,.16),(.47,.16)],44)],'iron')
FN=[]
for i in range(4):
    a=pi/4+i*pi/2; q=V((sin(a),0,cos(a))); w=V((cos(a),0,-sin(a))); P=[];g=[(.13,2.02,2.34),(.30,2.05,2.34),(.49,2.09,2.32)]
    for r_,y0,y1 in g:
        for yy,t in((y0,0),((y0*.7+y1*.3),.020),(y1,0),((y0*.7+y1*.3),-.020)): P.append(V((0,yy+.23,1.18))+q*r_+w*t)
    FN.append((P,[(j*4+k,j*4+(k+1)%4,j*4+4+(k+1)%4,j*4+4+k) for j in range(2) for k in range(4)]))
for a in(0,pi/2,-pi/2):   # tail planes ahead of the duct
    q=V((sin(a),0,cos(a))); w=V((cos(a),0,-sin(a))); P=[]
    for r_,y0,y1,t in((.20,1.22,2.06,.028),(.38,1.62,2.06,.020),(.535,1.88,2.08,.010)):
        for yy,tt in((y0,0),((y0+y1)/2,t),(y1,.004),((y0+y1)/2,-t)): P.append(V((0,yy+.28,1.18))+q*r_+w*tt)
    FN.append((P,[(j*4+k,j*4+(k+1)%4,j*4+4+(k+1)%4,j*4+4+k) for j in range(2) for k in range(4)]+[(8,9,10,11)]))
emit('Fins',FN,'paint',ang=25)
BL=[]
for i in range(5):
    a=i*2*pi/5+.2; q=V((sin(a),0,cos(a))); w=V((cos(a),0,-sin(a))); P=[]
    for r_,ch,pt in((.07,.07,62),(.17,.115,48),(.29,.150,36),(.39,.140,28),(.452,.070,24)):
        e=w*cos(D(pt))+Y*sin(D(pt)); nn=q.cross(e); o=V((0,sy+.05,1.18))+q*r_+e*(.05*(r_/.45)**2)
        for u,t in((-1,0),(-.35,.011),(.45,.007),(1,0),(.45,-.007),(-.35,-.009)): P.append(o+e*ch*u+nn*t)
    BL.append((P,[(j*6+k,j*6+(k+1)%6,j*6+6+(k+1)%6,j*6+6+k) for j in range(4) for k in range(6)]+[tuple(range(24,30))]))
emit('Propeller',BL+[turned((0,sy-.02,1.18),Y,[(.13,-.02),(.115,.02),(.112,.10),(.085,.17),(.04,.225),(0,.24)],22)],'steel',ang=50)
# ---- wheels and running gear
FA,RA=(.93,-.98,.57),(.93,1.62,.57); R,W=.57,.40
def fat(n,c):
    h=W/2; rb=.315
    emit(n+'Tyre',[turned(c,X,[(rb,-h*.70),(rb+.02,-h*.88),(.42,-h),(.49,-h*.96),(.528,-h*.78),(.540,-h*.3),(.540,h*.3),(.528,h*.78),(.49,h*.96),(.42,h),(rb+.02,h*.88),(rb,h*.70)],40)],'tyre',True,40)
    k=18; P=[];F=[]
    for i in range(k):
        for s in(1,-1):     # interlocking curved lugs that wrap onto the shoulder
            b=len(P); a0=(i+(.5 if s<0 else 0))*2*pi/k; st=[(.04,.535,.572,-.16),(.52,.535,.570,.02),(.90,.515,.553,.14),(1.03,.455,.480,.16)]
            for u,r0,r1,tw in st:
                for r_,sg in((r0,-1),(r1,-.82),(r1,.82),(r0,1)): a=a0+(tw+sg*.27)*2*pi/k; P.append(V((c[0]+s*h*u,c[1]+r_*cos(a),c[2]+r_*sin(a))))
            F+=[(b+j*4+m,b+j*4+m+1,b+j*4+m+5,b+j*4+m+4) for j in range(3) for m in range(3)]+[(b,b+1,b+2,b+3),(b+12,b+13,b+14,b+15)]
    emit(n+'Tread',[(P,F)],'tyre',True,30)
    emit(n+'Rim',[turned(c,X,[(rb+.012,h*.72),(rb+.018,h*.90),(rb-.012,h*.92),(rb-.030,h*.60),(rb-.045,h*.30),(.21,h*.22),(.17,h*.50),(.13,h*.62),(.10,h*.62)],40)],'paint',True)
    emit(n+'Hub',[turned(c,X,[(.105,h*.55),(.105,h*.80),(.085,h*.92),(.085,h*1.05),(.05,h*1.12),(0,h*1.13)],18),turned(c,X,[(rb+.006,h*.905),(rb+.004,h*.96),(rb-.030,h*.96),(rb-.034,h*.70)],40),studs([(V((c[0]+h*.945,c[1]+(rb-.014)*cos(i*pi/8),c[2]+(rb-.014)*sin(i*pi/8))),X) for i in range(16)]+[(V((c[0]+h*.61,c[1]+.140*cos(i*pi/4),c[2]+.140*sin(i*pi/4))),X) for i in range(8)],.013,.016,5)],'steel',True)
    emit(n+'Drum',[turned(c,X,[(.0,-h*.9),(.20,-h*.9),(.23,-h*.7),(.23,h*.2),(0,h*.2)],24)],'iron',True)
fat('WheelF',FA); fat('WheelR',RA)
ax=[];sp=[]
for c in(FA,RA):
    y=c[1]; ax+=[beam((.36,y-.20,.52),(.76,y-.03,.50),Y,.07,.05),beam((.36,y+.20,.52),(.76,y+.03,.50),Y,.07,.05),beam((.44,y-.12,.78),(.76,y,.70),Y,.06,.045),beam((.74,y,.46),(.74,y,.74),Y,.10,.07),rod((.20,y,.58),(.78,y,.57),.035,10)]
    a,b=V((.66,y+.10,.53)),V((.56,y+.12,.96)); q=(b-a); sp+=[pipe([a+q*(i/30)+(axes(q)[1]*cos(i*pi/2.7)+axes(q)[2]*sin(i*pi/2.7))*.052 for i in range(31)],.011,5,0),rod(a,b,.024,8)]
emit('Suspension',ax,'iron',True); emit('Springs',sp,'steel',True)
emit('SubFrame',[pipe([(.36,-1.36,.56),(.38,-1.0,.50),(.38,0,.46),(.38,1.5,.50),(.34,1.95,.66),(.20,2.18,.96)],.045,8,4),beam((.36,-.78,.50),(.36,-.78,.78),Y,.08,.06),beam((.36,1.35,.50),(.36,1.35,.80),Y,.08,.06)],'iron',True)
emit('SubFrameCross',[rod((-.38,y,z),(.38,y,z),.032,8) for y,z in((-1.34,.56),(-.55,.48),(.75,.48),(1.80,.56))]+[turned((0,-.98,.57),X,[(.05,-.24),(.11,-.14),(.15,-.05),(.15,.05),(.11,.14),(.05,.24)],18),turned((0,1.62,.57),X,[(.05,-.24),(.11,-.14),(.15,-.05),(.15,.05),(.11,.14),(.05,.24)],18)],'iron')
# mudguards hang from the tanks
for n,c,a0,a1 in(('WingF',FA,40,158),('Haunch',RA,26,142)):
    rows=[[(.93+(x-.93)*(1-.30*abs(i/4.5-1)**3),c[1]-r_*cos(D(a0+(a1-a0)*i/9)),c[2]+r_*sin(D(a0+(a1-a0)*i/9))) for i in range(10)] for x,r_ in((.67,.605),(.74,.660),(.86,.695),(1.00,.695),(1.12,.655),(1.165,.595))]
    for o in loft(n,rows,'paint','pair',0,.014): [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.9)
emit('GuardBeads',[pipe([(.93+.235*(1-.30*abs(i/4.5-1)**3),c[1]-.593*cos(D(a0+(a1-a0)*i/9)),c[2]+.593*sin(D(a0+(a1-a0)*i/9))) for i in range(10)],.013,6,0) for c,a0,a1 in((FA,40,158),(RA,26,142))]+[beam((.60,c[1]+q,1.02),(.80,c[1]+q,1.20),Y,.05,.035) for c in(FA,RA) for q in(-.12,.12)],'iron',True)
# ---- work arm folded across the chin: shoulder on the left, elbow on the right, claw tucked back under
s0,s1,s2,s3=V((.40,-1.40,.56)),V((.36,-1.66,.60)),V((-.42,-1.74,.56)),V((.10,-1.80,.375))
def joint(c,d,r,w): d=V(d).normalized(); return turned(V(c)-d*w/2,d,[(0,0),(r*.8,0),(r,.012),(r,w-.012),(r*.8,w),(r*.4,w),(r*.4,w+.012),(0,w+.012)],16)
emit('ArmBase',[turned(s0+V((0,.10,0)),-Y,[(.13,0),(.13,.06),(.10,.075),(.085,.16),(.085,.20),(0,.20)],18),beam(s0-Y*.05,s1,Z,.12,.10,.10,.08)],'iron')
emit('ArmUpper',[beam(s1,s2,Y,.085,.13,.075,.085),beam(s1.lerp(s2,.12)+Z*.055,s1.lerp(s2,.55)+Z*.045,Y,.05,.05)],'paint',bev=.008)
emit('ArmFore',[beam(s2,s3,Y,.070,.095,.055,.065)],'paint',bev=.008)
emit('ArmJoints',[joint(s1,Y,.082,.13),joint(s2,Y,.075,.125),joint(s3,(s3-s2),.050,.07),rod(s1.lerp(s2,.10)+Z*.095,s1.lerp(s2,.52)+Z*.090,.028,10),rod(s1.lerp(s2,.5)+Z*.09,s2+V((.02,0,.075)),.014,8),rod(s2.lerp(s3,.10)-Z*.072,s2.lerp(s3,.55)-Z*.062,.022,8),rod(s2.lerp(s3,.5)-Z*.064,s3-Z*.04,.011,6)],'steel')
fd=(s3-s2).normalized(); cb=s3+fd*.05; CL=[turned(cb-fd*.01,fd,[(0,0),(.055,0),(.060,.02),(.060,.05),(.035,.07),(0,.07)],14)]
for i in range(3):
    a=i*2*pi/3+.5; _,u,w=axes(fd); q=u*cos(a)+w*sin(a); g=q.cross(fd); pts=[cb+fd*.03+q*.045,cb+fd*.09+q*.098,cb+fd*.17+q*.090,cb+fd*.235+q*.022]
    CL+=[beam(pts[j],pts[j+1],g,.030-.004*j,.034-.006*j,.026-.004*j,.028-.006*j) for j in range(3)]+[turned(pts[1]-g*.022,g,[(0,0),(.022,0),(.022,.044),(0,.044)],8)]
emit('ArmClaw',CL,'steel')
emit('ArmHoses',[pipe([s0+V((-.02,.02,.10)),s1+V((-.02,-.02,.13)),s1.lerp(s2,.5)+V((0,-.055,.10)),s2+V((.06,-.07,.07)),s2+V((-.05,-.08,-.03)),s2.lerp(s3,.4)+V((0,-.055,-.03)),s3+V((0,-.04,.0))],.011,5,2),pipe([s0+V((.05,.02,.09)),s1+V((.04,.01,.12)),s1.lerp(s2,.4)+V((0,.045,.10)),s2+V((.10,.05,.08))],.011,6,3)],'tyre')
emit('ChinGuard',[pipe([(-.64,-1.12,.62),(-.62,-1.55,.42),(-.45,-1.86,.30),(0,-1.95,.28),(.45,-1.86,.30),(.62,-1.55,.42),(.64,-1.12,.62)],.030,8,4)],'iron')
emit('ChinStays',[rod((.40,-1.88,.295),(.36,-1.30,.52),.020,7)],'iron',True)
# steps, grab rails, tail lamps
emit('GrabRails',[pipe([on(-.34,D(152),.0)[0],on(-.31,D(152),.07)[0],on(.0,D(163),.075)[0],on(.30,D(152),.07)[0],on(.33,D(152),0)[0]],.012,6,3),pipe([(tx+.10,-.80,1.52),(tx+.13,-.74,1.60),(tx+.13,-.30,1.62),(tx+.11,-.24,1.56)],.012,6,3)],'steel',True)
a=dive((.74,2.10,1.00),(.12,1,0),.060); emit('TailLampPods',[a[0],rod((.40,1.72,1.10),(.72,1.98,1.00),.018,6)],'iron',True)
emit('TailLamp',[a[1]],'lamp',True)
finish('fathom')
