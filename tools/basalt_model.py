# Basalt: original armoured night car. blender -b --python tools/basalt_model.py -- outdir [px]
# Metres, front -Y, left +X, road z 0. Every plate is a separate object, named for the damage system.
import bpy,sys,math,mathutils
V=mathutils.Vector; out=sys.argv[sys.argv.index('--')+1]; pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
def mat(n,c,r,m=0,e=0):
    q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    return q
M=dict(plate=mat('plate',(.30,.30,.31),.42),dark=mat('dark',(.035,.035,.04),.6),glass=mat('glass',(.01,.012,.015),.06),metal=mat('metal',(.22,.22,.23),.3,.8),tyre=mat('tyre',(.02,.02,.02),.75),lamp=mat('lamp',(1,.93,.8),.3,0,5))
def obj(n,v,f,m,bev=0,thick=0,smooth=False):
    d=bpy.data.meshes.new(n); d.from_pydata([tuple(p) for p in v],[],f); d.materials.append(M[m]); o=bpy.data.objects.new(n,d); C.objects.link(o)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-4); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    if thick: q=o.modifiers.new('s','SOLIDIFY'); q.thickness=thick; q.offset=0; q.use_even_offset=True
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=2; q.limit_method='ANGLE'; q.angle_limit=.3; q.harden_normals=True
    if bev or smooth: [setattr(p,'use_smooth',True) for p in d.polygons]
    return o
flip=lambda p:(-p[0],p[1],p[2])
def loft(n,rows,m='plate',mode='pair',bev=.007,thick=.026,ends=False): # rows of points. pair: left and right copies. mid: both halves in one object, row 0 on the centre line
    w=len(rows[0]); F=[(i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j) for i in range(len(rows)-1) for j in range(w-1)]; P=[p for r in rows for p in r]
    if ends: F+=[tuple(i*w for i in range(len(rows))),tuple(i*w+w-1 for i in range(len(rows)))]
    if mode=='mid': k=len(P); return obj(n,P+[flip(p) for p in P],F+[tuple(i+k for i in f[::-1]) for f in F],m,bev,thick)
    a=obj(n+'L',P,F,m,bev,thick); return a,obj(n+'R',[flip(p) for p in P],[f[::-1] for f in F],m,bev,thick)
def tube(n,a,b,r,m='metal',k=12,both=True):
    a,b=V(a),V(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); P=[e+(u*math.cos(i*2*pi/k)+w*math.sin(i*2*pi/k))*r for e in(a,b) for i in range(k)]
    F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k)),tuple(range(k,2*k))]
    obj(n+'L',P,F,m,.004)
    if both: obj(n+'R',[flip(p) for p in P],F,m,.004)
def lathe(n,at,prof,k,m,bev=0,turn=0): # prof: (radius, x out)
    P=[(at[0]+x,at[1]+r*math.cos(turn+i*2*pi/k),at[2]+r*math.sin(turn+i*2*pi/k)) for r,x in prof for i in range(k)]; F=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(prof)-1) for i in range(k)]
    obj(n+'L',P,F,m,bev,0,True); obj(n+'R',[flip(p) for p in P],F,m,bev,0,True)
FW,RW=(.86,-1.50,.395),(.86,1.45,.475)
# ---- dark core under the armour
def core(n,secs,m='dark'): # secs: y, half width low, half width high, z low, z high
    loft(n,[[(0,y,z0),(a,y,z0),(b,y,z1),(0,y,z1)] for y,a,b,z0,z1 in secs],m,'mid',.004,0)
    
core('Core',[(-2.26,.40,.36,.20,.42),(-1.98,.50,.46,.16,.50),(-1.0,.52,.50,.14,.70),(-.80,.90,.80,.14,.74),(.72,.90,.80,.14,.74),(.92,.52,.50,.14,.80),(1.9,.46,.46,.20,.72),(2.10,.40,.40,.26,.68)])
# ---- nose
loft('Splitter',[[(0,-2.50,.13),(.52,-2.44,.13),(.90,-2.16,.13),(1.00,-1.96,.13)],[(0,-2.16,.15),(.50,-2.12,.15),(.62,-2.0,.15),(.66,-1.95,.15)]],'dark','mid',.005,.022)
loft('NosePlate',[[(0,-2.44,.40),(0,-2.30,.545),(0,-1.93,.66)],[(.30,-2.40,.38),(.33,-2.26,.52),(.36,-1.90,.625)],[(.50,-2.28,.37),(.52,-2.14,.485),(.53,-1.88,.58)]],'plate','mid')
for i in range(3): z=.355-i*.062; y=-2.40+i*.045; loft(f'Grille{i+1}',[[(0,y,z),(0,y+.05,z-.022)],[(.24,y+.03,z),(.24,y+.08,z-.022)],[(.40-i*.02,y+.12,z-.006),(.40-i*.02,y+.17,z-.028)]],'plate','mid',.004,.016)
loft('Cheek',[[(.36,-2.36,.335),(.55,-2.25,.35),(.80,-2.10,.40),(1.00,-1.93,.36)],[(.40,-2.33,.27),(.56,-2.24,.27),(.83,-2.09,.27),(1.03,-1.91,.26)],[(.50,-2.26,.19),(.62,-2.18,.17),(.86,-2.05,.17),(1.02,-1.91,.18)]])
loft('Lamp',[[(.54,-2.235,.452),(.90,-1.99,.492)],[(.54,-2.25,.425),(.92,-1.99,.462)]],'lamp','pair',.002,.02)
loft('LampBed',[[(.50,-2.20,.50),(.95,-1.90,.54)],[(.50,-2.235,.37),(.96,-1.94,.40)]],'dark','pair',.003,.02)
loft('Bonnet',[[(0,-1.97,.685),(0,-1.45,.775),(0,-.86,.865)],[(.20,-1.94,.665),(.24,-1.45,.765),(.30,-.84,.855)],[(.50,-1.86,.60),(.53,-1.45,.685),(.58,-.80,.785)]],'plate','mid')
loft('BonnetSpine',[[(0,-1.90,.725),(0,-1.45,.812),(0,-.90,.905)],[(.075,-1.84,.715),(.12,-1.45,.800),(.19,-.90,.890)],[(.10,-1.80,.69),(.16,-1.45,.770),(.25,-.90,.855)]],'plate','mid',.005,.02)
for i in range(4): y=-1.42+i*.115; loft(f'BonnetVent{i+1}',[[(.27,y,.785+i*.018),(.27,y+.075,.772+i*.018)],[(.47,y+.05,.735+i*.018),(.47,y+.125,.722+i*.018)]],'dark','pair',.003,.014)
# ---- wings: inner row, ridge, shoulder, arch lip
def wing(n,c,R,prof,xs,drop,a0,a1):
    k=len(prof); arch=[(c[1]-R*math.cos(math.radians(a0+(a1-a0)*i/(k-1))),c[2]+R*math.sin(math.radians(a0+(a1-a0)*i/(k-1)))) for i in range(k)]
    loft(n,[[(xs[0],y,z-drop[0]) for y,z in prof],[(xs[1]-.05*(i in(0,k-1)),y,z) for i,(y,z) in enumerate(prof)],[(xs[2]-.05*(i in(0,k-1)),y*.72+a*.28,z*.72+b*.28-drop[1]) for i,((y,z),(a,b)) in enumerate(zip(prof,arch))],[(xs[3]-.04*(i in(0,k-1)),a,b) for i,(a,b) in enumerate(arch)]])
wing('WingF',FW,.45,[(-2.03,.55),(-1.83,.79),(-1.52,.885),(-1.15,.86),(-.90,.74)],(.55,.80,1.00,1.055),(.075,.0),12,166)
wing('Haunch',RW,.535,[(.78,.84),(1.03,1.02),(1.40,1.085),(1.80,1.01),(2.14,.82)],(.52,.84,1.07,1.135),(.13,.0),8,160)
# ---- sides: door over a deep scoop, separate sill
loft('Door',[[(.80,-.80,.80),(.79,-.2,.845),(.78,.50,.875)],[(1.00,-.84,.70),(1.01,-.2,.735),(1.00,.56,.775)],[(1.03,-.86,.56),(.98,-.2,.57),(.93,.60,.59)],[(.985,-.86,.40),(.90,-.2,.37),(.86,.60,.36)]])
loft('Sill',[[(1.00,-1.00,.35),(.99,-.2,.31),(1.04,.84,.33)],[(1.075,-1.02,.26),(1.085,-.2,.22),(1.12,.86,.24)],[(1.02,-1.02,.13),(1.03,-.2,.12),(1.05,.88,.14)]])
loft('SideBlade',[[(1.055,-.62,.545),(1.085,.10,.56),(1.13,.88,.62)],[(1.06,-.62,.47),(1.10,.10,.445),(1.14,.88,.45)]],'plate','pair',.005,.02)
for i in range(4): z=.70-i*.085; loft(f'WingVent{i+1}',[[(.93,-1.06+i*.018,z),(1.03,-.90,z+.012)],[(1.00,-1.07+i*.018,z-.058),(1.055,-.90,z-.046)]],'plate','pair',.004,.016)
loft('WingPost',[[(.70,-.98,.80),(.70,-.80,.81)],[(.98,-.97,.735),(.98,-.86,.735)]],'plate','pair',.005,.024)
loft('IntakeTop',[[(.62,.50,.890),(.56,.98,.945)],[(.99,.58,.790),(1.05,.90,.840)],[(1.02,.61,.700),(1.09,.88,.730)]],'plate','pair',.006,.026)
for i in range(3): x=.86+i*.065; loft(f'IntakeFin{i+1}',[[(x,.68+i*.03,.70),(x+.03,.92,.71)],[(x,.68+i*.03,.36),(x+.03,.90,.36)]],'plate','pair',.003,.014)
# ---- cabin
loft('Windscreen',[[(0,-.86,.875),(0,-.10,1.115)],[(.36,-.82,.862),(.32,-.08,1.105)],[(.62,-.62,.835),(.50,0,1.075)]],'glass','mid',.002,.014)
loft('Visor',[[(0,-.44,1.055),(0,-.10,1.150)],[(.30,-.41,1.045),(.29,-.08,1.140)],[(.565,-.27,1.000),(.525,.02,1.085)]],'plate','mid',.006,.028)
loft('Cowl',[[(0,-.90,.895),(0,-.66,.965)],[(.34,-.86,.882),(.35,-.62,.952)],[(.63,-.66,.850),(.62,-.46,.915)]],'plate','mid',.006,.024)
loft('Pillar',[[(.625,-.66,.850),(.505,-.02,1.085)],[(.70,-.52,.850),(.565,.06,1.065)]],'plate','pair',.005,.03)
loft('SideGlass',[[(.70,-.50,.850),(.555,.05,1.065),(.54,.44,1.065)],[(.765,-.48,.840),(.765,.05,.865),(.755,.60,.89)]],'glass','pair',.002,.014)
loft('SideGuard',[[(.735,-.60,.885),(.685,.05,.955),(.675,.62,.975)],[(.815,-.64,.800),(.80,.05,.850),(.79,.64,.880)]],'plate','pair',.005,.024)
loft('Roof',[[(0,-.14,1.140),(0,.20,1.172),(0,.60,1.155)],[(.28,-.12,1.130),(.27,.20,1.162),(.26,.60,1.145)],[(.54,-.01,1.080),(.55,.20,1.098),(.50,.60,1.090)]],'plate','mid')
loft('Quarter',[[(.51,.43,1.088),(.47,.85,1.04),(.42,1.35,.945)],[(.79,.62,.90),(.70,.93,.90),(.58,1.35,.88)]])
loft('Deck',[[(.40,1.05,.985),(.36,1.60,.905),(.33,2.10,.825)],[(.60,1.02,.925),(.57,1.60,.930),(.60,2.10,.800)]])
core('Cabin',[(-.60,.62,.46,.70,.86),(-.02,.70,.42,.70,1.05),(.60,.68,.42,.70,1.06),(1.35,.50,.36,.65,.92),(1.95,.44,.36,.60,.80)])
# ---- stepped rear plates, each tucked under the one ahead
for i in range(5):
    y=.55+i*.315; z=1.135-i*.057-i*i*.004; w=.42-i*.012
    loft(f'Slat{i+1}',[[(0,y,z-.012),(0,y+.36,z+.012)],[(w*.5,y+.01,z-.02),(w*.42,y+.38,z+.004)],[(w,y+.03,z-.085),(w*.92,y+.33,z-.065)]],'plate','mid',.006,.024)
# ---- tail: exposed frame, twin six sided turbines
for s,x in(('',.235),):
    lathe('Nozzle',(x,0,0),[(.0,0)],3,'metal') if 0 else None
def hexpipe(n,x,z,rings,m,bev=.006,k=6):
    P=[(x+r*math.cos(i*2*pi/k),y,z+r*math.sin(i*2*pi/k)) for r,y in rings for i in range(k)]; F=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(rings)-1) for i in range(k)]
    obj(n+'L',P,F,m,bev); obj(n+'R',[flip(p) for p in P],F,m,bev)
hexpipe('Nozzle',.215,.53,[(.150,1.72),(.195,1.95),(.185,2.30),(.158,2.30),(.150,2.02),(.02,2.00)],'metal'); hexpipe('NozzleRing',.215,.53,[(.196,2.08),(.212,2.09),(.210,2.17),(.194,2.18)],'plate',.004)
hexpipe('Hub',.215,.53,[(.0,2.25),(.045,2.14),(.05,2.0)],'metal',.002,12)
for i in range(12):
    a=i*pi/6; c,s=math.cos(a),math.sin(a); p=lambda r,t,y:(.215+c*r-s*t,y,.53+s*r+c*t); loft(f'Vane{i}',[[p(.04,-.012,2.06),p(.04,.012,2.13)],[p(.145,-.02,2.06),p(.145,.02,2.13)]],'metal','pair',0,.004)
loft('TailBlade',[[(0,2.14,.815),(0,2.36,.80)],[(.45,2.10,.80),(.44,2.33,.785)],[(1.00,2.08,.79),(.92,2.24,.775)]],'plate','mid',.006,.03)
tl=mat('tail',(1,.10,.02),.3,0,4); M['tail']=tl
loft('TailLamp',[[(.46,2.325,.752),(.90,2.225,.745)],[(.46,2.325,.728),(.90,2.225,.721)]],'tail','pair',.002,.016)
loft('Diffuser',[[(0,1.85,.17),(0,2.32,.30)],[(.50,1.85,.17),(.50,2.28,.30)]],'dark','mid',.004,.02)
for i in range(4): x=.07+i*.14; loft(f'Fin{i}',[[(x,1.90,.16),(x,2.33,.17)],[(x,1.90,.22),(x,2.33,.31)]],'dark','pair',.003,.014)
loft('RearCage',[[(.42,1.95,.72),(.45,2.22,.70)],[(.47,1.95,.28),(.47,2.22,.32)]],'plate','pair',.005,.024)
tube('ArmHi',(.42,1.18,.60),(.70,1.45,.55),.020); tube('ArmHi2',(.42,1.85,.60),(.70,1.47,.55),.020); tube('ArmLo',(.44,1.16,.27),(.72,1.45,.29),.024); tube('ArmLo2',(.44,1.88,.27),(.72,1.47,.29),.024); tube('Shaft',(.40,1.45,.43),(.76,1.45,.43),.034)
tube('Damper',(.47,1.74,.74),(.68,1.62,.31),.026)
A,B=V((.475,1.735,.72)),V((.65,1.64,.38)); d=(B-A).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); cu=bpy.data.curves.new('Spring','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.010; cu.bevel_resolution=2; sp=cu.splines.new('POLY'); sp.points.add(119)
for i in range(120): p=A+(B-A)*i/119+(u*math.cos(i*.42)+w*math.sin(i*.42))*.052; sp.points[i].co=(*p,1)
cu.materials.append(M['plate']); sl=bpy.data.objects.new('SpringL',cu); C.objects.link(sl); sr=sl.copy(); sr.name='SpringR'; sr.scale.x=-1; C.objects.link(sr)
# ---- wheels: solid tyre, tread blocks, six facet spokes
def wheel(n,c,R,W,rim):
    h=W/2; lathe(n+'Tyre',c,[(rim,-h*.80),(R*.90,-h),(R*.975,-h*.86),(R*.985,0),(R*.975,h*.86),(R*.90,h),(rim+.01,h*.86),(rim,h*.72)],64,'tyre')
    k=30; P=[];F=[]
    for i in range(k):
        for s in(-1,1):
            a=(i+.25*s)*2*pi/k; b=len(P)
            for r in(R*.97,R*1.0):
                for x,t in((s*h*.12,-.30),(s*h*.90,.05),(s*h*.90,.62),(s*h*.12,.27)): q=a+t*2*pi/k; P.append((c[0]+x,c[1]+r*math.cos(q),c[2]+r*math.sin(q)))
            F+=[tuple(b+j for j in f) for f in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    obj(n+'TreadL',P,F,'tyre'); obj(n+'TreadR',[flip(p) for p in P],F,'tyre')
    lathe(n+'Rim',c,[(rim+.012,h*.80),(rim+.012,h*.88),(rim-.018,h*.86),(rim-.03,h*.3),(rim-.03,-h*.7)],64,'metal'); lathe(n+'Dish',c,[(.03,h*.22),(rim-.03,h*.22)],48,'dark'); lathe(n+'Disc',c,[(.05,h*.10),(rim*.74,h*.10),(rim*.74,h*.02),(.05,h*.02)],48,'metal'); lathe(n+'Hub',c,[(.0,h*.66),(.045,h*.66),(.07,h*.52),(.075,h*.1)],6,'plate',.004)
    P=[];F=[]
    for i in range(6):
        for d in(-1,1):
            b=len(P); a=i*pi/3
            for r,t,x in((.075,.10,h*.62),(rim*.62,.12,h*.74),(rim-.012,.20,h*.84),(rim-.012,.46,h*.70),(rim*.62,.34,h*.50)): q=a+d*t if d>0 else a-t; P.append((c[0]+x,c[1]+r*math.cos(q),c[2]+r*math.sin(q)))
            F.append(tuple(range(b,b+5)))
    obj(n+'PlateL',P,F,'plate',.003,.012); obj(n+'PlateR',[flip(p) for p in P],F,'plate',.003,.012)
wheel('WheelF',FW,.395,.30,.262); wheel('WheelR',RW,.475,.43,.300)
# ---- report, save, pictures
dg=bpy.context.evaluated_depsgraph_get(); T=0; lo=V((9,9,9)); hi=-lo
for o in C.objects:
    e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); T+=len(m.loop_triangles)
    for v in m.vertices: p=o.matrix_world@v.co; lo=V(map(min,lo,p)); hi=V(map(max,hi,p))
print('> parts',len(C.objects),'tris',T,'size',[round(x,2) for x in hi-lo],'low',round(lo.z,3))
bpy.ops.wm.save_as_mainfile(filepath=out+'/basalt.blend')
S.render.engine='CYCLES'; S.cycles.samples=48; S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y=1100,620; S.view_settings.view_transform='AgX'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.55,.58,.62,1); W.node_tree.nodes['Background'].inputs[1].default_value=.55
g=mat('ground',(.20,.20,.21),.55); d=bpy.data.meshes.new('g'); d.from_pydata([(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[],[(0,1,2,3)]); d.materials.append(g); C.objects.link(bpy.data.objects.new('ground',d))
def area(at,sx,sy,e):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=sx,sy; l.energy=e; o=bpy.data.objects.new('a',l); o.location=at; o.rotation_euler=(V((0,0,.5))-V(at)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o)
area((0,0,5),2.2,6,260); area((6,-3,2.2),5,1.2,260); area((-6,3,2.2),5,1.2,260); area((0,7,2.5),4,1,160)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); C.objects.link(cam); S.camera=cam
for n,e,t,L in(('front34',(4.6,-6.6,1.75),(0,-.10,.50),60),('side',(12,0,1.0),(0,-.05,.56),78),('rear34',(4.4,6.6,2.1),(0,.15,.52),60),('front',(0,-9,1.1),(0,0,.58),85)):
    cam.location=e; cam.rotation_euler=(V(t)-V(e)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=L; cam.data.clip_end=200; S.render.filepath=f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
