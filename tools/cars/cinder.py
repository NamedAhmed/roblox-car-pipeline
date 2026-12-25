# CINDER. Mood: scorched, patched, hunting. 5.3 x 2.1 x 1.32 m.
# Wheelbase 3.00. Tyres 0.74 m front, 0.84 m rear.
# Remember it by: one pale salvaged door, a blown engine through the bonnet and two fuel drums lying where the boot lid was.
# Outline: long flat bonnet, chopped slit cabin, raised hips, drums on the tail. High effort, 40,000 to 60,000 triangles.
# Every panel is dented differently, so left and right are not twins.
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
for q_ in list(bpy.data.materials): q_.name='kit_'+q_.name # worn() finds materials by name, so the kit's own must give theirs up
M['paint']=mat('paint',(.1,.1,.1),.5); M['door']=mat('door',(.1,.1,.1),.5); M['metal']=mat('metal',(.1,.1,.1),.5); M['dark']=mat('dark',(.022,.019,.017),.82); M['glass']=mat('glass',(.012,.013,.013),.16); M['lamp']=mat('lamp',(1,.70,.30),.3,0,2)
RUST=(.17,.058,.018); worn('paint',(.075,.013,.010),RUST,.42,1,.75); worn('door',(.20,.235,.185),RUST,.50,1,.6); worn('metal',(.105,.098,.090),RUST,.36,.8,.75)
for n_,k_ in (('paint',.12),('door',.04)): # painted steel is not bare metal, so turn the metallic value down
    t=M[n_].node_tree; b=t.nodes['Principled BSDF']; s=b.inputs['Metallic'].links[0].from_socket; q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=k_; t.links.new(s,q.inputs[0]); t.links.new(q.outputs[0],b.inputs['Metallic'])
def scorch(name,rust,dust,soot): # second layer over worn(): rust fields and runs, soot by the engine and pipes, pale dust low down
    m=M[name]; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; old,mt,ro=[next(l.from_socket for l in L if l.to_node==b and l.to_socket.name==q) for q in ('Base Color','Metallic','Roughness')]; pos=N.new('ShaderNodeNewGeometry').outputs['Position']
    def noise(sc,st=(1,1,1),det=12):
        q=N.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=st; q.inputs['Location'].default_value=(len(name)*3.1,0,0); L.new(pos,q.inputs[0]); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=det; t.inputs['Roughness'].default_value=.68; L.new(q.outputs[0],t.inputs['Vector']); return t.outputs[0]
    def rg(x,a,c,lo=0,hi=1): r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value,r.inputs[2].default_value,r.inputs[3].default_value,r.inputs[4].default_value=a,c,lo,hi; L.new(x,r.inputs[0]); return r.outputs[0]
    def op(k,x,y):
        q=N.new('ShaderNodeMath'); q.operation=k; q.use_clamp=True
        for i,e in enumerate((x,y)):
            if isinstance(e,(int,float)): q.inputs[i].default_value=e
            else: L.new(e,q.inputs[i])
        return q.outputs[0]
    def mix(f,x,y):
        q=N.new('ShaderNodeMix'); q.data_type='RGBA'; L.new(f,q.inputs[0])
        for i,e in((6,x),(7,y)):
            if isinstance(e,tuple): q.inputs[i].default_value=(*e,1)
            else: L.new(e,q.inputs[i])
        return q.outputs[2]
    sp=N.new('ShaderNodeSeparateXYZ'); L.new(pos,sp.inputs[0]); low=rg(sp.outputs[2],.80,.28)
    field=op('ADD',noise(2.6),op('MULTIPLY',low,.10)); R1=rg(field,.60-.07*rust,.635-.07*rust); R2=op('MULTIPLY',rg(noise(5,(2.2,2.2,.22)),.56,.66),rg(noise(1.7),.44,.56)); R=op('MAXIMUM',R1,op('MULTIPLY',R2,.75*rust))
    rim=op('SUBTRACT',rg(field,.575-.07*rust,.60-.07*rust),R1)
    tone=mix(rg(noise(17),.40,.62),(.042,.015,.008),(.150,.050,.017))
    c=mix(R,mix(op('MULTIPLY',rim,.55),old,(.07,.028,.016)),tone)
    so=None # soot centres, mirrored left and right
    for at,r in (((.95,-.50,.62),.95),((0,-1.35,1.05),1.05),((1.0,1.05,.45),.85),((0,2.5,.6),.55)):
        mx=N.new('ShaderNodeSeparateXYZ'); L.new(pos,mx.inputs[0]); cb=N.new('ShaderNodeCombineXYZ'); a=N.new('ShaderNodeMath'); a.operation='ABSOLUTE'; L.new(mx.outputs[0],a.inputs[0]); L.new(a.outputs[0],cb.inputs[0]); L.new(mx.outputs[1],cb.inputs[1]); L.new(mx.outputs[2],cb.inputs[2])
        d=N.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; L.new(cb.outputs[0],d.inputs[0]); d.inputs[1].default_value=at; w=rg(d.outputs['Value'],r,r*.3); so=op('MAXIMUM',so,w) if so else w
    S_=op('MULTIPLY',op('MULTIPLY',so,rg(noise(4),.36,.58,.25,1)),soot); c=mix(S_,c,(.012,.010,.009))
    dz=op('MULTIPLY',op('MULTIPLY',rg(sp.outputs[2],.78,.15),rg(noise(6),.35,.62)),dust); c=mix(dz,c,(.20,.135,.080)); L.new(c,b.inputs['Base Color'])
    L.new(op('MULTIPLY',mt,op('SUBTRACT',1,op('MAXIMUM',R,op('MAXIMUM',S_,dz)))),b.inputs['Metallic']); L.new(op('ADD',ro,op('MULTIPLY',op('MAXIMUM',R,op('MAXIMUM',S_,dz)),.35)),b.inputs['Roughness'])
scorch('paint',1,.6,.9); scorch('door',.75,.7,.85); scorch('metal',.30,.5,.75)
t=M['lamp'].node_tree; b=t.nodes['Principled BSDF']; sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Position'],sx.inputs[0]); gt_=t.nodes.new('ShaderNodeMath'); gt_.operation='GREATER_THAN'; gt_.inputs[1].default_value=0; t.links.new(sx.outputs[1],gt_.inputs[0]) # one lamp material: warm in front, dull red behind
cm=t.nodes.new('ShaderNodeMix'); cm.data_type='RGBA'; cm.inputs[6].default_value=(1,.62,.24,1); cm.inputs[7].default_value=(.22,.004,.002,1); t.links.new(gt_.outputs[0],cm.inputs[0]); t.links.new(cm.outputs[2],b.inputs['Emission Color']); t.links.new(cm.outputs[2],b.inputs['Base Color'])
def tube(n,a,b,r,m='metal',k=10,both=True): pipe(n,[a,b],r,m,min(k,10),both) # square ends cost far fewer triangles than the kit's bevelled ones
YN,YT=-2.50,2.52; FW,RW=(.80,-1.55,.37),(.80,1.45,.42); RF,RR=.43,.485; G=.008; XB=.055
zs=I((YN,.835),(-1.55,.915),(-.6,.915),(.4,.905),(1.40,1.0),(YT,.905)); xs=I((YN,.76),(-1.5,.875),(-.4,.835),(.4,.825),(1.4,.915),(YT,.77)); zb=I((YN,.66),(0,.655),(1.4,.74),(YT,.72)); zl=I((YN,.38),(-1.9,.30),(1.0,.30),(1.95,.34),(YT,.46)); zc=I((YN,.865),(-1.55,.965),(-.8,.985),(1.4,1.0),(YT,.935))
def D(x,y,z): return (x,y+.24*x*x*sm((-1.9-y)/.55)-.15*x*x*sm((y-1.95)/.5)+(.25*(.86-z) if z<.86 else 0)*sm((-2.1-y)/.35),z)
def side(y,z):
    if z>zb(y): return D(xs(y)+XB*math.sin(min((zs(y)-z)/(zs(y)-zb(y)),1)*pi/2),y,z)
    return D(xs(y)+XB-.10*min((zb(y)-z)/(zb(y)-zl(y)),1)**2,y,z)
g=lambda x,y:zc(y)+(zs(y)-zc(y))*min(abs(x)/xs(y),1.)**2.4
top=lambda x,y:D(x,y,g(x,y))
def strip(ys,xi,n=4): return [[top(a+(xs(y)-a)*j/(n-1),y) for j in range(n)] for y in ys for a in [xi(y)]]
def archline(c,R,y0,y1,n0,na,n1):
    A=[p for p in arc(c,R,-30,210,241) if p[1]>zl(p[0])+.001]; a=[A[round(i*(len(A)-1)/(na-1))] for i in range(na)]; l=a[0][0]; r=a[-1][0]
    return ([(y,zl(y)) for y in lin(y0,l,n0)[:-1]] if n0 else [])+a+([(y,zl(y)) for y in lin(r,y1,n1)[1:]] if n1 else [])
def paint(o,m): o.data.materials[0]=M[m]
def wall(A,y0,y1,L=None,R=None,nv=8):
    ys=lin(y0,y1,len(A)); return on(coons(A,[(y,zs(y)) for y in ys],nv=nv,L=L,R=R),side),ys
RV=[]
def rivets(ps,r=.010): # (point, outward)
    for p,o in ps: RV.append((V(p),V(o).normalized(),r))
def edge_rivets(row,n,inset=.0,out=(1,0,.1)): # rivets evenly along a line of points
    p=[V(q) for q in row]; L=[0]
    for a,b in zip(p,p[1:]): L.append(L[-1]+(b-a).length)
    for i in range(n):
        t=L[-1]*(i+.5)/n; j=max(k for k in range(len(p)-1) if L[k]<=t); rivets([(p[j].lerp(p[j+1],(t-L[j])/max(L[j+1]-L[j],1e-6)),out)])
def ring(n,x,y,z,r,t,m='metal',k=24): round_(n,x,z,[(r+t,y),(r+t,y-.03),(r,y-.035),(r-.006,y-.02),(r-.006,y+.05)],m,k,0,False)
# ---- bonnet, cut open round the engine
HX,H0,H1=.285,-1.98,-1.0; bx=lambda y:.665; X=lin(0,1,9)
q=lambda y0,y1,n:[[top(s*.655,y) for s in X] for y in lin(y0,y1,n)]
panel('BonnetF',[q(-2.36,H0,6)],mode='mid',dent=.010,seed=2); panel('BonnetB',[q(H1,-.775,4)],mode='mid',dent=.008,seed=5)
b1=panel('BonnetSide',[[[top(x,y) for x in lin(HX,.655,6)] for y in lin(H0+.008,H1-.008,12)]],dent=.010,seed=8); paint(b1[1],'metal')
lip=[[(HX+d,y,g(HX,y)+e) for d,e in ((.035,.004),(.030,.016),(-.004,.018),(-.006,-.07))] for y in lin(H0-.01,H1+.01,8)]; panel('CutEdge',[lip],'metal',thick=.008,bev=.002,dent=.004,ref=(.4,-1.5,.6))
for n_,y,s in (('CutFront',H0,-1),('CutBack',H1,1)): panel(n_,[[[(x,y+s*d,g(x,y)+e) for d,e in ((.035,.004),(.030,.016),(-.004,.018),(-.006,-.07))] for x in lin(-HX-.03,HX+.03,7)]],'metal','one',thick=.008,bev=.002,dent=.004,ref=(0,y+s*.3,.6))
for y in lin(H0+.05,H1-.05,9): rivets([((s*(HX+.018),y,g(HX,y)+.017),(0,0,1)) for s in(1,-1)],.008)
# ---- wings, four doors, haunches
A=archline(FW,RF,-2.36,-.775,5,20,5); a,ys=wall(A,-2.36,-.775); w=panel('WingF',[a,strip(ys,bx)],bev=.007,dent=.012,seed=11); paint(w[0],'metal')
nz=[side(y,z) for z in lin(zl(-2.42),zs(-2.42),9) for y in [-2.42]]
def door(n,y0,y1,sd,A=None,R=None,k=12):
    a,ys=wall(A or [(y,zl(y)+.02) for y in lin(y0,y1,k)],y0,y1,R=R,nv=11); return panel(n,[a,strip(ys,lambda y:.765)],bev=.007,dent=.013,seed=sd)
d1=door('Door',-.757,.285,21); paint(d1[0],'door'); d1[0].data.transform(mathutils.Matrix.Translation((.007,-.757,.6))@mathutils.Matrix.Rotation(-.007,4,'X')@mathutils.Matrix.Rotation(-.010,4,'Z')@mathutils.Matrix.Translation((0,.757,-.6)))
Rs=[p for p in arc(RW,RR,-40,90,300)]; e=[min(Rs,key=lambda p:abs(p[1]-z)) for z in lin(.32,.80,9)]; e=[(min(p[0]-.012,.955),p[1]) for p in e]; Re=e+[(.955,.87),(.955,zs(.955))]
door('DoorRear',.302,.955,31,[(y,zl(y)+.02) for y in lin(.302,e[0][0],12)],Re)
A=archline(RW,RR,0,2.40,0,24,5); L=seg(A[0],(.972,zs(.972)),8); a,ys=wall(A,.972,2.40); panel('Haunch',[a,strip(ys,lambda y:.765 if y<1.50 else .765-.10*sm((y-1.5)/.12))],bev=.007,dent=.012,seed=41)
# door handles, hinges, and a scrap patch on the haunch
for n_,y in (('Handle',.19),('HandleRear',.86)):
    p=V(side(y,.80)); pipe(n_,[p+V((-.01,-.075,0)),p+V((.028,-.065,.002)),p+V((.034,0,.004)),p+V((.028,.065,.002)),p+V((-.01,.075,0))],.0095,'metal',7)
for z in (.52,.80): p=V(side(-.75,z)); panel(f'Hinge{z}',[[[V(side(y,z+d))+V((.009,0,0)) for d in (-.028,.028)] for y in lin(-.86,-.66,5)]],'metal',thick=.008,bev=.002); rivets([(V((s*(side(y,z)[0]+.010),y,z)),(s,0,.1)) for y in (-.84,-.795,-.71,-.68) for s in(1,-1)],.008)
for i,(y0,y1,z0,z1) in enumerate(((2.02,2.33,.60,.80),(.50,.80,.42,.60))):
    q_=[[V(side(y,z))+V((.008,0,0)) for z in lin(z0,z1,4)] for y in lin(y0,y1,5)]; o=panel(f'Scab{i}',[q_],'metal',thick=.008,bev=.002,dent=.008,seed=100+i); 
    if i==0: paint(o[1],'door')
    rivets([(V((s*(side(y,z)[0]+.012),y,z)),(s,0,.1)) for y in lin(y0+.025,y1-.025,4) for z in (z0+.022,z1-.022) for s in(1,-1)],.008)
# bolt-on arch flares, bare steel
for n_,c,R,a0,a1,wd in (('FlareF',FW,RF,4,172,.045),('FlareR',RW,RR,8,176,.075)):
    q=[]
    for i in range(23):
        a=a0+(a1-a0)*i/22; r=[]
        for dr,dx in ((.070,.004),(.055,.018),(.010,wd),(-.012,wd),(-.016,wd-.05)): y,z=arc(c,R+dr,a,a,2)[0]; p=side(y,max(min(z,zs(y)-.004),zl(y))); r.append((p[0]+dx,p[1],z if z<zs(y)+.03 else zs(y)+.03))
        q.append(r)
    f=panel(n_,[q],'metal',thick=.010,bev=.003,dent=.006,seed=c[1],ref=(.4,c[1],c[2])); edge_rivets([(p[1][0]+.004,p[1][1],p[1][2]) for p in q],13,out=(1,0,.3))
    if c is RW: paint(f[0],'paint')
# ---- nose: raked mouth, rebar grille, odd lamps
NF=lambda x,z,d=0:(lambda p:(p[0],p[1]+d,p[2]))(D(x,YN,z)); sy=lin(YN,-2.38,4); s1=lin(0,.76,11)
k=0; lipz=lambda x:g(x,YN)
panel('Nose',[[[top(s*xs(y),y) for s in X] for y in sy],[[NF(s*.76,lipz(s*.76)+(.765-lipz(s*.76))*t) for t in lin(0,1,4)] for s in X],
  [[NF(x,z) for z in lin(.765,.47,5)] for x in lin(.735,.76,3)],[[NF(x,z) for z in lin(.47,.375,4)] for x in lin(0,.76,9)],
  [[(lambda p:(p[0]-(XB*math.sin(min((zs(y)-z)/(zs(y)-zb(y)),1)*pi/2) if z>zb(y) else XB-.10*min((zb(y)-z)/(zb(y)-zl(y)),1)**2)*(1-sm((y-YN)/.12)),p[1],p[2]))(side(y,z)) for z in lin(zl(y),zs(y),9)] for y in sy]],mode='mid',bev=.008,dent=.010,ref=(0,-2.0,.6),seed=3)
panel('Mouth',[[[NF(x,z,.09) for z in (.80,.44)] for x in lin(0,.74,8)]],'dark','mid',thick=0,bev=0)
for i in range(13):
    x=-.33+i*.055; j=.012*math.sin(i*2.7); pipe(f'Rebar{i}',[NF(x+j,.785,-.004),NF(x,.62,.0-.01*abs(j)*60*.3),NF(x-j,.45,-.006)],.0085,'metal',6,False)
pipe('RebarCross',[NF(x,.60+.01*math.sin(x*9),-.016) for x in lin(-.36,.40,7)],.009,'metal',6,False)
def lampset(n,x,z,r,lit=True):
    y=NF(x,z)[1]; ring(n+'Ring',x,y-.022,z,r,.012,'metal'); round_(n+'Bowl',x,z,[(r,y-.03),(r*.85,y+.03),(0,y+.05)],'metal' if lit else 'dark',20,0,False)
    if lit: round_(n+'Lens',x,z,[(r*.93,y-.026),(r*.7,y-.040),(0,y-.048)],'lamp',20,0,False); [pipe(f'{n}Guard{i}',[(x+d,y-.055,z+math.sqrt(max(r*r-d*d,0))+.012),(x+d,y-.066,z),(x+d,y-.055,z-math.sqrt(max(r*r-d*d,0))-.012)],.005,'metal',5,False) for i,d in enumerate((-r*.45,r*.45))]
lampset('LampA',.625,.635,.090); lampset('LampB',.455,.615,.066); lampset('LampC',-.610,.630,.090); lampset('LampD',-.435,.655,.055,False)
# ram: folded steel teeth on two pipes
for z,r in ((.36,.036),(.50,.026)): pipe(f'RamBar{z}',[(x,-2.60+.22*x*x+.04*(z<.4),z) for x in lin(-.88,.88,15)],r,'metal',10,False)
tw=[.0,.17,.35,.54,.74]
for i in range(4):
    a,b=tw[i]+.008,tw[i+1]-.008; y=lambda x:-2.63+.22*x*x; o=.016*(i%2)
    p_=panel(f'RamPlate{i}',[[[(x,y(x)-.02+o,.52-.03*i*(x==b)*.6),(x,y(x)-.055+o,.42),(x,y(x)-.02+o,.27),(x*.99,y(x)+.10+o,.165+.012*i)] for x in lin(a,b,3)]],'metal',thick=.012,bev=.003,dent=.010,seed=60+i,full=True,ref=(0,-2.2,.45)); 
    if i==2: paint(p_[0],'paint')
    rivets([((s*x,y(x)-.040+o,.47),(0,-1,.2)) for x in (a+.03,b-.03) for s in(1,-1)],.011)
tube('RamStay',(.42,-2.58,.40),(.42,-2.1,.42),.022); tube('RamStrut',(.70,-2.50,.50),(.62,-2.36,.58),.016)
# ---- engine, blower, belts, intake
def slab(n,ys,f,m='metal',k=20,mode='one',cx=0,cap=True): # rounded box run along the car: f(i) gives half width, z low, z high
    P=[]
    for i,y in enumerate(ys):
        w,z0,z1=f(i); P.append([(cx+w*math.copysign(abs(math.cos(a))**.5,math.cos(a)),y,(z0+z1)/2+(z1-z0)/2*math.copysign(abs(math.sin(a))**.5,math.sin(a))) for a in lin(0,2*pi,k+1)])
    G_=[P]
    if cap: G_+=[[r,[(cx,r[0][1],(f(i)[1]+f(i)[2])/2)]*(k+1)] for i,r in((0,P[0]),(len(ys)-1,P[-1]))]
    return panel(n,G_[:1],m,mode,thick=0,bev=0,ref=(cx,sum(ys)/len(ys),(f(0)[1]+f(0)[2])/2)),[panel(n+f'Cap{j}',[c],m,mode,thick=0,bev=0,ref=(cx,sum(ys)/len(ys),.9)) for j,c in enumerate(G_[1:])]
slab('Block',lin(-1.92,-1.06,3),lambda i:(.20,.45,.86),'dark',12)
for s in(1,-1):
    P=[]
    for y,k in ((-1.90,.75),(-1.885,1),(-1.10,1),(-1.085,.75)): P.append([(s*.205+s*k*(.075*math.cos(a)*.8+.045*math.sin(a)),y,.905+k*(.055*math.sin(a)-.035*math.cos(a))) for a in lin(-.3,pi+.3,9)])
    panel('ValveCover'+'LR'[s<0],[P],'door' if s<0 else 'metal','one',thick=.006,bev=.002,ref=(s*.2,-1.5,.85))
    for i in range(6): y=-1.84+i*.135; pipe(f'CoverRib{i}'+'LR'[s<0],[(s*.205+s*(.082*math.cos(a)*.8+.049*math.sin(a)),y,.905+.061*math.sin(a)-.035*math.cos(a)) for a in lin(.2,pi-.2,5)],.006,'metal',5,False)
    for i in range(4): pipe(f'Lead{i}'+'LR'[s<0],[(s*.05,-1.05,1.00),(s*(.12+.015*i),-1.12-.10*i,1.02+.012*i),(s*.22,-1.20-.18*i,1.0),(s*.285,-1.20-.18*i,.93)],.007,'dark',5,False)
blow=[]; 
for i in range(9): y=-1.80+i*.072; blow+=[(y,.128),(y+.012,.142),(y+.034,.142),(y+.046,.128)]
slab('Blower',[a for a,b in blow],lambda i:(blow[i][1],1.0-.6*(blow[i][1]-.128),1.135+.9*(blow[i][1]-.128)),'metal',16)
slab('Manifold',lin(-1.80,-1.16,2),lambda i:(.10,.86,1.01),'dark',12)
slab('BlowerNose',[-1.90,-1.885,-1.82,-1.80],lambda i:((.09,.115,.120,.125)[i],1.01,1.13),'metal',16)
for n_,x,z,r in (('PulleyTop',0,1.07,.070),('PulleyLow',0,.80,.088),('PulleyIdle',.10,.93,.036),('PulleyFan',-.13,.90,.050)): round_(n_,x,z,[(0,-1.985),(.018,-1.985),(.02,-1.970),(r*.75,-1.965),(r*.8,-1.980),(r,-1.980),(r,-1.915),(0,-1.915)],'metal',24,0,False)
bt=[(-1,1.07,.072),(1,1.07,.072),(1,.80,.09),(-1,.80,.09)]; 
loop=[(.073*math.cos(a),1.07+.073*math.sin(a)) for a in lin(.05,pi-.05,9)]+[(.091*math.cos(a),.80+.091*math.sin(a)) for a in lin(pi+.05,2*pi-.05,9)]; loop.append(loop[0])
panel('Belt',[[[(x,y,z) for y in (-1.975,-1.920)] for x,z in loop]],'dark','one',thick=.007,bev=0,ref=(0,-1.95,.93))
hat=[(-1.80,.150,1.165,1.315),(-1.74,.156,1.160,1.322),(-1.60,.150,1.155,1.318),(-1.42,.135,1.15,1.285),(-1.27,.118,1.15,1.22),(-1.245,.105,1.158,1.208),(-1.24,.004,1.18,1.186)]
slab('Scoop',[h[0] for h in hat],lambda i:hat[i][1:],'paint',24,cap=False); slab('ScoopLip',[-1.795,-1.815,-1.80],lambda i:((.150,.152,.136)[i],(1.165,1.163,1.178)[i],(1.315,1.317,1.302)[i]),'metal',24,cap=False)
panel('ScoopDark',[[[(x,-1.765,z) for z in (1.17,1.31)] for x in (-.142,.142)]],'dark','one',thick=0,bev=0)
for i in range(3): round_(f'Flap{i}',-.094+i*.094,1.24,[(.045,-1.768),(.045,-1.785),(.038,-1.788),(.036,-1.77)],'metal',18,0,False); panel(f'FlapPlate{i}',[[[(-.094+i*.094+s*.034,-1.775+d,1.24+d*2.2) for d in (-.014,.014)] for s in (-1,1)]],'metal','one',thick=.003,bev=0)
round_('CoilCan',.17,1.0,[(0,-1.04),(.032,-1.04),(.032,-1.13),(0,-1.13)],'metal',14,0,False)
# ---- side pipes: four a side into one collector
for i in range(4):
    y=-.93+i*.115; x=side(y,.60)[0]; pipe(f'Header{i}',[(x-.06,y-.02,.70),(x+.015,y-.005,.695),(x+.055,y+.015,.66),(x+.070,y+.05,.58),(x+.066,y+.10,.47),(x+.055,y+.17,.36),(x+.045,y+.27,.285),(x+.04,y+.36,.270)],.0245,'metal',10)
    panel(f'Port{i}',[[[(side(y-.02+.043*k*math.cos(a),.70+.043*k*math.sin(a))[0]+(.008 if k<1 else .001),y-.02+.043*k*math.cos(a),.70+.043*k*math.sin(a)) for k in (1,.95,.5)] for a in lin(0,2*pi,13)]],'metal',thick=0,bev=0)
pp=[(.935,y,.262) for y in lin(-.62,.72,8)]+[(.955,.80,.262),(.985,.86,.268),(1.02,.905,.278)]
pipe('SidePipe',pp,.052,'metal',14); pipe('SidePipeIn',[(.99,.865,.269),(1.024,.910,.279)],.043,'dark',14)
for i,y in enumerate((-.40,.02,.44)): round_(f'Clamp{i}',.935,.262,[(.052,y),(.058,y+.002),(.058,y+.026),(.052,y+.028)],'metal',14); tube(f'Hanger{i}',(.80,y+.013,.36),(.93,y+.013,.30),.009,'metal',6)
sh=panel('HeatShield',[[[(.935+.068*math.sin(a),y,.262+.068*math.cos(a)) for a in lin(-.2,1.9,6)] for y in lin(-.28,.62,7)]],'metal',thick=.005,bev=.001,dent=.006,seed=70,ref=(.8,.2,.2)); paint(sh[1],'door')
panel('Sill',[[[(x,y,z) for x,z in ((.80,.335),(.845,.315),(.845,.235),(.78,.205))] for y in lin(-1.06,.96,10)]],'paint',thick=.01,bev=.004,dent=.006,seed=71)
# ---- cabin: chopped, thick pillars, barred windows
rz=lambda x,y:1.268-.12*x*x-.055*(y-.25)**2-1.6*max(0,abs(x)-.46)**2
W0=lambda x:(x,-.80+.20*x*x,g(x,-.80+.20*x*x)+.006); W1=lambda x:(x,-.27+.18*x*x,rz(x,-.27+.18*x*x)-.006)
bow=lambda a,b,t,h=.018:V(a).lerp(V(b),t)+V((0,0,h*4*t*(1-t)))
panel('Windscreen',[[[bow(W0(.69*s),W1(.53*s),t) for s in lin(0,1,11)] for t in lin(0,1,8)]],'glass','mid',thick=0,bev=0)
bel=lambda y:(.762,y,g(.762,y)+.002); rail=lambda y:(.590,y,rz(.585,y)-.026)
def post(n,a0,a1,b0,b1,m='paint',sd=0,k=7,o=.014,ref=(0,.4,1.0)): return panel(n,[[[bow(a0,b0,t,.01).lerp(bow(a1,b1,t,.01),w)+V((o,0,.006))*4*w*(1-w)+V((.004,0,0)) for w in lin(0,1,4)] for t in lin(0,1,k)]],m,thick=.02,bev=.005,dent=.005,seed=sd,ref=ref)
post('Pillar',W0(.685),bel(-.60),W1(.525),(rail(-.13)[0],-.13,rail(-.13)[2]),sd=81)
post('PillarB',bel(.255),bel(.335),rail(.27),rail(.335),sd=82)
panel('Roof',[[[(x,(-.285+.18*x*x)*(1-t)+(.96-.10*x*x)*t,rz(x,(-.285+.18*x*x)*(1-t)+.96*t)) for x in lin(0,.605,12)] for t in lin(0,1,11)]],mode='mid',bev=.007,dent=.012,seed=84)
panel('RoofPatch',[[[(x,y,rz(x,y)+.007) for x in lin(-.08,.44,6)] for y in lin(.18,.80,7)]],'metal','one',thick=.006,bev=.002,dent=.008,seed=84); pr=[(x,y) for x in lin(-.055,.415,6) for y in (.205,.775)]+[(x,y) for x in (-.055,.415) for y in lin(.30,.68,5)]; rivets([((x,y,rz(x,y)+.010),(0,0,1)) for x,y in pr],.009)
panel('Visor',[[[(x,-.285+.18*x*x+d,rz(x,-.285)+e) for d,e in ((.05,.010),(-.06,-.012),(-.115,-.045))] for x in lin(0,.56,8)]],'metal','mid',thick=.008,bev=.003,dent=.007,seed=85); rivets([((s*x,-.285+.18*x*x+.02,rz(x,-.27)+.010),(0,0,1)) for x in lin(.05,.50,5) for s in(1,-1)],.009)
def side_glass(n,y0,y1,t0,t1): panel(n,[coons([bel(y) for y in lin(y0,y1,6)],[rail(y) for y in lin(t0,t1,6)],nv=5)],'glass',thick=0,bev=0)
side_glass('SideGlassF',-.62,.27,-.14,.29); side_glass('SideGlassR',.32,.86,.32,.80)
Bs=lambda y:(.66,y,g(.66,y)+.004); cE=lambda t:(V((.585,.93,rz(.585,.93)-.012)).lerp(V((.665,1.55,g(.66,1.55)+.006)),t))
panel('Quarter',[coons([bel(y) for y in lin(.80,1.56,10)],[rail(.74)]+[tuple(cE(t)) for t in lin(0,1,9)],nv=6)],bev=.006,dent=.010,seed=86,ref=(.3,1,.9))
RG=lambda x,t:V((x*(1-t)+x*1.12*t,.955*(1-t)+1.53*t,rz(x,.95)*(1-t)+(g(x,1.53)+.0)*t+.012*4*t*(1-t)-.012)); panel('RearGlass',[[[RG(x,t) for x in lin(0,.585,7)] for t in lin(0,1,6)]],'glass','mid',thick=0,bev=0)
for i in range(5): t=.10+i*.19; z=.016; panel(f'RearSlat{i}',[[[RG(x,t)+V((0,d,e)) for d,e in ((0,.030),(.075,.028),(.085,.010))] for x in lin(0,.57,6)]],'metal','mid',thick=.006,bev=.002,dent=.008,seed=90+i)
# window bars, welded on
for i in range(4):
    y=-.40+i*.165; pipe(f'BarF{i}',[(.782,y-.02,.915),(.772,y,.965),V(bel(y)).lerp(V(rail(min(max(y+.10,-.08),.24))),.55)+V((.030,0,.012)),V(rail(min(max(y+.18,-.06),.26)))+V((.022,0,.012))],.0105,'metal',7)
for i in range(3): y=.45+i*.135; pipe(f'BarR{i}',[(.782,y,.918),V(bel(y)).lerp(V(rail(y-.02)),.5)+V((.028,0,.012)),V(rail(y-.03))+V((.022,0,.012))],.0105,'metal',7)
pipe('BarLong',[(lambda a,b:a.lerp(b,.42)+V((.040,0,.014)))(V(bel(y)),V(rail(max(y,-.05)))) for y in lin(-.42,.80,8)],.0105,'metal',7)
for i in range(7): x=-.54+i*.18; pipe(f'ScreenBar{i}',[bow(W0(x),W1(x*.77),t)+V((0,-.012,.022)) for t in lin(.02,.93,5)],.0095,'metal',7,False)
pipe('ScreenCross',[bow(W0(x),W1(x*.77),.36)+V((0,-.018,.034)) for x in lin(-.60,.60,9)],.0095,'metal',7,False)
panel('ScreenPlate',[[[bow(W0(x),W1(x*.77),t)+V((0,-.02,.036)) for x in lin(-.60,-.10,5)] for t in lin(.05,.42,4)]],'door','one',thick=.006,bev=.002,dent=.007,seed=95); rivets([(bow(W0(x),W1(x*.77),t)+V((0,-.022,.041)),(0,-.5,1)) for x in lin(-.57,-.13,4) for t in (.09,.38)],.009)
# searchlight on the driver's pillar
c_=V((.70,-.52,1.075)); round_('Search',c_.x,c_.z,[(0,c_.y+.09),(.035,c_.y+.085),(.066,c_.y+.03),(.074,c_.y-.03),(.080,c_.y-.035),(.080,c_.y-.05),(.070,c_.y-.05)],'metal',22,0,False); round_('SearchLens',c_.x,c_.z,[(.071,c_.y-.045),(.04,c_.y-.055),(0,c_.y-.058)],'lamp',20,0,False); pipe('SearchArm',[(.70,-.50,1.01),(.71,-.49,.96),(.735,-.50,.915)],.012,'metal',7,False)
# ---- tail: open boot, two drums in a cradle
BX=lambda y:.655
panel('BootWall',[[[(BX(y),y,g(BX(y),y)+.004),(BX(y)-.02,y,g(BX(y),y)-.03),(BX(y)-.03,y,.66)] for y in lin(1.56,2.36,6)]],'dark',thick=0,bev=0)
panel('BootFloor',[[[(x,y,.72) for y in lin(1.50,2.44,3)] for x in lin(0,.66,3)]],'dark','mid',thick=0,bev=0)
panel('BootLedge',[[[top(s*.655,y) for s in X] for y in (1.545,1.60)]],'paint','mid',dent=.006)
ty=lin(2.415,YT,4)
panel('Tail',[[[top(s*xs(y),y) for s in X] for y in ty],[[side(y,z) for z in lin(zl(y),zs(y),9)] for y in ty],[[(lambda p:(p[0]*s,p[1]+.15*p[0]**2*(1-s*s),p[2]+(1-s**2.4)*(zc(YT)-zs(YT))*(1 if z>.9 else .6)))(side(YT,z)) for s in X] for z in (zs(YT),.885,.865)],[[(lambda p:(p[0]*s,p[1]+.15*p[0]**2*(1-s*s),p[2]))(side(YT,z)) for s in X] for z in lin(.64,.46,4)]],mode='mid',bev=.008,dent=.010,ref=(0,2.0,.65),seed=51)
TP=lambda x,z,d=0:(x,YT-.15*x*x+d,z)
panel('TailRecess',[[[TP(x,z,-.05) for z in (.90,.62)] for x in lin(0,.80,7)]],'dark','mid',thick=0,bev=0)
panel('TailCorner',[[[(lambda p,q:tuple(p[i]*(1-w)+q[i]*w for i in range(3)))(TP(.735,z),side(YT,z)) for w in (0,.5,1)] for z in lin(.88,.63,5)]],bev=.005,dent=.006,seed=52)
def tail(n,x,z,r): y=TP(x,z)[1]; round_(n+'Ring',x,z,[(r,y-.05),(r+.012,y+.002),(r+.012,y+.014),(r,y+.016),(r-.008,y)],'metal',20,0,False); round_(n+'Lens',x,z,[(r-.004,y),(r*.6,y+.010),(0,y+.014)],'lamp',18,0,False)
tail('TailLampA',.63,.755,.068); tail('TailLampB',.46,.755,.050); tail('TailLampC',-.60,.765,.060)
panel('TailPlate',[[[TP(x,z,.004+.004*math.sin(x*20)) for z in lin(.875,.65,4)] for x in lin(-.44,.20,7)]],'metal','one',thick=.008,bev=.002,dent=.010,seed=53); rivets([(TP(x,z,.012),(0,1,0)) for x in lin(-.41,.17,5) for z in (.855,.67)],.010)
for s,(x0,yaw,m) in enumerate(((.275,.03,'metal'),(-.270,-.05,'paint'))):
    r=.205; zc_=1.0-.02*s; prof=[(0,1.70),(.185,1.70),(.187,1.685),(r,1.685),(r+.004,1.70),(r-.004,1.715)]+[(r+d,1.70+t) for t,d in ((.18,-.003),(.195,.009),(.215,.009),(.23,-.003),(.42,-.003),(.435,.009),(.455,.009),(.47,-.003))]+[(r-.004,2.345),(r+.004,2.36),(r,2.375),(.187,2.375),(.185,2.355),(0,2.35)]
    prof=[(a,b-.02) for a,b in prof]; round_(f'Drum{s}',0,0,prof,m,36,0,False); o=bpy.data.objects[f'Drum{s}']; o.data.transform(mathutils.Matrix.Translation((x0,0,zc_))@mathutils.Matrix.Translation((0,2.0,0))@mathutils.Matrix.Rotation(yaw,4,'Z')@mathutils.Matrix.Translation((0,-2.0,0)))
    for v in o.data.vertices: v.co+=(v.co-V((x0,v.co.y,zc_)))*.06*min(0,NZ.noise(v.co*5)) 
    for j,(dx,dz,br) in enumerate(((.10,.09,.030),(-.10,-.06,.018))): round_(f'Bung{s}{j}',x0+dx,zc_+dz,[(br,2.32),(br,2.352),(br*.8,2.358),(0,2.356)],'metal',10,0,False)
for i,y in enumerate((1.83,2.16)):
    z0=.97; pts=[(.52,y,.90)]+[(.275+.222*math.cos(a),y,1.0+.222*math.sin(a)) for a in lin(-.2,pi*.62,9)]+[(0,y,1.150)]+[(-.270+.222*math.cos(a),y,.98+.222*math.sin(a)) for a in lin(pi*.38,pi+.2,9)]+[(-.52,y,.88)]
    panel(f'Strap{i}',[[[(p[0],y+d,p[2]) for d in (-.022,.022)] for p in pts]],'metal','one',thick=.005,bev=.001,ref=(0,y,.95)); round_(f'Buckle{i}',0,1.152,[(0,y-.035),(.016,y-.035),(.016,y+.035),(0,y+.035)],'metal',10,0,False); tube(f'StrapFoot{i}',(.515,y,.92),(.545,y,.74),.014)
pipe('CradleRail',[(.555,1.62,.80),(.555,1.70,.955),(.555,2.30,.955),(.555,2.40,.93)],.015,'metal',8)
pipe('Hose',[(.375,2.36,1.09),(.375,2.41,1.10),(.30,2.44,1.04),(.05,2.43,.98),(-.05,2.30,.80)],.013,'dark',7,False)
pipe('BumperR',[(x,YT+.075-.16*x*x,.50+.012*math.sin(x*4)) for x in lin(-.84,.84,13)],.038,'metal',10,False); tube('BumperStay',(.45,YT-.05,.52),(.45,YT+.05,.50),.022); round_('TowEye',0,.42,[(.048,YT+.05),(.048,YT+.075),(.026,YT+.075),(.026,YT+.05),(.048,YT+.05)],'metal',16,0,False)
# ---- underneath: axle, springs, arms
round_('Diff',0,.42,[(0,1.28),(.07,1.30),(.13,1.40),(.13,1.50),(.08,1.58),(0,1.60)],'metal',16,0,False); tube('Axle',(0,1.45,.42),(.70,1.45,.42),.042); tube('PropShaft',(0,-.9,.33),(0,1.30,.40),.03,'metal',10,False)
for i in range(4): L=.46-.09*i; panel(f'Leaf{i}',[[[(x,1.45+L*t,.36-.022*i+.09*(t*L/.46)**2) for x in (.52,.59)] for t in lin(-1,1,9)]],'metal',thick=.009,bev=0,full=True)
tube('Shock',(.47,1.66,.33),(.44,1.86,.68),.024); tube('ArmF',(.36,-1.72,.28),(.70,-1.55,.27),.020); tube('ArmFb',(.36,-1.38,.28),(.70,-1.55,.27),.020); tube('ArmFt',(.40,-1.55,.56),(.70,-1.55,.50),.018)
pipe('Spring',[(.50+.05*math.cos(t),-1.55+.05*math.sin(t),.30+.36*t/40) for t in lin(0,40,72)],.0085,'metal',4)
for n_,c,R,w in (('LinerF',FW,RF,.50),('LinerR',RW,RR,.60)):
    q=arc(c,R+.012,-10,190,20); panel(n_,[[[(w,y,min(z,zs(y)-.03)),(xs(y)+(.02 if z<zs(y)-.12 else -.03),y,min(z,zs(y)-.025))] for y,z in q],[[(w,y,min(z,zs(y)-.03)),(w,c[1],c[2])] for y,z in q]] if n_=='LinerF' else [[[(w,y,min(z,zs(y)-.03)),(xs(y)+(.02 if z<zs(y)-.12 else -.03),y,min(z,zs(y)-.025))] for y,z in q]],'dark',thick=0,bev=0)
core('CoreCab',[(-1.08,.78,.78,.24,.86),(-.80,.79,.74,.22,.88),(.93,.79,.74,.22,.88),(.95,.45,.45,.30,.86),(1.50,.45,.45,.50,.86)]); core('CoreNose',[(-2.26,.60,.60,.40,.78),(-2.02,.62,.62,.34,.80),(-2.0,.40,.40,.30,.70),(-1.08,.40,.40,.28,.70)]); core('CoreTail',[(1.95,.74,.62,.42,.71),(2.42,.68,.62,.48,.71)])
# ---- wheels: chunky tyres, drilled steel discs, clamp ring with bolts
for n_,c,R,W,rim,hole in (('WheelF',FW,.37,.27,.215,8),('WheelR',RW,.42,.36,.225,6)):
    wheel(n_,c,R,W,rim)
    for k in ('Rim','Dish','Hub','Plate','Disc'):
        for s in 'LR': bpy.data.objects.remove(bpy.data.objects[n_+k+s])
    for s in 'LR': paint(bpy.data.objects[n_+'Tyre'+s],'dark'); paint(bpy.data.objects[n_+'Tread'+s],'dark')
    h=W/2; deep=.45 if n_=='WheelF' else .15
    lathe(n_+'Rim',c,[(rim+.018,h*.84),(rim+.020,h*.97),(rim+.012,h*1.02),(rim-.020,h*1.02),(rim-.026,h*.95),(rim-.030,h*(deep+.1)),(rim-.055,h*deep),(rim*.42,h*(deep+.16)),(rim*.36,h*(deep+.10)),(.055,h*(deep+.10)),(.05,h*(deep+.42)),(.042,h*(deep+.48)),(0,h*(deep+.48))],32,'metal'); lathe(n_+'RimBack',c,[(rim-.02,h*.9),(rim-.02,-h*.8)],32,'dark')
    for i in range(hole):
        a=i*2*pi/hole; P=[]; rr=rim*.60
        for k in (1.,.92,.0): P.append([(c[0]+h*(deep+.075)+(.010 if k==1 else .008 if k else .004),c[1]+rr*math.cos(a)+k*(.026*math.cos(t)*math.cos(a)-.036*math.sin(t)*math.sin(a)),c[2]+rr*math.sin(a)+k*(.026*math.cos(t)*math.sin(a)+.036*math.sin(t)*math.cos(a))) for t in lin(0,2*pi,13)])
        panel(f'{n_}Hole{i}',[P],'dark',thick=0,bev=0,ref=(c[0]-.5,c[1],c[2]))
    for i in range(16): a=i*pi/8+.1; rivets([((s*(c[0]+h*1.02),c[1]+(rim-.004)*math.cos(a),c[2]+(rim-.004)*math.sin(a)),(s,0,0)) for s in(1,-1)],.009)
    for i in range(5): a=i*2*pi/5; rivets([((s*(c[0]+h*(deep+.10)),c[1]+.066*math.cos(a),c[2]+.066*math.sin(a)),(s,0,0)) for s in(1,-1)],.011)
# weld seams and bolts as one object
P=[];F=[]
for p,o,r in RV:
    u=o.orthogonal().normalized(); w=o.cross(u); b=len(P)
    for k,e in ((1.15,-.002),(.8,r*.6)): P+=[p+(u*math.cos(i*pi*.4)+w*math.sin(i*pi*.4))*r*k+o*e for i in range(5)]
    F+=[(b+i,b+(i+1)%5,b+5+(i+1)%5,b+5+i) for i in range(5)]+[tuple(range(b+5,b+10))]
obj('Rivets',P,F,'metal')
def bead(n,pts,m='metal'):
    p=[]; [p.extend(seg(tuple(a),tuple(b),5)[:-1]) for a,b in zip(pts,pts[1:])]; pipe(n,[V(q)+V((0,0,.0025*math.sin(i*2.3))) for i,q in enumerate(p)],.0065,m,5,False)
bead('WeldWing',[V(side(-.766,z))+V((-.002,0,0)) for z in lin(.40,.90,9)]); bead('WeldRoof',[V((.602*0+.45,y,rz(.45,y)+.004)) for y in lin(-.2,.9,9)])
dg=bpy.context.evaluated_depsgraph_get(); q={}
for o in C.objects: m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); k_=o.name.rstrip('0123456789LR'); q[k_]=q.get(k_,0)+len(m.loop_triangles)
print('>',sorted(q.items(),key=lambda a:-a[1])[:16])
finish('cinder',night=False)
