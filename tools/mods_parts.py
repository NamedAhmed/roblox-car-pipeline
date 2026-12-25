# sh tools/bl.sh tools/mods_parts.py   makes every bolt-on part once, in studs, origin on its mounting point. Out: art/mods/parts.glb, parts.json, pictures
# Names are Part__Material. Blender front is -Y, left is +X. Rims: outer face toward -X (Roblox right-hand side), turned round for the left.
import bpy,bmesh,json,os,math,mathutils,sys
V=mathutils.Vector; pi=math.pi; sin,cos=math.sin,math.cos
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/art/mods/'; os.makedirs(R,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
P={}
def bmof(name): return P.setdefault(name,bmesh.new())
def grid(name,rows,closeu=False,closev=False,flip=False): # rows of points to quads
    b=bmof(name); G=[[b.verts.new(p) for p in r] for r in rows]; n,m=len(G),len(G[0])
    for i in range(n if closeu else n-1):
        for j in range(m if closev else m-1):
            q=[G[i][j],G[(i+1)%n][j],G[(i+1)%n][(j+1)%m],G[i][(j+1)%m]]
            try: b.faces.new(q[::-1] if flip else q)
            except ValueError: pass
    return G
def cap(name,ring,flip=False):
    try: bmof(name).faces.new(ring[::-1] if flip else ring)
    except ValueError: pass
def lathe(name,prof,n=64,closed=True): # prof: (outward x, radius)
    return grid(name,[[V((-x,-r*sin(a),r*cos(a))) for x,r in prof] for a in[2*pi*i/n for i in range(n)]],True,closed)
def loft(name,secs,closed=True,caps=True):
    G=grid(name,secs,False,closed)
    if caps: cap(name,G[0]); cap(name,G[-1],True)
    return G
def box(name,c,s,bev=.02,rot=None):
    x,y,z=[q/2 for q in s]; e=min(bev,x*.9,y*.9,z*.9); b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=s,verts=b.verts)
    if e>0: bmesh.ops.bevel(b,geom=b.edges[:],offset=e,segments=2,profile=.6,affect='EDGES')
    M=mathutils.Matrix.Translation(c)@(rot.to_matrix().to_4x4() if rot else mathutils.Matrix.Identity(4)); b.transform(M); add(name,b)
def add(name,b):
    m=bpy.data.meshes.new('t'); b.to_mesh(m); b.free(); bmof(name).from_mesh(m); bpy.data.meshes.remove(m)
def tube(name,a,b,r,n=12,r2=None):
    a,b=V(a),V(b); q=(b-a).to_track_quat('Z','Y'); r2=r if r2 is None else r2
    loft(name,[[p+q@V((k*cos(2*pi*i/n),k*sin(2*pi*i/n),0)) for i in range(n)] for p,k in((a,r),(b,r2))])
def path(name,pts,r,n=10):
    S=[]; pts=[V(p) for p in pts]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); q=d.to_track_quat('Z','Y'); S.append([p+q@V((r*cos(2*pi*k/n),r*sin(2*pi*k/n),0)) for k in range(n)])
    loft(name,S)
def arc(c,r,a0,a1,n): return [(c[0]+r*cos(a0+(a1-a0)*i/n),c[1]+r*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]

# ---- tyre: radius 1.064, 1.0 wide
RT,W=1.064,.5
def tyre():
    n=96; rows=[]
    pr=[(-.36,.70),(-.43,.72),(-.475,.80),(-.49,.88),(-.485,.96),(-.455,1.015),(-.42,1.043)]
    tread=[]
    for a,b in((-.40,-.27),(-.235,-.095),(-.06,.06),(.095,.235),(.27,.40)): tread+=[(a,1.02),(a+.005,1.06),(b-.005,1.06),(b,1.02)]
    pr=pr+tread+[(-x,r) for x,r in pr[::-1]]+[(.40,.93),(-.40,.93)]
    pr[len(pr)//2]=pr[len(pr)//2]
    for i in range(n):
        a=2*pi*i/n; row=[]
        for x,r in pr:
            ax=abs(x)
            if ax>.26 and r>1.0 and i%4==0: r-=.014       # cuts between the shoulder blocks
            t=a+(.05*ax if r>1.0 else 0)            # and they sweep back a little
            row.append(V((-x,-r*sin(t),r*cos(t))))
        rows.append(row)
    grid('Tyre__Rubber',rows,True,True)
tyre()
# ---- rims: edge radius .80, tyre bead hidden behind the flange
def barrel(name,dish,lipname=None):
    lip=[(.505,.70),(.50,.785),(.515,.80),(.535,.795),(.54,.78),(.525,.765),(.50,.755),(.47,.745),(.5-dish,.725),(.5-dish-.02,.71)]
    back=[(-.30,.70),(-.47,.74),(-.50,.785),(-.52,.79),(-.50,.70),(-.30,.665),(.5-dish-.03,.69)]
    if lipname: lathe(lipname,lip+[(.5-dish-.02,.70),(.40,.69)],72); lathe(name,[(.5-dish-.02,.712)]+back,56)
    else: lathe(name,lip+back,72)
def spoke(name,ang,st,twist=0,off=0): # st: (radius, half width, face x, thickness)
    S=[]
    for k,(r,w,x,t) in enumerate(st):
        e=min(w*.45,.028); a=ang+twist*(r-st[0][0])
        ring=[(-w,x-t),(-w,x-e),(-w+e,x),(w-e,x),(w,x-e),(w,x-t)]
        S.append([V((-px,-(r*sin(a)+(q+off)*cos(a)),r*cos(a)-(q+off)*sin(a))) for q,px in ring])
    loft(name,S)
def hub(name,x,r=.2,t=.16,nuts=5,capname='Polish',cr=.07):
    lathe(name,[(x-t,.03),(x-t,r+.03),(x-.03,r+.03),(x,r),(x,cr+.02),(x-.03,cr+.01),(x-.03,.01)],40)
    lathe(capname,[(x-.05,.001),(x-.05,cr),(x+.012,cr),(x+.03,cr*.8),(x+.036,.001)],28,False)
    for i in range(nuts):
        a=2*pi*(i+.5)/nuts; c=V((-x,-.135*sin(a),.135*cos(a))); tube(capname,c+V((.02,0,0)),c+V((-.045,0,0)),.024,6)
# 1: eight spokes, deep dish
barrel('Rim1__Rim',.17)
for i in range(8): spoke('Rim1__Rim',2*pi*i/8,[(.14,.075,.27,.13),(.25,.066,.30,.13),(.42,.060,.315,.12),(.58,.062,.315,.11),(.67,.078,.30,.10),(.735,.10,.27,.09)])
hub('Rim1__Rim',.285,.19,.16,4,'Rim1__Polish',.085)
# 2: five wide spokes, polished edge
barrel('Rim2__Rim',.10,'Rim2__Polish')
for i in range(5):
    a=2*pi*i/5
    spoke('Rim2__Rim',a,[(.13,.115,.33,.16),(.24,.10,.355,.16),(.42,.105,.385,.14),(.58,.125,.40,.12),(.68,.15,.395,.10),(.735,.18,.37,.09)])
hub('Rim2__Rim',.34,.2,.18,5,'Rim2__Polish',.07)
# 3: six forged double spokes
barrel('Rim3__Rim',.05)
for i in range(6):
    a=2*pi*i/6
    for o in(-1,1): spoke('Rim3__Rim',a,[(.13,.034,.36,.15),(.26,.032,.395,.15),(.45,.032,.425,.13),(.62,.036,.44,.11),(.73,.05,.435,.10)],0,o*.062)
    spoke('Rim3__Rim',a,[(.16,.04,.32,.09),(.45,.04,.37,.07),(.73,.045,.39,.06)])
hub('Rim3__Rim',.37,.185,.2,5,'Rim3__Dark',.06)
# 4: pressed steel with slots, bright cap and edge
barrel('Rim4__Rim',.12,'Rim4__Polish')
def steel():
    n=96; rad=[.10,.20,.24,.30,.36,.42,.47,.53,.58,.62,.66,.70,.725]; xs=[.27,.27,.30,.325,.33,.325,.31,.295,.285,.285,.30,.32,.33]
    b=bmof('Rim4__Rim')
    for side in(0,-.035):
        G=[[b.verts.new(V((-(x+side),-r*sin(2*pi*i/n),r*cos(2*pi*i/n)))) for r,x in zip(rad,xs)] for i in range(n)]
        for i in range(n):
            for j in range(len(rad)-1):
                hole=(i%12) in range(3,9) and 6<=j<=8
                if hole:
                    continue
                q=[G[i][j],G[(i+1)%n][j],G[(i+1)%n][j+1],G[i][j+1]]; b.faces.new(q if side==0 else q[::-1])
        if side==0: F=G
        else:
            for i in range(n): # walls of the slots
                for j in(6,9):
                    if (i%12) in range(3,9): q=[F[i][j],F[(i+1)%n][j],G[(i+1)%n][j],G[i][j]]; b.faces.new(q)
                if i%12 in(3,9):
                    for j in(6,7,8): b.faces.new([F[i][j],F[i][j+1],G[i][j+1],G[i][j]])
steel()
lathe('Rim4__Polish',[(.26,.17),(.31,.17),(.36,.155),(.40,.12),(.42,.07),(.425,.001)],40,False)
for i in range(5):
    a=2*pi*(i+.5)/5; c=V((-.30,-.215*sin(a),.215*cos(a))); tube('Rim4__Polish',c,c+V((-.045,0,0)),.026,6)
# brakes
lathe('Disc__Steel',[(.03,.27),(.03,.565),(-.03,.565),(-.03,.27)],56); lathe('Disc__Steel',[(.03,.29),(.10,.27),(.12,.25),(.12,.01),(.08,.01),(.0,.25)],40)
for i in range(48): # cooling slots cut across the face, drawn as thin dark ribs on the rim of the disc
    a=2*pi*i/48; box('Disc__Dark',V((0,-.567*sin(a),.567*cos(a))),(.03,.03,.012),0,mathutils.Euler((a,0,0)))
S=[]
for i in range(13):
    a=-.62+1.24*i/12; k=.0 if 0<i<12 else .03; m=.02 if 3<i<9 else 0
    S.append([V((-x,-r*sin(a),r*cos(a))) for x,r in((-.12+k,.40+k),(-.15+k,.44),(-.15+k,.585),(-.10,.635-k),(.10+m,.635-k),(.15+m-k,.585),(.15+m-k,.44),(.12-k,.40+k),(.05,.40+k),(.05,.58),(-.05,.58),(-.05,.40+k))])
loft('Caliper__Caliper',S)

# ---- spoilers, 4.6 wide
def foil(c,t,camber=.05,n=11): # closed section in (y back, z up), leading edge at -c/2
    up=[];lo=[]
    for i in range(n+1):
        u=(1-cos(pi*i/n))/2; th=5*t*(.2969*math.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1036*u**4); m=-camber*4*u*(1-u); up.append((c*(u-.5),m*c+th*c)); lo.append((c*(u-.5),m*c-th*c))
    return up+lo[-2:0:-1]
def wing(name,half,c,t,z,y,tilt,n=14,rise=0):
    S=[]; f=foil(c,t)
    for i in range(n+1):
        x=half*(1-2*i/n); S.append([V((x,y+a*cos(tilt)+b*sin(tilt),z+rise*(1-(x/half)**2)-(-a*sin(tilt))*1+b*cos(tilt))) for a,b in f])
    loft(name,S)
def loop(): # painted, both ends come down to the lid
    h,w,r=.62,2.3,.42; pts=[(w+.06,-.03),(w+.045,.08)]+[(w-r+r*cos(a)+.03*(1-i/6),h-r+r*sin(a)) for i,a in[(i,pi/2*i/6) for i in range(7)]]
    pts+=[(w-r-(w-r)*2*i/12,h+.05*(1-(1-2*i/12)**2)) for i in range(1,12)]; pts+=[(-x,z) for x,z in pts[:9][::-1]]; S=[]
    for i,(x,z) in enumerate(pts):
        a=V((*pts[max(0,i-1)],)); b=V((*pts[min(len(pts)-1,i+1)],)); d=(b-a).normalized(); nx,nz=d.y,-d.x # outward from the loop
        k=min(1,max(0,z/h)); c=1.15-.38*k; th=.12+.04*(1-k); y=.12*k
        S.append([V((x+nx*q,y+p*1.0,z+nz*q+(.10*p if k>.95 else 0))) for p,q in foil(c,th,.0)])
    loft('Spoiler1__Paint',S)
loop()
def plate(name,x,poly,t,bev=.012): # flat plate in the y z plane
    b=bmof(name); A=[V((x-t/2,p[0],p[1])) for p in poly]; B=[V((x+t/2,p[0],p[1])) for p in poly]; G=[[b.verts.new(p) for p in A],[b.verts.new(p) for p in B]]; n=len(poly)
    b.faces.new(G[0][::-1]); b.faces.new(G[1])
    for i in range(n): b.faces.new([G[0][i],G[0][(i+1)%n],G[1][(i+1)%n],G[1][i]])
# 2: low wing on two short stands
wing('Spoiler2__Paint',2.3,.78,.12,.50,.05,.14,14,.03)
for s in(-1,1):
    plate('Spoiler2__Dark',s*1.35,[(-.34,0),(.30,0),(.30,.05),(.24,.44),(-.12,.47),(-.18,.42),(-.34,.05)],.07); box('Spoiler2__Dark',V((s*1.35,-.02,.015)),(.26,.80,.04),.012)
    e=[(-.42,.40),(.40,.44),(.46,.52),(.46,.68),(.38,.72),(-.30,.60),(-.42,.52)]; plate('Spoiler2__Dark',s*2.31,e,.035)
# 3: tall carbon wing
wing('Spoiler3__Carbon',2.55,.86,.11,1.10,.12,.17,14,0); wing('Spoiler3__Carbon',2.55,.26,.10,1.27,.60,.55,14,0)
for s in(-1,1):
    e=[(-.36,.92),(.66,.88),(.80,.98),(.80,1.42),(.70,1.48),(.30,1.40),(-.36,1.18)]; plate('Spoiler3__Carbon',s*2.565,e,.03)
    for d in(0,): # stands: two rails with braces, so light shows through
        x=s*1.05
        plate('Spoiler3__Steel',x,[(-.42,0),(-.30,0),(-.02,1.00),(-.14,1.03)],.05); plate('Spoiler3__Steel',x,[(.24,0),(.38,0),(.32,1.04),(.20,1.04)],.05)
        for z,y0,y1 in((.02,-.42,.38),(.34,-.32,.36),(.66,-.23,.34),(.96,-.15,.32)): plate('Spoiler3__Steel',x,[(y0+.03,z),(y1-.03,z),(y1-.03,z+.07),(y0+.05,z+.07)],.05)
        box('Spoiler3__Dark',V((x,0,.012)),(.30,.98,.036),.012)
        for y in(-.36,.36):
            for q in(-.1,.1): tube('Spoiler3__Polish',(x+q,y,.02),(x+q,y,.055),.028,6)
# ---- front lip, 4.7 wide. Origin: middle of the bumper's lower front edge. sweep .34 at the ends
def lip():
    n=28; S=[]
    for i in range(n+1):
        u=1-2*i/n; x=2.35*u; f=-.30+.30*abs(u)**3.2+.12*u*u; e=max(0,(abs(u)-.86)/.14); up=.0+.16*e*e; bk=.75-.25*abs(u)
        S.append([V((x,f,-.035+up)),V((x,f+.03,-.008+up)),V((x,f+.12,.0+up)),V((x,bk,.0+up*.4)),V((x,bk,-.05+up*.4)),V((x,f+.12,-.062+up)),V((x,f+.03,-.055+up))])
    loft('Lip__Carbon',S)
    for x in(-1.25,1.25): box('Lip__Dark',V((x,.02,-.075)),(.05,.42,.05),.01)
lip()
# ---- side skirt, 6.2 long. Origin: outer lower edge of the sill, right side is -X
def skirt():
    n=30; S=[];B=[]
    for i in range(n+1):
        u=1-2*i/n; y=3.1*u; e=max(0,(abs(u)-.80)/.20); e=e*e*(3-2*e); o=.10*e; h=.52-.10*e; zb=.0
        S.append([V((-x,y,z)) for x,z in((-.05,h),(.10,h),(.155+o*.2,h-.05),(.165+o*.5,h*.55),(.20+o,.10),(.21+o,.02),(.16+o,-.01),(-.05,-.01))])
        B.append([V((-x,y,z)) for x,z in((-.05,-.012),(.24+o*1.3,-.012+.05*e),(.265+o*1.3,-.03+.05*e),(.24+o*1.3,-.05+.05*e),(-.05,-.05))])
    loft('Skirt__Paint',S); loft('Skirt__Carbon',B)
skirt()
# ---- diffuser, 2.8 wide. Origin: lower rear edge of the bumper
def diffuser():
    S=[]
    for i in range(13):
        u=i/12; y=-1.25+1.65*u; z=-.14+.10*u*u+.015; S.append([V((1.4,y,z)),V((-1.4,y,z)),V((-1.4,y,z-.045)),V((1.4,y,z-.045))])
    loft('Diffuser__Carbon',S)
    for x in(-1.385,-.83,-.28,.28,.83,1.385):
        t=.03; plate('Diffuser__Carbon',x,[(-.95,-.14),(.38,-.06),(.40,-.10),(.34,-.30),(.18,-.345),(-.55,-.27)],t)
diffuser()
# ---- exhaust tip: radius .19, rolled edge. Origin: centre of the old pipe's end, pointing back
def spin(name,prof,n=40): # (y, r)
    grid(name,[[V((r*sin(a),y,r*cos(a))) for y,r in prof] for a in[2*pi*i/n for i in range(n)]],True,False)
spin('Tip__Polish',[(-.55,.150),(-.52,.172),(-.05,.176),(.16,.190),(.215,.196),(.235,.190),(.235,.176),(.21,.168),(.10,.166),(-.02,.165)])
spin('Tip__Dark',[(-.02,.165),(-.10,.150),(-.10,.001)])
# ---- roof rack: 3.8 wide, 3.4 long. Origin: roof surface, middle
for s in(-1,1):
    path('Rack__Dark',[(s*1.72,-1.62,.30),(s*1.78,-1.45,.33),(s*1.78,1.45,.33),(s*1.72,1.62,.30)],.045,10)
    for y in(-1.05,1.05): box('Rack__Dark',V((s*1.86,y,.02)),(.16,.34,.24),.04); box('Rack__Dark',V((s*1.80,y,.20)),(.10,.18,.26),.03)
for y in(-1.05,1.05):
    S=[[V((x,y+a,.215+b)) for a,b in foil(.26,.22,0,7)] for x in(1.84,-1.84)]; loft('Rack__Steel',S)
for x in(-1.35,-.81,-.27,.27,.81,1.35): box('Rack__Steel',V((x,0,.295)),(.16,2.95,.035),.012)
for y in(-1.62,1.62): path('Rack__Dark',[(1.72,y,.30),(-1.72,y,.30)],.04,10)
S=[]
for z,y in((.10,-1.80),(.20,-1.735),(.33,-1.67)): S.append([V((x,y,z)) for x in[1.5-3*i/10 for i in range(11)]])
G=grid('Rack__Dark',S); grid('Rack__Dark',[[p+V((0,.025,0)) for p in r] for r in S],flip=True)
# ---- bonnet scoop: 1.7 wide, 2 long. Origin: bonnet surface under its middle, mouth forward
def scoop():
    n=18; S=[]
    def ring(w,h,y,lean=0,ins=0):
        r=[]
        for i in range(n+1):
            u=1-2*i/n; k=1-abs(u)**4.5; r.append(V((w*u*(1-.10*k),y+lean*k,-.07+(h+.07)*k**.75-ins)))
        return r
    for t in range(13):
        u=t/12; h=.40*(1-u**2.2)+.0; w=.85-.22*u*u; S.append(ring(w,h,-.95+1.95*u,-.10*(1-u)))
    grid('Scoop__Paint',S)
    o=S[0]; mid=V((0,-.93,.12)); inn=[V((p.x*.90,p.y+.02,max(-.07,(p.z-.045) if p.z>0 else p.z))) for p in o]; deep=[p+V((0,.55,-.02)) for p in inn]
    grid('Scoop__Paint',[inn,o]); grid('Scoop__Dark',[deep,inn]); cap('Scoop__Dark',[bmof('Scoop__Dark').verts.new(p) for p in deep])
    b=[V((p.x,p.y,-.03+.0)) for p in inn]
    for z in(.10,.21): tube('Scoop__Dark',(.70,-.86,z),(-.70,-.86,z),.012,6)
scoop()
# ---- tow hook: origin on the valance, pointing forward (-Y)
tube('Hook__Hook',(0,.12,0),(0,-.30,0),.045,14)
def ringat(name,c,R1,r,sq=1.0,n=32,m=10): grid(name,[[V((c[0]+r*sq*sin(2*pi*j/m),c[1]+(R1+r*cos(2*pi*j/m))*cos(2*pi*i/n),c[2]+(R1+r*cos(2*pi*j/m))*sin(2*pi*i/n))) for j in range(m)] for i in range(n)],True,True)
ringat('Hook__Hook',(0,-.46,0),.135,.042,.8); lathe_=0
tube('Hook__Dark',(0,.02,0),(0,-.03,0),.085,18)
# ---- number plate 1.18 x .59, facing back (+Y). Raised edge
def rrect(w,h,r,y,k=5): return [V((x,y,z)) for cx,cz,a in((w-r,h-r,0),(-w+r,h-r,pi/2),(-w+r,-h+r,pi),(w-r,-h+r,3*pi/2)) for x,z in arc((cx,cz),r,a,a+pi/2,k)]
S=[rrect(.59,.295,.05,-.012),rrect(.59,.295,.05,.012),rrect(.582,.287,.045,.018),rrect(.572,.277,.038,.018),rrect(.566,.271,.034,.010)]
G=grid('Plate__Plate',S,False,True); cap('Plate__Plate',G[-1]); cap('Plate__Plate',G[0],True)

# ---- bull bar: 3.6 wide. Origin: nose of the bumper, on the middle line, half way up. Front is -Y
for s in(-1,1): path('Bull__Steel',[(s*.75,.10,-.55),(s*.75,-.34,-.45),(s*.75,-.38,.35),(s*.62,-.22,.72)],.062,10); path('Bull__Steel',[(s*.75,-.36,.05),(s*1.5,-.20,.05),(s*1.8,.15,.0)],.05,10)
path('Bull__Steel',[(-.62,-.22,.72),(.62,-.22,.72)],.062,10); path('Bull__Steel',[(-.75,-.37,.30),(.75,-.37,.30)],.05,10); box('Bull__Dark',V((0,-.24,-.42)),(1.4,.05,.34),.02)
# ---- roof lamps: 2.6 wide. Origin: roof surface near its front edge
path('Lamps__Dark',[(-1.35,.1,.0),(-1.28,0,.16),(1.28,0,.16),(1.35,.1,.0)],.045,10)
for x in(-.93,-.31,.31,.93):
    loft('Lamps__Dark',[[V((x+r*cos(2*pi*i/20),y,.36+r*sin(2*pi*i/20))) for i in range(20)] for y,r in((.16,.10),(.05,.22),(-.12,.25))])
    loft('Lamps__Lamp',[[V((x+r*cos(2*pi*i/20),y,.36+r*sin(2*pi*i/20))) for i in range(20)] for y,r in((-.115,.22),(-.15,.16))])
KEEP=list({k.split('__')[0] for k in P})
J={}
def smooth(o,ang=35):
    o.data.shade_smooth(); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); 
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(False)
for k,b in P.items():
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4); bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); bmesh.ops.triangulate(b,faces=b.faces)
    uv=b.loops.layers.uv.new('UV')
    for f in b.faces:
        n=f.normal; ax=max(range(3),key=lambda i:abs(n[i]))
        for l in f.loops: c=l.vert.co; l[uv].uv=((c.y,c.z),(c.x,c.z),(c.x,c.y))[ax][0]/.36,((c.y,c.z),(c.x,c.z),(c.x,c.y))[ax][1]/.36
    m=bpy.data.meshes.new(k); b.to_mesh(m); lo=[min(v.co[i] for v in m.vertices) for i in range(3)]; hi=[max(v.co[i] for v in m.vertices) for i in range(3)]; c=[(a+q)/2 for a,q in zip(lo,hi)]
    m.transform(mathutils.Matrix.Translation([-q for q in c])); o=bpy.data.objects.new(k,m); o.location=c; bpy.context.scene.collection.objects.link(o); smooth(o); J[k]=dict(c=c,s=[a-q for a,q in zip(hi,lo)],t=len(m.polygons))
json.dump(J,open(R+'parts.json','w'),indent=0); print('TRIS',{k:v['t'] for k,v in J.items()})
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=R+'parts.glb',export_format='GLB',use_selection=True,export_materials='NONE',export_animations=False,export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=R+'parts.blend')
