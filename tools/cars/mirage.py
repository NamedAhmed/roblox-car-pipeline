# MIRAGE. Mood: low, folded, golden hour. 4.5 x 1.94 x 1.04 m.
# Wheelbase 2.50. Tyres 0.62 m front, 0.69 m rear.
# Remember it by: two painted shells split by one dark groove round the whole car, with a black louvred spine between flying sails.
# Outline: one blade from nose to roof, hard shoulder crease, cut tail. Medium effort, 20,000 to 35,000 triangles.
# Clean clear coated burnt orange metallic, no wear.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from car_kit import *
import numpy as np
from mathutils import noise as NZ
# ---- own helpers: smooth curves, four sided patches laid on one shared body surface, so neighbouring panels always line up
def I(*p): # smooth curve through (y, value) points, no overshoot
    X=[a for a,b in p]; Y=[b for a,b in p]; n=len(p); d=[(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(n-1)]
    m=[d[0]]+[0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[d[-1]]
    def f(x):
        x=min(max(x,X[0]),X[-1]); i=0
        while i<n-2 and x>X[i+1]: i+=1
        h=X[i+1]-X[i]; t=(x-X[i])/h; return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*m[i]+(3*t*t-2*t**3)*Y[i+1]+(t**3-t*t)*h*m[i+1]
    return f
def sm(t): t=min(max(t,0),1); return t*t*(3-2*t)
lin=lambda a,b,n:[a+(b-a)*i/(n-1) for i in range(n)]
def seg(a,b,n): return [tuple(x+(y-x)*i/(n-1) for x,y in zip(a,b)) for i in range(n)]
def coons(A,B,L=None,R=None,nv=6): # A,B: edges with equal counts. L joins A[0] to B[0], R joins A[-1] to B[-1]
    nv=len(L or R or [0]*nv); A,B=np.array(A,float),np.array(B,float); L=np.array(L if L else seg(A[0],B[0],nv),float); R=np.array(R if R else seg(A[-1],B[-1],nv),float); nu,nv=len(A),len(L)
    u=np.linspace(0,1,nu)[:,None,None]; v=np.linspace(0,1,nv)[None,:,None]
    return (1-v)*A[:,None]+v*B[:,None]+(1-u)*L[None]+u*R[None]-((1-u)*(1-v)*A[0]+u*(1-v)*A[-1]+(1-u)*v*B[0]+u*v*B[-1])
def on(g,f): return [[f(*p) for p in r] for r in g]
def panel(n,grids,m='paint',mode='pair',thick=.02,bev=.004,dent=0,ref=None,seed=0,segs=None,full=False,ang=.5):
    P=[];F=[]
    for g in grids:
        g=[[V(p) for p in r] for r in g]; nu,nv=len(g),len(g[0]); b=len(P); c=sum((p for r in g for p in r),V())/(nu*nv); o=V(ref) if ref else V((0,c.y,.35)); s=V()
        for i in range(nu-1):
            for j in range(nv-1): s+=(g[i+1][j+1]-g[i][j]).cross(g[i][j+1]-g[i+1][j])
        k=s.dot(c-o)>0; P+=[p for r in g for p in r]
        for i in range(nu-1):
            for j in range(nv-1): q=(b+i*nv+j,b+(i+1)*nv+j,b+(i+1)*nv+j+1,b+i*nv+j+1); F.append(q if k else q[::-1])
    def make(n,P,F,sd):
        if dent: P=[p+V((NZ.noise(p*2.3+V((sd,0,0))),.3*NZ.noise(p*2+V((0,sd,0))),NZ.noise(p*2.7+V((0,0,sd)))))*dent+V((1 if p.x>0 else -1,0,.4))*(-dent*1.6*max(0,NZ.noise(p*4.1+V((sd,sd,0)))-.25)) for p in P]
        d=bpy.data.meshes.new(n); d.from_pydata([tuple(p) for p in P],[],F); d.materials.append(M[m]); o=bpy.data.objects.new(n,d); C.objects.link(o)
        import bmesh; q=bmesh.new(); q.from_mesh(d); bmesh.ops.remove_doubles(q,verts=q.verts,dist=4e-4); q.to_mesh(d); q.free(); [setattr(p,'use_smooth',True) for p in d.polygons]
        if thick: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=thick; s.offset=-1; s.use_rim_only=not full; s.use_even_offset=False
        if bev: s=o.modifiers.new('b','BEVEL'); s.width=bev; s.segments=segs or (2 if m in('paint','door') else 1); s.limit_method='ANGLE'; s.angle_limit=ang; s.harden_normals=True
        return o
    Q=[flip(p) for p in P]; Q=[V(p) for p in Q]; G=[f[::-1] for f in F]
    if mode=='mid': return make(n,P+Q,F+[tuple(i+len(P) for i in f) for f in G],seed)
    if mode=='one': return make(n,P,F,seed)
    return make(n+'L',P,F,seed),make(n+'R',Q,G,seed+7.3)
def round_(n,x,z,rings,m,k=32,bev=0,both=True): # turned part along the car, rings (radius, y)
    P=[(x+r*math.cos(i*2*pi/k),y,z+r*math.sin(i*2*pi/k)) for r,y in rings for i in range(k)]; F=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(rings)-1) for i in range(k)]
    obj(n+('L' if both else ''),P,F,m,bev,0,True)
    if both: obj(n+'R',[flip(p) for p in P],F,m,bev,0,True)
def arc(c,R,a0,a1,n,e=2): # wheel arch from the front (0 degrees) over the top to the back (180), as (y,z)
    o=[]
    for i in range(n): a=math.radians(a0+(a1-a0)*i/(n-1)); s,k=math.sin(a),math.cos(a); o.append((c[1]-R*math.copysign(abs(k)**(2/e),k),c[2]+R*math.copysign(abs(s)**(2/e),s)))
    return o
def pipe(n,pts,r,m='metal',k=10,both=True,x=None): # bent tube through points
    p=[V(q) for q in pts]; P=[];F=[]; u=None
    for i,q in enumerate(p):
        d=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized(); u=d.orthogonal().normalized() if u is None else (u-d*u.dot(d)).normalized(); w=d.cross(u); P+=[q+(u*math.cos(j*2*pi/k)+w*math.sin(j*2*pi/k))*r for j in range(k)]
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(p)-1) for j in range(k)]+[tuple(range(k))[::-1],tuple(range(len(P)-k,len(P)))]
    obj(n+('L' if both else ''),P,F,m,0,0,True)
    if both: obj(n+'R',[flip(q) for q in P],F,m,0,0,True)
M['paint']=mat('paint',(.40,.074,.004),.26,.62); b_=M['paint'].node_tree.nodes['Principled BSDF']; b_.inputs['Coat Weight'].default_value=1; b_.inputs['Coat Roughness'].default_value=.03
M['dark']=mat('dark',(.016,.016,.018),.55); M['metal']=mat('metal',(.52,.50,.47),.22,1); M['tail']=mat('tail',(.60,.004,.003),.15,0,.45); M['lamp']=mat('lamp',(1,.86,.62),.2,0,2.2)
# ---- body surface. Everything painted lies on these curves
YN=-2.34
zs=I((YN,.366),(-2.0,.502),(-1.66,.619),(-1.32,.705),(-.7,.775),(.4,.824),(1.2,.850),(2.1,.862)); xs=I((YN,.68),(-1.9,.785),(-1.32,.842),(-.4,.822),(.4,.842),(1.2,.888),(1.7,.870),(2.1,.80))
zb=I((YN,.288),(-1.32,.430),(0,.470),(1.2,.520),(2.1,.545)); zl=I((YN,.150),(-1.6,.140),(1.2,.15),(1.62,.21),(2.1,.345)); zc=I((YN,.372),(-2.0,.490),(-1.32,.678),(-.8,.780),(.5,.845),(1.5,.868),(2.1,.872)); XB=.065
FW,RW=(.785,-1.32,.31),(.775,1.18,.345); RF,RR=.352,.395; G=.007
def D(x,y,z): return (x,y+.34*x*x*sm((-1.66-y)/.60)-.12*x*x*sm((y-1.5)/.6),z)
def up(y,z): t=min(max((zs(y)-z)/(zs(y)-zb(y)),0),1); return D(xs(y)+XB*math.sin(t*pi/2),y,z)
def lo(y,z): t=min(max((zb(y)-z)/(zb(y)-zl(y)),0),1); return D(xs(y)+XB-.095*t**1.7,y,z)
def g(x,y): return zc(y)+(zs(y)-zc(y))*min(x/xs(y),1.)**2.2
def top(x,y): return D(x,y,g(x,y))
def strip(ys,xi,n=4): return [[top(a+(xs(y)-a)*j/(n-1),y) for j in range(n)] for y in ys for a in [xi(y)]]
def archline(c,R,y0,y1,n0,na,n1,e): # panel lower edge: along the waist, over the wheel, along the waist
    A=arc(c,R,0,180,181,e); A=[p for p in A if p[1]>zb(p[0])+G]; a=[A[round(i*(len(A)-1)/(na-1))] for i in range(na)]
    return [(y,zb(y)+G) for y in lin(y0,a[0][0],n0)[:-1]]+a+[(y,zb(y)+G) for y in lin(a[-1][0],y1,n1)[1:]],A
def upper(A,y0,y1,L=None,R=None,nv=7):
    ys=lin(y0,y1,len(A)); return on(coons(A,[(y,zs(y)) for y in ys],nv=nv,L=L,R=R),up),ys
# nose: top, front face and corner in one piece
ys=lin(YN,-2.03,5); X=[i/12 for i in range(13)]
panel('Nose',[[[top(s*xs(y),y) for s in X] for y in ys],[[D(s*xs(YN),YN,z+(1-s**2.2)*(zc(YN)-zs(YN))*k) for s in X] for z,k in ((.366,1),(.338,.6),(.316,.3),(.295,0))],on(coons([(y,zb(y)+G) for y in ys],[(y,zs(y)) for y in ys],nv=6),up)][:2]+[[[ (lambda p:(p[0]-XB*math.sin(min(max((zs(y)-z)/(zs(y)-zb(y)),0),1)*pi/2)*(1-sm((y-YN)/.22)),p[1],p[2]))(up(y,z)) for z in lin(zs(y),zb(y)+G,4)] for y in ys]],mode='mid',bev=.006,ref=(0,-1.4,.3))
yb=lambda x:-.86+.42*x*x; xb=lambda y:.625+.02*(y+1.9)
E1=[top(x,-2.015) for x in lin(0,xb(-1.9),11)]; n=20
panel('Bonnet',[[[top(xb(yy)*s,yy) for s in lin(0,1,11) for yy in [-2.015+(yb(s*.64)-.035+1.915)*t]] for t in lin(0,1,n)]],mode='mid')
A,_=archline(FW,RF,-2.015,-.665,3,22,5,2.15); a,ys=upper(A,-2.015,-.665); panel('WingF',[a,strip(ys,lambda y:xb(y)+.012 if y<-.72 else .66+.09*sm((y+.8)/.13))],bev=.006)
bx=lambda y:.765-.0*y
a,ys=upper([(y,zb(y)+G) for y in lin(-.65,.40,12)],-.65,.47); panel('Door',[a,strip(ys,bx)],bev=.006)
A,_=archline(RW,RR,.475,1.80,3,24,4,2.2); a,ys=upper(A,.545,1.80)
a=[[ (p[0]+.028*(1-sm((y-.5)/.55))*sm((zs(y)-p[2])/.12),p[1],p[2]) for p in r] for r,y in zip(a,ys)]; panel('Haunch',[a,strip(ys,bx)],bev=.006)
for i in range(4): z=.565+i*.055; panel(f'IntakeFin{i}',[[(.80,.38,z),(.80,.55,z+.01)],[(.875,.39,z-.012),(.885,.52,z-.002)]] and [[[(.78,.38,z),(.78,.58,z+.01)],[(.872,.40,z-.012),(.880,.53,z-.002)]]],'dark',thick=.012,bev=.002,full=True)
# tail
ys=lin(1.815,2.1,6); cut=lambda y,z:up(y,z)
panel('Boot',[[[top(s*xs(y),y) for s in X] for y in ys],[[up(y,z) for z in lin(zs(y),zb(y)+G,7)] for y in ys],[[(lambda q:(q[0]*s,q[1]+.12*q[0]**2*(1-s*s),q[2]+(1-s**2.2)*.010))(up(2.1,z)) for s in X] for z in (.875,.855,.838)]],mode='mid',bev=.007,ref=(0,1.5,.4))
R_=lambda x,z,d=0:(x,2.1-.12*x*x-d,z)
panel('TailFrame',[[[R_(up(2.1,z)[0]-d,z,.0) for z in (.838,.72,.62,.553)] for d in (.075,.04,.006)]],'paint',thick=.03)
panel('TailPanel',[[[R_(x,z,.035) for z in lin(.845,.535,3)] for x in lin(0,.84,9)]],'dark','mid',thick=0,bev=0)
for i,x in enumerate((.47,.675)):
    y=2.1-.12*x*x; round_(f'TailRing{i}',x,.695,[(.098,y-.04),(.098,y+.012),(.090,y+.016),(.083,y+.010),(.080,y-.02)],'metal',28); round_(f'TailLamp{i}',x,.695,[(.081,y-.012),(.07,y-.003),(.045,y+.004),(.040,y+.0),(.032,y+.006),(0,y+.010)],'tail',28)
for i in range(5): z=.585+i*.055; panel(f'TailBar{i}',[[[R_(x,z,.034),R_(x,z,.012),R_(x,z-.018,.012),R_(x,z-.018,.034)] for x in lin(0,.35,4)]],'dark','mid',thick=0,bev=0,ref=(0,1.9,z-.009))
# ---- lower shell, under one dark waist groove
def side(c,R,top_,bot,front,e,n=8): # arch edge between z bot and top_
    A=[p for p in arc(c,R,-60,240,601,e) if (p[0]<c[1])==front]; return [min(A,key=lambda p:abs(p[1]-z)) for z in lin(bot,top_,n)]
Rf=side(FW,RF,zb(-1.68)-G,zl(-1.68),True,2.15); q0,q1=Rf[0][0],Rf[-1][0]
def lof(y,z): p=lo(y,z); k=1-sm((y-YN)/.22); return (p[0]-k*(p[0]-xs(YN)+.05*((zb(y)-z)/(zb(y)-zl(y)))),p[1],p[2])
c0=xs(YN); fz=lin(zl(YN),zb(YN)-G,8); cor=[lof(YN,z) for z in fz]
f1=[[(p[0]*s,YN+.34*(p[0]*s)**2,p[2]) for p in cor] for s in lin(.78,1,4)]
panel('BumperF',[on(coons([(y,zl(y)) for y in lin(YN,q0,9)],[(y,zb(y)-G) for y in lin(YN,q1,9)],R=Rf,nv=8),lof),f1],bev=.006,ref=(0,-1.5,.3))
panel('Lip',[[[(x,YN+.34*x*x+(d if d>0 else d*(1-(x/.6)**4)-.002),z) for d,z in ((.03,.196),(-.010,.184),(-.028,.150),(.10,.140))] for x in lin(0,.60,8)]],'paint','mid',bev=.006,ref=(0,-1.9,.24))
for i in range(4): z=.272-i*.022; panel(f'Grille{i}',[[[(x,YN+.02+.34*x*x+d,z-e) for d,e in ((0,0),(.05,-.004))] for x in lin(0,.55,6)]],'dark','mid',thick=.007,bev=0,full=True)
panel('Splitter',[[[(x,YN-.03+.36*x*x+d,z) for d,z in ((0,.128),(.30,.120))] for x in lin(0,.72,9)]],'dark','mid',thick=.018,bev=.004,full=True)
L=side(FW,RF,zb(-.95)-G,.15,False,2.15); Rr=side(RW,RR,zb(.78)-G,.15,True,2.2)
panel('Sill',[on(coons([(y,.15) for y in lin(L[0][0],Rr[0][0],16)],[(y,zb(y)-G) for y in lin(L[-1][0],Rr[-1][0],16)],L=L,R=Rr),lo)],bev=.006)
L=side(RW,RR,zb(1.55)-G,zl(1.55),False,2.2); ys=lin(L[-1][0],2.1,6)
bl=on(coons([(y,zl(y)) for y in lin(L[0][0],2.1,6)],[(y,zb(y)-G) for y in ys],L=L),lo)
panel('BumperR',[bl,[[(p[0]*s,p[1]+.12*p[0]**2*(1-s*s)+.0,p[2]) for p in bl[-1]] for s in lin(0,1,10)]],mode='mid',bev=.006,ref=(0,1.4,.4))
wa=lambda y0,y1,n:[[ (lambda p:(p[0]-.022,p[1],p[2]))(up(y,zb(y)+z)) for z in (.03,-.03)] for y in lin(y0,y1,n)]
panel('Waist',[wa(-.96,.80,14)],'dark',thick=0,bev=0); panel('WaistF',[[[(lambda p:(p[0]-.02-(XB+.035)*(1-sm((y-YN)/.30)),p[1]+.01,p[2]))(up(y,zb(y)+z)) for z in (.03,-.03)] for y in lin(YN,-1.69,6)],[[(x,YN+.02+.34*x*x,z) for z in (.320,.262)] for x in lin(0,.625,8)]],'dark','mid',thick=0,bev=0); panel('WaistR',[wa(1.575,2.08,6),[[R_(x,z,.02) for z in (.56,.50)] for x in lin(0,.84,8)]],'dark','mid',thick=0,bev=0)
panel('Diffuser',[[[(x,1.66,.15),(x,2.05-.1*x*x,.335)] for x in lin(0,.70,6)]],'dark','mid',thick=.012,bev=0,full=True)
for i in range(4): x=.10+i*.15; panel(f'Fin{i}',[[[(x,1.75,.14),(x,1.75,.17)],[(x,2.07,.19),(x,2.07,.35)]]],'dark',thick=.012,bev=.002,full=True)
for x in (.09,.225): round_(f'Pipe{x}',x,.305,[(.050,1.8),(.050,2.13),(.045,2.137),(.040,2.13),(.038,1.95),(0,1.95)],'metal',16)
# ---- arch liners and core
for n_,c,R,e,w in (('LinerF',FW,RF,2.15,.52),('LinerR',RW,RR,2.2,.50)):
    q=arc(c,R+.012,-25,205,24,e); panel(n_,[[[(w,y,z),(xs(y)+(.0 if z<.62 else -.02),y,z)] for y,z in q],[[(w,y,z),(w,c[1],c[2])] for y,z in q]],'dark',thick=0,bev=0)
core('Core',[(-2.16,.50,.50,.15,.29),(-1.75,.50,.50,.14,.48),(-.98,.50,.50,.14,.64),(-.94,.74,.74,.165,.69),(.76,.74,.74,.165,.80),(.80,.48,.48,.14,.80),(1.6,.48,.48,.16,.82),(1.63,.80,.74,.2,.82),(2.02,.72,.70,.25,.82)])
# ---- cabin
rz=lambda x,y:1.040-.13*x*x-.06*(y-.38)**2-.9*max(0,abs(x)-.42)**2
W0=lambda x:(x,yb(x),g(x,yb(x))+.004); W1=lambda x:(x,.11+.22*x*x,rz(x,.11+.22*x*x)-.004); k=13
panel('Windscreen',[[[tuple(a+(b-a)*t+(0,0,.022*4*t*(1-t))[i] for i,(a,b) in enumerate(zip(W0(.715*s),W1(.500*s)))) for s in lin(0,1,k)] for t in lin(0,1,10)]],'glass','mid',thick=.008,bev=.001)
def pil(t,w): # front pillar: from bonnet corner to roof corner
    a=[W0(.722),(.770,-.50,g(.77,-.5)+.002)]; b=[W1(.505),(.560,.262,.986)]; f=lambda p,q:V(p).lerp(V(q),t)+V((0,0,.022*4*t*(1-t))); p,q=f(a[0],b[0]),f(a[1],b[1]); return p.lerp(q,w)
pm=lambda t,w:pil(t,w)+V((.012,0,.008))*4*w*(1-w)
panel('Pillar',[[[pm(t,w) for w in lin(0,1,5)] for t in lin(0,1,10)]],bev=.003)
panel('Cowl',[[[(s,yb(s)+d,g(s,yb(s)+d)-e) for d,e in ((-.045,.012),(.02,.004))] for s in lin(0,.70,9)]],'dark','mid',thick=0,bev=0)
ry=.60; panel('Roof',[[[(x,(.12+.22*x*x)*(1-t)+(ry+.03*x)*t,rz(x,(.12+.22*x*x)*(1-t)+ry*t)) for x in lin(0,.555,11)] for t in lin(0,1,9)]],mode='mid',bev=.006)
gb=lambda y:(bx(y)-.004,y,g(bx(y),y)+.004); gt=lambda y:(.563,y,rz(.555,y)-.020)
def sg(y0,y1,n0,n1,nm):
    B=[gt(y) for y in lin(n0,n1,9)]; A=[gb(y) for y in lin(y0,y1,9)]; q=coons(A,B,nv=7); q=[[(p[0]+.016*4*j/6*(1-j/6),p[1],p[2]) for j,p in enumerate(r)] for r in q]; panel(nm,[q],'glass',thick=.008,bev=.001)
sg(-.475,-.10,.285,.33,'SideGlassF'); sg(-.085,.415,.34,.485,'SideGlass')
cz=I((.50,.990),(.80,.972),(1.25,.926),(1.8,.869)); cx=I((.50,.563),(1.1,.585),(1.8,.66)); S0=[top(bx(y),y) for y in lin(.43,1.80,18)]; S1=[(cx(y),y,cz(y)) for y in lin(.50,1.80,18)]
q=coons(S0,S1,nv=7); q=[[(p[0]+.012*4*j/6*(1-j/6),p[1],p[2]) for j,p in enumerate(r)] for r in q]
panel('Sail',[q,[[p,(p[0]-.055,p[1],p[2]+.004),(p[0]-.072,p[1],p[2]-.055)] for p in S1]],bev=.007,ref=(.35,1.1,.6))
for i in range(4): y=.60+i*.075; h=cz(y)-g(.76,y); f=lambda y,t:(lambda a,b:tuple(a[i]+(b[i]-a[i])*t+(.013,0,.004)[i] for i in range(3)))(top(bx(y),y),(cx(y),y,cz(y))); panel(f'SailVent{i}',[[[f(y+.02*t,t),f(y+.045+.02*t,t)] for t in lin(.28,.78-.05*i,4)]],'dark',thick=.004,bev=0)
panel('RearGlass',[[[(x*(cx(y)-.07),y,cz(y)-.050+.02*(1-x*x)) for x in lin(0,1,5)] for y in lin(.58,1.80,8)]],'glass','mid',thick=0,bev=0)
N=8
for i in range(N):
    y=.625+i*.148; w=cx(y+.08)-.082; z=cz(y)+.022
    panel(f'Louvre{i}',[[[(s*w,y+d-.03*s*s,z+e+.018*(1-s*s)-.012*s**6) for d,e in ((0,-.006),(.07,.0),(.136,-.004),(.142,-.028))] for s in lin(0,1,7)]],'dark','mid',thick=.008,bev=0,ref=(0,y+.05,z-.2))
# ---- raised lamps: a lid, a dark housing and two square lenses set deep inside
px0,px1,py=.355,.585,-1.60
hz=lambda x:g(x,py-.02)
def lid(x,t): return (x,py-.055+.33*t,hz(x)+.142-.135*t**1.5*.55 if t<1 else top(x,py+.275)[2]+.002)
LZ=[[(x,py-.055+.36*t,(hz(x)+.135)*(1-t**1.8)+(g(x,py+.305)-.002)*t**1.8) for x in lin(px0,px1,5)] for t in lin(0,1,8)]
sd=lambda x,s:[[LZ[i][0 if s else -1],(x,LZ[i][0][1],min(g(x,LZ[i][0][1])-.012,LZ[i][0][2]-.001))] for i in range(8)]
panel('LampLid',[LZ,sd(px0,1),sd(px1,0)],bev=.007,thick=.014,ref=((px0+px1)/2,py+.1,.5))
panel('LampWell',[[[(x,y,g(x,y)+.004) for x in (px0-.018,px1+.018)] for y in lin(py-.10,py+.27,5)]],'dark',thick=0,bev=0)
panel('LampBox',[[[(x,py-.005,hz(x)-.02),(x,py-.005,hz(x)+.13)] for x in (px0+.01,px1-.01)]],'dark',thick=0,bev=0)
for i,x in enumerate((px0+.064,px1-.064)):
    z=hz(.47)+.062; r=[]
    def rr(h,y): return [(x+h*math.copysign(abs(math.cos(a))**.35,math.cos(a)),y,z+h*math.copysign(abs(math.sin(a))**.35,math.sin(a))) for a in lin(0,2*pi,33)]
    panel(f'LampRing{i}',[[*map(list,zip(rr(.050,py-.012),rr(.050,py-.034),rr(.043,py-.034),rr(.041,py-.018)))]],'metal',thick=0,bev=0,ref=(x,py-.02,z)); panel(f'Lamp{i}',[[*map(list,zip(rr(.042,py-.018),rr(.030,py-.026),rr(.0001,py-.029)))]],'lamp',thick=0,bev=0,ref=(x,py+.2,z))
# nose driving lamps, side markers, mirrors, handles, wiper
panel('Marker',[[[(x,YN+.015+.34*x*x,z) for z in (.270,.215)] for x in lin(.40,.515,4)]],'lamp',thick=.004,bev=0)
mz=.885; mk=[(.0,.6),(.03,.95),(.09,1),(.15,.75),(.19,.2)]
panel('Mirror',[[[(.885+.085*k*math.cos(a),-.36+d,mz+.045*k*math.sin(a)*(1 if math.sin(a)>0 else .7)) for a in lin(0,2*pi,17)] for d,k in mk]],bev=0,thick=0,ref=(.885,-.27,mz)); panel('MirrorGlass',[[[(.885+.075*k*math.cos(a),-.36+.0+.155,mz+.038*k*math.sin(a)) for a in lin(0,2*pi,17)] for k in (1,.01)]],'glass',thick=0,bev=0,ref=(.885,-.6,mz)); tube('MirrorArm',(.79,-.31,.80),(.86,-.29,.87),.009,'dark',8)
panel('Handle',[[[(lambda p:(p[0]+.003,p[1],p[2]))(up(y,z)) for z in (zs(.3)-.075,zs(.3)-.105)] for y in lin(.22,.36,4)]],'dark',thick=.003,bev=0)
pipe('Wiper',[(.05,-.80,.812),(.25,-.66,.838),(.45,-.36,.905)],.006,'dark',6,False);
# ---- wheels: deep polished lip, five broad blades set far inside
def dished(n,c,R,W,rim):
    h=W/2; lathe(n+'Tyre',c,[(rim,-h*.8),(R*.90,-h),(R*.965,-h*.93),(R,-h*.72),(R,h*.72),(R*.965,h*.93),(R*.90,h),(rim+.03,h*.98),(rim+.012,h*.9),(rim,h*.75)],34,'dark')
    lathe(n+'Rim',c,[(rim+.004,h*.80),(rim+.012,h*.92),(rim+.004,h*.97),(rim-.010,h*.93),(rim-.018,h*.80),(rim-.045,h*.28),(rim-.055,h*.22),(rim-.055,-h*.4)],36,'metal')
    lathe(n+'Back',c,[(.02,-h*.15),(rim-.05,-h*.15)],32,'dark'); lathe(n+'Hub',c,[(0,h*.50),(.030,h*.50),(.036,h*.44),(.038,h*.30),(.066,h*.26),(.072,h*.05)],30,'metal')
    for i in range(5):
        a=i*2*pi/5+.31; r=[(.050,.30,.24),(.09,.24,.27),(.14,.27,.25),(rim-.052,.34,.22)]
        P=[[(c[0]+h*x-.022*abs(t)**3,c[1]+q*math.cos(a+t*w*(1 if q>.08 else 1.3)),c[2]+q*math.sin(a+t*w*(1 if q>.08 else 1.3))) for t in lin(-1,1,5)] for q,w,x in r]; panel(f'{n}Blade{i}',[P],'metal',thick=.022,bev=.004,segs=1,ref=(c[0]-.5,c[1],c[2]))
        b=a+pi/5; lathe(f'{n}Bolt{i}',(c[0]+h*.24,c[1]+.052*math.cos(b),c[2]+.052*math.sin(b)),[(0,.018),(.007,.018),(.009,.0)],6,'metal')
dished('WheelF',FW,.31,.225,.215); dished('WheelR',RW,.345,.31,.228)
dg=bpy.context.evaluated_depsgraph_get(); q={}
for o in C.objects: m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); k_=o.name.rstrip('0123456789LR'); q[k_]=q.get(k_,0)+len(m.loop_triangles)
print('>',sorted(q.items(),key=lambda a:-a[1])[:14])
finish('mirage',night=False)
