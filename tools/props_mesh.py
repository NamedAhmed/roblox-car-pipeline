"""sh tools/bl.sh tools/props_mesh.py   every prop whole and already broken, one file: Downloads/RobloxExport/CarPipeline/props/props.glb + art/props/parts.json
Names: kind.whole is what stands there, kind.1 .. are the pieces, a trailing s means that piece stays in the ground. Models from polyhaven.com (CC0)."""
import bpy,bmesh,json,math,os,random
from mathutils import Vector as V,Matrix as M,Euler
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); SRC=H+'/art/props/src/'; OUT=os.path.expanduser('~/Downloads/RobloxExport/CarPipeline/props/'); S=3.57
os.makedirs(OUT,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); rnd=random.Random(5); DONE=[]
def tiled(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; f={'wood':'rough_wood','brick':'red_brick_03'}.get(n,n)
    def img(s,d):
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(SRC+'tex/'+f+s+'.jpg')
        if d: i.image.colorspace_settings.name='Non-Color'
        return i
    t.links.new(img('_C',0).outputs[0],b.inputs['Base Color']); t.links.new(img('_R',1).outputs[0],b.inputs['Roughness']); k=t.nodes.new('ShaderNodeNormalMap'); t.links.new(img('_N',1).outputs[0],k.inputs['Color']); t.links.new(k.outputs[0],b.inputs['Normal']); return m
MAT={n:tiled(n) for n in('wood','brick','paint')}
def obj(name,bm,mat):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(MAT[mat] if isinstance(mat,str) else mat); return o
def new(): bm=bmesh.new(); bm.loops.layers.uv.new('UVMap'); return bm
def join(name,obs,keep=True):
    bm=bmesh.new()
    for o in obs: bm.from_mesh(o.data)
    n=obj(name,bm,obs[0].data.materials[0])
    if not keep: [bpy.data.objects.remove(o) for o in obs]
    return n
def out(kind,pieces,whole=None): # pieces: [(object,stays)]
    w=whole or join('w',[p for p,_ in pieces]); w.name=kind+'.whole'; DONE.append(w)
    for i,(p,s) in enumerate(pieces): p.name=f'{kind}.{i+1}'+('s' if s else ''); DONE.append(p)
# boards --------------------------------------------------------------
def prism(bm,P,T,uv): # P outline points (3D), T thickness vector, uv(point)->(u,v)
    L=bm.loops.layers.uv.active; a=[bm.verts.new(p) for p in P]; b=[bm.verts.new(p+T) for p in P]; n=len(P); F=[a[::-1],b]+[[a[i],a[(i+1)%n],b[(i+1)%n],b[i]] for i in range(n)]
    for i,q in enumerate(F):
        f=bm.faces.new(q)
        for l in f.loops:
            u,v=uv(l.vert.co)
            if i>1: d=(l.vert.co-P[0]).dot(T.normalized()); u+=d
            l[L].uv=(u,v)
def jag(k,w,amp): return [(-w/2+w*i/k,rnd.uniform(-amp,amp)) for i in range(k+1)]
def board(bm,a,b,w,t,face,j0=None,j1=None): # from a to b, w wide, t thick, face = direction of the thin side. j0/j1 jagged ends
    a,b,face=V(a),V(b),V(face).normalized(); d=(b-a); L=d.length; d/=L; s=d.cross(face).normalized(); o=a-face*t/2; ou,ov=rnd.random(),rnd.random()
    e0=j0 or [(-w/2,0),(w/2,0)]; e1=j1 or [(-w/2,0),(w/2,0)]
    P=[o+s*x+d*y for x,y in e0]+[o+s*x+d*(L+y) for x,y in e1[::-1]]
    f=(P[1]-P[0]).cross(P[-1]-P[0])
    if f.dot(face)<0: P=P[::-1]
    prism(bm,P,face*t,lambda c:(ou+(c-a).dot(s)*.9,ov+(c-a).dot(d)*.9))
def snap(a,b,w,t,face,at,amp=.09): # two halves that fit each other
    a,b=V(a),V(b); m=a.lerp(b,at); j=jag(5,w,amp); x,y=new(),new(); board(x,a,m,w,t,face,None,j); board(y,m,b,w,t,face,j,None); return x,y
def merge(bm,o): me=bpy.data.meshes.new('t'); o.to_mesh(me); o.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
def boards(rows): # rows of board args
    bm=new()
    for r in rows: board(bm,*r)
    return bm
wob=lambda k=.006:rnd.uniform(-k,k)
# fence, 2.4 m
def fence():
    X=(1,0,0); Y=(0,1,0); pick=[-1.08+.18*i for i in range(13)]; cuts=[-1.2,-.62,.09,.66,1.2]; rail=[(z,[jag(4,.09,.07) for _ in cuts]) for z in(.32,.94)]; P=[]
    lo,hi=snap((-1.2,.02,0),(-1.2,.02,1.32),.1,.1,Y,.16); P+= [(obj('p',lo,'wood'),True)]; top=hi
    for c in range(4):
        bm=new()
        for z,j in rail: board(bm,(cuts[c],.0,z),(cuts[c+1],.0,z),.09,.04,Y,j[c] if c else None,j[c+1] if c<3 else None)
        for x in pick:
            if cuts[c]<x<=cuts[c+1]:
                a,b=(x+wob(),-.035,.05+wob(.02)),(x+wob(),-.035,1.2+wob(.02))
                if round((x+1.08)/.18) in(2,6,11): q,w=snap(a,b,.14,.02,Y,rnd.uniform(.3,.45)); P.append((obj('p',w,'wood'),False)); merge(bm,q)
                else: board(bm,a,b,.14,.02,Y)
        P.append((obj('p',bm,'wood'),False))
    P.append((obj('p',top,'wood'),False)); out('fence',P)
fence()
def pallet():
    P=[]
    for i,x in enumerate((-.55,0,.55)):
        P.append((obj('p',boards([((x,-.4,.06),(x,.4,.06),.1,.09,(0,0,1))]),'wood'),False))
    for k,y in enumerate((-.35,-.175,0,.175,.35)):
        a,b=(-.6,y,.115),(.6,y+wob(),.115)
        if k in(1,3): q,w=snap(a,b,.1,.022,(0,0,1),rnd.uniform(.35,.65)); P+= [(obj('p',q,'wood'),False),(obj('p',w,'wood'),False)]
        else: P.append((obj('p',boards([(a,b,.1,.022,(0,0,1))]),'wood'),False))
    out('pallet',P)
pallet()
def crate(): # .8 m
    h=.4; P=[]; Z=(0,0,1)
    for ax in range(4):
        R=M.Rotation(ax*math.pi/2,4,'Z'); r=lambda *p:tuple(R@V(p)); n=r(0,-1,0)
        A=[(r(-h,-h,z),r(h,-h,z),.15,.022,n) for z in(.09,.25,.41,.57,.73)]; legs=[(r(sx*(h-.05),-h-.02,.02),r(sx*(h-.05),-h-.02,.8),.09,.022,n) for sx in(-1,1)]; diag=[(r(-h+.1,-h-.02,.08),r(h-.1,-h-.02,.74),.09,.022,n)]
        P.append((obj('p',boards(A[:2]+legs[:1]),'wood'),False)); P.append((obj('p',boards(A[2:]+legs[1:]+diag),'wood'),False))
    P.append((obj('p',boards([((-h,y,.8),(h,y,.8),.15,.022,Z) for y in(-.32,-.16,0)]),'wood'),False)); P.append((obj('p',boards([((-h,y,.8),(h,y,.8),.15,.022,Z) for y in(.16,.32)]),'wood'),False)); out('crate',P)
crate()
def shed(): # 2.6 wide, 2 deep, door at -Y
    W,D,Ht,PK=1.3,1.0,1.95,.62; P=[]; Z=V((0,0,1))
    def side(a,b,n,top,groups,door=None): # vertical boards from a to b
        a,b=V(a),V(b); L=(b-a).length; k=round(L/.165); G=[[] for _ in range(groups)]; low=[]
        for i in range(k):
            f=(i+.5)/k; p=a.lerp(b,f)+V(n)*wob(.004); zt=top(f); g=min(groups-1,int(f*groups))
            if i%4==1: q,w=snap(p+Z*.03,p+Z*zt,.158,.022,n,rnd.uniform(.3,.6),.12); G[g].append(w); low.append(q)
            else: G[g].append(boards([(p+Z*.03,p+Z*zt,.158,.022,n)]))
        for g in range(groups):
            bm=new(); [merge(bm,x) for x in G[g]]
            for z in(.35,1.55): board(bm,a.lerp(b,g/groups)-V(n)*.04+Z*z,a.lerp(b,(g+1)/groups)-V(n)*.04+Z*z,.09,.045,n)
            if door==g: # Z brace shows where the door is
                c0,c1=a.lerp(b,g/groups+.03),a.lerp(b,(g+1)/groups-.03); o=V(n)*.025
                for p,q in((c0+Z*.3,c1+Z*.3),(c0+Z*1.6,c1+Z*1.6),(c0+Z*.36,c1+Z*1.54)): board(bm,p+o,q+o,.1,.022,n)
            P.append((obj('p',bm,'wood'),False))
        bm=new(); [merge(bm,x) for x in low]; P.append((obj('p',bm,'wood'),False))
    gab=lambda f:Ht+PK*(1-abs(f-.5)*2)
    side((-W,-D,0),(W,-D,0),(0,-1,0),lambda f:Ht,3,1); side((W,D,0),(-W,D,0),(0,1,0),lambda f:Ht,3)
    side((W,-D,0),(W,D,0),(1,0,0),gab,2); side((-W,D,0),(-W,-D,0),(-1,0,0),gab,2)
    for s in(-1,1): # roof boards run along x and overlap
        for h in(0,1):
            rows=[]
            for i in range(7):
                f=(i+.5)/7; y=s*(D+.16)*(1-f); z=Ht+PK*(1-(1-f)*(D+.16)/D)+.05+.012*(i%2); n=V((0,s*PK,D)).normalized(); x0=-W-.14 if h==0 else .02; x1=-.02 if h==0 else W+.14; rows.append(((x0,y,z),(x1,y,z),.205,.024,n))
            P.append((obj('p',boards(rows),'wood'),False))
    out('shed',P)
shed()
# bricks: 2 m of wall, broken along the joints
def wall():
    CH,BW,T,CO=.075,.215,.22,12; tile=14*CH; HW=1.0; cells={}
    for c in range(CO):
        x=-HW-(BW/2 if c%2 else 0); 
        while x<HW-1e-6: a,b=max(x,-HW),min(x+BW,HW); cells[(c,round(a,4))]=(a,b); x+=BW
    seeds=[(rnd.uniform(-.9,.9)*1.0,rnd.uniform(.08,.85)) for _ in range(40)]; pick=[]
    for s in seeds:
        if all((s[0]-p[0])**2+((s[1]-p[1])*1.3)**2>.34**2 for p in pick): pick.append(s)
    G={}
    for (c,k),(a,b) in cells.items():
        m=((a+b)/2,(c+.5)*CH); i=min(range(len(pick)),key=lambda i:(pick[i][0]-m[0])**2+(pick[i][1]-m[1])**2); G.setdefault('low' if c==0 else i,[]).append((a,b,c))
    def mesh(cl):
        bm=new(); L=bm.loops.layers.uv.active
        for a,b,c in cl:
            o=[wob(.003) for _ in range(2)]; z0,z1=c*CH,(c+1)*CH; q=[V((a,-T/2+o[0],z0)),V((b,-T/2+o[0],z0)),V((b,T/2+o[1],z0)),V((a,T/2+o[1],z0))]; lo=[bm.verts.new(p) for p in q]; hi=[bm.verts.new(p+V((0,0,CH))) for p in q]
            for i,f in enumerate([lo[::-1],hi]+[[lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]] for i in range(4)]):
                f=bm.faces.new(f)
                for l in f.loops:
                    p=l.vert.co; l[L].uv=((p.x+ (0 if i in(0,1,2,4) else p.y))/tile, (p.z if i>1 else p.y+ .5*CH)/tile)
        return bm
    out('wall',[(obj('p',mesh(v),'brick'),k=='low') for k,v in G.items()])
wall()
# painted metal -------------------------------------------------------
ATL=dict(cream=(0,.5,.5),sign=(.5,.5,.5),steel=(0,.25,.25),black=(.25,.25,.25),orange=(0,0,.25),white=(.25,0,.25),red=(.5,.25,.25))
def at(reg,u,v): x,y,s=ATL[reg]; k=.012*s; return x+k+(s-2*k)*(u%1.0001),y+k+(s-2*k)*(v%1.0001)
def pbox(bm,c,d,reg,rot=None):
    L=bm.loops.layers.uv.active; c=V(c); d=V(d)/2; r=rot or M.Identity(3); vs={}
    for s in((x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)): vs[s]=bm.verts.new(c+r@V((s[0]*d.x,s[1]*d.y,s[2]*d.z)))
    for ax in range(3):
        for sg in(-1,1):
            u,w=[i for i in range(3) if i!=ax]; q=[]
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): k=[0,0,0]; k[ax]=sg; k[u]=a; k[w]=b; q.append(tuple(k))
            if (ax==1)!=(sg<0): q=q[::-1]
            f=bm.faces.new([vs[k] for k in q])
            for l,k in zip(f.loops,q): l[L].uv=at(reg,(k[u]+1)/2,(k[w]+1)/2)
def lathe(bm,prof,n=20): # prof rows (r,z,region)
    L=bm.loops.layers.uv.active; R=[[bm.verts.new((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for i in range(n)] for r,z,_ in prof]; zs=[p[1] for p in prof]
    for k in range(len(prof)-1):
        for i in range(n):
            f=bm.faces.new([R[k][i],R[k][(i+1)%n],R[k+1][(i+1)%n],R[k+1][i]]); f.smooth=True
            for l,(u,v) in zip(f.loops,((i,k),(i+1,k),(i+1,k+1),(i,k+1))): l[L].uv=at(prof[k][2],u/n*.999,(zs[v]-zs[0])/(zs[-1]-zs[0]+1e-6)*.999)
def cone():
    bm=new(); pbox(bm,(0,0,.02),(.38,.38,.04),'orange'); r=lambda z:.142-.112*(z-.04)/.68
    lathe(bm,[(r(z),z,g) for z,g in((.04,'orange'),(.3,'white'),(.44,'orange'),(.52,'white'),(.6,'orange'),(.72,'orange'))]+[(.022,.72,'orange'),(.02,.6,'orange')]); o=obj('p',bm,'paint'); out('cone',[(o,False)])
cone()
def sign():
    lo=new(); pbox(lo,(0,0,.09),(.05,.035,.18),'steel'); hi=new(); pbox(hi,(0,0,1.29),(.05,.035,2.22),'steel'); L=hi.loops.layers.uv.active
    pbox(hi,(0,-.024,2.0),(.6,.006,.75),'steel'); n=len(hi.verts); q=[hi.verts.new(p) for p in((-.3,-.029,1.625),(.3,-.029,1.625),(.3,-.029,2.375),(-.3,-.029,2.375))]; f=hi.faces.new(q)
    for l,u in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[L].uv=at('sign',*(.999*x for x in u))
    out('sign',[(obj('p',lo,'paint'),True),(obj('p',hi,'paint'),False)])
sign()
def mailbox(): # American kerb mailbox, dark post
    lo=new(); pbox(lo,(0,0,.1),(.1,.1,.2),'black'); hi=new(); pbox(hi,(0,0,.6),(.1,.1,.8),'black'); pbox(hi,(0,-.12,.97),(.1,.5,.05),'black'); bx=new(); L=bx.loops.layers.uv.active
    w,h,n=.1,.12,10; pr=[(-w,1.0),(w,1.0)]+[(w*math.cos(math.pi*i/n),1.0+h+w*math.sin(math.pi*i/n)) for i in range(n+1)]
    a=[bx.verts.new((x,-.42,z)) for x,z in pr]; b=[bx.verts.new((x,.12,z)) for x,z in pr]
    for q in(a,b[::-1]):
        f=bx.faces.new(q)
        for l in f.loops: l[L].uv=at('black',l.vert.co.x*2+.5,(l.vert.co.z-1)*2)
    for i in range(len(pr)):
        j=(i+1)%len(pr); f=bx.faces.new([a[j],a[i],b[i],b[j]]); f.smooth=i>1
        for l,u in zip(f.loops,((.9,0),(0,0),(0,.9),(.9,.9))): l[L].uv=at('black',*u)
    pbox(bx,(0,-.425,1.12),(.03,.02,.03),'steel'); pbox(bx,(.108,-.1,1.2),(.01,.02,.2),'red'); pbox(bx,(.108,-.14,1.28),(.01,.1,.05),'red')
    out('mailbox',[(obj('p',lo,'paint'),True),(obj('p',hi,'paint'),False),(obj('p',bx,'paint'),False)])
mailbox()
def door(): # sectional garage door 2.7 x 2.12, pieces come off already bent
    W,HH,n=2.7,.53,24; P=[]; flat=[]
    def sect(k,x0,x1,bend):
        bm=new(); L=bm.loops.layers.uv.active; nx=max(4,round((x1-x0)/W*n)); ny=6; pw=W/4
        def z(x,y):
            u=((x+W/2)%pw)/pw; v=y/HH; e=min(u,1-u)*pw/.055,min(v,1-v)*HH/.09; return 0 if min(e)<1 else .018
        xs=[x0+(x1-x0)*i/nx for i in range(nx+1)]; ys=[0,.008,.085,.1,HH/2,HH-.1,HH-.085,HH-.008][:]; ys=[0,.07,.1,HH/2,HH-.1,HH-.07,HH-.006]
        for sd in(0,1):
            g=[[None]*len(ys) for _ in xs]
            for i,x in enumerate(xs):
                for j,y in enumerate(ys):
                    d=-(z(x,y) if sd==0 else -.035); t=(x-(x0+x1)/2)/(x1-x0)*2
                    if bend: d+=bend*(.22*(1-t*t)+.05*math.sin(t*5+k)*(y/HH))
                    g[i][j]=bm.verts.new((x,d,k*HH+y+(bend*.03*math.sin(t*4+k) if bend else 0)))
            for i in range(nx):
                for j in range(len(ys)-1):
                    q=[g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]]; f=bm.faces.new(q if sd==0 else q[::-1]); f.smooth=bool(bend)
                    for l in f.loops: 
                        ii=[a for a in range(nx+1) if l.vert in g[a]][0]; jj=g[ii].index(l.vert); l[L].uv=at('cream',(xs[ii]+W/2)/W*.999,(k*HH+ys[jj])/(4*HH)*.999)
        return obj('p',bm,'paint')
    for k in range(4):
        flat.append(sect(k,-W/2,W/2,0)); c=rnd.choice((-.35,.3,.1)); P+= [(sect(k,-W/2,c,rnd.choice((-1,1))),False),(sect(k,c,W/2,rnd.choice((-1,1,.6))),False)]
    out('door',P,join('w',flat,False))
door()
# scanned models ------------------------------------------------------
def scan(n,want=None,drop=()):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=SRC+n+'/'+n+'.gltf'); N=[o for o in bpy.data.objects if o not in a]; R={}
    for o in N:
        if o.type=='MESH' and (want is None or o.name.split('.')[0] in want): 
            if o.name.split('.')[0].endswith('_lid'): o.rotation_mode='XYZ'; o.rotation_euler=(0,0,0); o.location=(.5,0,0); bpy.context.view_layer.update()
            bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
            if drop: bmesh.ops.delete(bm,geom=[f for f in bm.faces if any(d in o.data.materials[f.material_index].name for d in drop)],context='FACES')
            for f in bm.faces: f.material_index=0
            R[o.name.split('.')[0]]=(bm,o.data.materials[0])
    for o in N: bpy.data.objects.remove(o)
    return R
def small(o,tris):
    n=sum(len(p.vertices)-2 for p in o.data.polygons)
    if n>tris: m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/n; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me
    return o
def centre(bm): x=[v.co.x for v in bm.verts]; y=[v.co.y for v in bm.verts]; z=min(v.co.z for v in bm.verts); bmesh.ops.translate(bm,verts=bm.verts,vec=(-(min(x)+max(x))/2,-(min(y)+max(y))/2,-z))
def cut(o,p,n): # both sides, closed and a little rough
    r=[]
    for s in(1,-1):
        bm=bmesh.new(); bm.from_mesh(o.data); g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=p,plane_no=V(n)*s,clear_outer=True); e=[x for x in g['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]; bmesh.ops.holes_fill(bm,edges=e,sides=0)
        for v in g['geom_cut']:
            if isinstance(v,bmesh.types.BMVert): v.co+=V(n)*(.02*math.sin(v.co.x*90+v.co.y*70))
        r.append(obj('p',bm,o.data.materials[0]))
    return r # part below the plane, part above
def one(kind,src,tris,k=1,rot=None,want=None):
    bm,m=list(scan(src,want).values())[0]
    if rot: bm.transform(rot)
    centre(bm); bm.transform(M.Scale(k,4)); o=small(obj('p',bm,m),tris); out(kind,[(o,False)]); return o
one('barrel','barrel_03',1100); one('bag','trashbag',1100,1.25); one('box','cardboard_box_01',900,1.15); one('jersey','concrete_road_barrier',1800,1.35); one('tyre','old_tyre',1100,1.05,M.Rotation(math.pi/2,4,'X'))
R=scan('metal_trash_can',('metal_trash_can','metal_trash_can_lid')); (b,m),(l,_)=R['metal_trash_can'],R['metal_trash_can_lid']; bmesh.ops.translate(b,verts=b.verts,vec=(-.5,0,0)); centre(l); bmesh.ops.translate(l,verts=l.verts,vec=(0,0,.855)); out('bin',[(small(obj('p',b,m),1500),False),(small(obj('p',l,m),500),False)])
bm,m=list(scan('fire_hydrant',('fire_hydrant',)).values())[0]; centre(bm); bm.transform(M.Scale(1.05,4)); lo,hi=cut(small(obj('q',bm,m),2400),(0,0,.1),(0,0,1)); out('hydrant',[(lo,True),(hi,False)])
bm,m=list(scan('street_lamp_01',None,('glass','bulb')).values())[0]; centre(bm); o=small(obj('q',bm,m),4200); lo,r=cut(o,(0,0,.42),(0,0,1)); mid,hd=cut(r,(0,0,3.0),(0,0,1)); out('lamp',[(lo,True),(join('p',[mid,hd]),False)])
bm,m=list(scan('painted_wooden_bench').values())[0]; centre(bm); bm.transform(M.Scale(1.25,4)); o=obj('q',bm,m); a,b=cut(o,(.12,0,0),(1,.1,.15)); a1,a2=cut(a,(0,0,.5),(.1,0,1)); b1,b2=cut(b,(0,0,.5),(-.1,0,1)); out('bench',[(x,False) for x in(a1,a2,b1,b2)])
# loose chips shared by everything
for i in range(3):
    bm=new(); L=rnd.uniform(.22,.42); board(bm,(0,0,0),(0,0,L),.035,.012,(0,1,0),jag(3,.035,.03),jag(3,.035,.09)); o=obj('chipwood.'+str(i+1),bm,'wood'); DONE.append(o)
    bm=new(); bmesh.ops.create_cube(bm,size=1); k=(.11,.1,.07)
    for v in bm.verts: v.co=V([c*s*rnd.uniform(.6,1.1) for c,s in zip(v.co,k)])
    uv=bm.loops.layers.uv.active
    for f in bm.faces:
        for l in f.loops: l[uv].uv=(l.vert.co.x*2+l.vert.co.y*2+.1*i,l.vert.co.z*1+.03)
    DONE.append(obj('chipbrick.'+str(i+1),bm,'brick'))
J={}
for o in bpy.data.objects: o.select_set(o in DONE)
for o in DONE:
    me=o.data; me.name=o.name; me.transform(M.Scale(S,4)); me.validate(); c=[v.co for v in me.vertices]; lo=[min(v[i] for v in c) for i in range(3)]; hi=[max(v[i] for v in c) for i in range(3)]
    J[o.name]=dict(c=[round((a+b)/2,4) for a,b in zip(lo,hi)],s=[round(b-a,4) for a,b in zip(lo,hi)],m=me.materials[0].name.split('.')[0],t=sum(len(p.vertices)-2 for p in me.polygons))
json.dump(J,open(H+'/art/props/parts.json','w'),indent=0)
for i in bpy.data.images: # colour stays 1024, the rest is halved, or the file is over the upload limit
    if i.size[0]>512 and i.colorspace_settings.name!='sRGB' and 'brick' not in i.name: i.scale(512,512)
bpy.ops.export_scene.gltf(filepath=OUT+'props.glb',use_selection=True,export_yup=True,export_image_format='JPEG',export_jpeg_quality=84)
for n,q in J.items():
    if 'whole' in n: print('@@',n,[round(x/S,2) for x in q['s']],q['t'],'pieces',sum(1 for k in J if k.startswith(n[:-5]))-1,q['m'])
print('@@ size',os.path.getsize(OUT+'props.glb')>>10,'KB',len(J))
# picture: whole in front, pieces pushed apart behind
x=0; Sc=bpy.context.scene
for o in bpy.data.objects:
    if o not in DONE: o.hide_render=True
KS=[n[:-6] for n in J if n.endswith('.whole')]
for i,k in enumerate(KS):
    w=J[k+'.whole']['s'][0]; X=(i%6)*13; Y=(i//6)*22
    for o in DONE:
        if o.name.split('.')[0]==k:
            o.location=(X,Y,0)
            if not o.name.endswith('whole'): c=J[o.name]['c']; o.location=(X+c[0]*.35,Y+9+c[1]*.6,c[2]*.35)
    x=max(x,X)
l=bpy.data.lights.new('s','SUN'); l.energy=3.5; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.8,.2,.5); Sc.collection.objects.link(lo); Sc.world=bpy.data.worlds.new('w'); Sc.world.use_nodes=True; Sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.66,1)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=82; co=bpy.data.objects.new('c',c); co.location=(33,-60,62); co.rotation_euler=(.95,0,0); Sc.collection.objects.link(co); Sc.camera=co
co.location=V((33,30,4))+co.rotation_euler.to_matrix()@V((0,0,120)); c.clip_end=400
I=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]; Sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in I else 'BLENDER_EEVEE_NEXT'
Sc.render.resolution_x,Sc.render.resolution_y=1800,1350; Sc.render.image_settings.file_format='JPEG'; Sc.render.filepath=H+'/art/props/sheet.jpg'; bpy.ops.render.render(write_still=True)
