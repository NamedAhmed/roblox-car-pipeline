# Sandskip: desert trophy truck.
# Mood: sun-beaten, airborne, homemade.  Length 5.2, width 2.4, height 2.1.
# Wheelbase 3.1, tyres 1.04 m tall by .37 wide on all four corners.
# Remembered for: twin spares shingled under one unbroken cage rail that sweeps from bonnet to tail.
# Budget: 60,000 triangles.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from car_kit import *
sin,cos,rad=math.sin,math.cos,math.radians; TAN=(.36,.235,.13)
def dusty(n,base,bare,rough,wear,grime,metal=0,top=1.45,bleach=None):
    if n in bpy.data.materials: bpy.data.materials.remove(bpy.data.materials[n]) # else the new one becomes tyre.001 and worn() ages the wrong material
    M[n]=mat(n,base,rough,metal); worn(n,base,bare,rough,wear,grime); t=M[n].node_tree; b=t.nodes['Principled BSDF']
    for q in t.nodes:
        if q.type=='MIX' and abs(q.inputs[7].default_value[0]-.03)<1e-4 and not q.inputs[7].is_linked: q.inputs[7].default_value=(*TAN,1)
    for q in t.nodes: # the kit stops dust at knee height, a desert truck wears it up to the doors
        if q.type=='MAP_RANGE' and abs(q.inputs[1].default_value-.5)<1e-4 and abs(q.inputs[2].default_value-.08)<1e-4: q.inputs[1].default_value=top; q.inputs[2].default_value=top*.60
    for q in t.nodes: # softer dust edge, or it speckles like rust
        if q.type=='MAP_RANGE' and abs(q.inputs[1].default_value-.35)<1e-4 and abs(q.inputs[2].default_value-.62)<1e-4: q.inputs[1].default_value=.05; q.inputs[2].default_value=.85
    for q in t.nodes: # finer dust edge, 7 per metre reads as camouflage
        if q.type=='TEX_NOISE' and abs(q.inputs['Scale'].default_value-7)<1e-4: q.inputs['Scale'].default_value=26
        if q.type=='TEX_NOISE' and abs(q.inputs['Scale'].default_value-2.2)<1e-4: q.inputs['Scale'].default_value=5
    if bleach: # sun fades whatever faces the sky
        L=b.inputs['Base Color'].links[0]; g=t.nodes.new('ShaderNodeNewGeometry'); z=t.nodes.new('ShaderNodeSeparateXYZ'); a=t.nodes.new('ShaderNodeMapRange'); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'
        t.links.new(g.outputs['Normal'],z.inputs[0]); t.links.new(z.outputs[2],a.inputs[0]); a.inputs[1].default_value=.55; a.inputs[4].default_value=.5; t.links.new(a.outputs[0],x.inputs[0]); t.links.new(L.from_socket,x.inputs[6]); x.inputs[7].default_value=(*bleach,1); t.links.new(x.outputs[2],b.inputs['Base Color'])
    [t.links.remove(l) for l in list(b.inputs['Metallic'].links)]; b.inputs['Metallic'].default_value=metal
dusty('teal',(.018,.105,.105),(.40,.36,.28),.55,.8,1,bleach=(.20,.33,.29))
dusty('cream',(.33,.27,.17),(.17,.13,.09),.55,.7,1)
dusty('metal',(.10,.10,.10),(.4,.38,.35),.42,.5,.6,.75,.9)
dusty('tyre',(.016,.015,.014),(.07,.055,.04),.85,.4,.5,0,1.1)
M['lamp']=mat('lamp',(1,.86,.62),.25,0,2.2); M['red']=mat('red',(.75,.03,.015),.3,0,1.2)
# ---- helpers the kit does not have: smooth resampling, bent pipe, coil spring, off-road wheel in any pose
def cr(p,n):
    p=[V(q) for q in p]; e=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; o=[]
    for i in range(1,len(e)-2):
        a,b,c,d=e[i-1:i+3]
        for j in range(n): t=j/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-1]]
def skin(n,rows,m,mode='pair',u=3,v=3,bev=.006,thick=.018):
    a=[cr(r,v) for r in rows]; g=list(zip(*[cr(c,u) for c in zip(*a)])); return loft(n,g,m,mode,bev,thick)
def pipe(n,pts,r,m='metal',k=8,div=5,both=True,bent=True):
    p=cr(pts,div) if bent and len(pts)>2 else [V(q) for q in pts]; P=[]; u=None; N=len(p)
    for i in range(N):
        d=(p[min(i+1,N-1)]-p[max(i-1,0)]).normalized(); u=(d.orthogonal() if u is None else u-d*u.dot(d)).normalized(); w=d.cross(u); P+=[p[i]+(u*cos(j*2*pi/k)+w*sin(j*2*pi/k))*r for j in range(k)]
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(N-1) for j in range(k)]+[tuple(range(k)),tuple(range((N-1)*k,N*k))]
    obj(n+('L' if both else ''),P,F,m,0,0,True)
    if both: obj(n+'R',[flip(q) for q in P],F,m,0,0,True)
def damper(n,a,b,r=.05,spring=True):
    a,b=V(a),V(b); d=b-a; at=lambda t:a+d*t
    pipe(n+'Rod',[a,at(.6)],r*.38,k=8); pipe(n+'Can',[at(.42),b],r*.72,k=12); 
    if not spring: return pipe(n+'Collar',[at(.42),at(.47)],r*.95,'cream',12)
    e=d.normalized(); u=e.orthogonal().normalized(); w=e.cross(u); T=7; q=8
    pipe(n+'Coil',[at(.12+.72*i/(T*q))+(u*cos(i*2*pi/q)+w*sin(i*2*pi/q))*r*1.25 for i in range(T*q+1)],r*.24,'cream',5,bent=False)
    for t in(.09,.85): pipe(n+'Seat%d'%(t*100),[at(t),at(t+.03)],r*1.55,k=14)
R,W,RIM=.56,.38,.275
def rough_wheel(n,maps): # maps: list of (suffix, function from local (x out, y, z) to world)
    h=W/2; acc={}
    def add(part,m,P,F,bev=0,sm=False): acc[part]=(m,P,F,bev,sm)
    def lat(prof,k): return [(x,r*cos(i*2*pi/k),r*sin(i*2*pi/k)) for r,x in prof for i in range(k)],[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(prof)-1) for i in range(k)]
    add('Tyre','tyre',*lat([(RIM-.01,-h*.72),(RIM+.03,-h*.9),(R*.74,-h*1.0),(R*.88,-h*.97),(R*.945,-h*.72),(R*.955,0),(R*.945,h*.72),(R*.88,h*.97),(R*.74,h*1.0),(RIM+.03,h*.9),(RIM-.01,h*.72)],40),sm=True)
    P=[];F=[]; k=24
    def block(c): # 4 base corners then 4 top corners
        b=len(P); P.extend(c); F.extend(tuple(b+j for j in f) for f in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    pol=lambda x,r,a:(x,r*cos(a*2*pi/k),r*sin(a*2*pi/k))
    for i in range(k):
        for s in(-1,1):
            a=i+(.5 if s>0 else 0); q=[(.05,.02),(.44,.12),(.47,.68),(.08,.56)] if i%2 else [(-.06,.06),(.42,.02),(.40,.60),(-.02,.66)]
            block([pol(s*h*x,R*.94,a+t) for x,t in q]+[pol(s*h*(x*.92+.02),R*1.0,a+t*.88+.04) for x,t in q])
            w=.60 if i%2 else .50 # shoulder lug, wraps on to the sidewall
            c=[(.56,.945),(1.0,.87)]; t0,t1=.18,.18+w
            block([pol(s*h*.56,R*.94,a+t0),pol(s*h*.95,R*.90,a+t0),pol(s*h*.95,R*.90,a+t1),pol(s*h*.56,R*.94,a+t1),pol(s*h*.58,R*.995,a+t0+.04),pol(s*h*1.03,R*.965,a+t0+.04),pol(s*h*1.03,R*.965,a+t1-.04),pol(s*h*.58,R*.995,a+t1-.04)])
            if i%2: block([pol(s*h*.94,R*.90,a+t0+.06),pol(s*h*.96,R*.79,a+t0+.14),pol(s*h*.96,R*.79,a+t1-.14),pol(s*h*.94,R*.90,a+t1-.06),pol(s*h*1.07,R*.90,a+t0+.10),pol(s*h*1.06,R*.80,a+t0+.17),pol(s*h*1.06,R*.80,a+t1-.17),pol(s*h*1.07,R*.90,a+t1-.10)])
    add('Tread','tyre',P,F)
    add('Bead','cream',*lat([(RIM+.022,h*.86),(RIM+.020,h*.97),(RIM-.030,h*.97),(RIM-.036,h*.80)],40),bev=.003)
    P,F=lat([(RIM-.034,h*.86),(RIM-.05,h*.30),(RIM-.05,-h*.72),(RIM+.01,-h*.76)],40)
    b=len(P); p2,f2=lat([(RIM-.05,h*.10),(.09,h*.22),(.085,h*.50),(.06,h*.56),(.055,h*.72),(0,h*.72)],20); P+=p2; F+=[tuple(b+j for j in f) for f in f2]
    for i in range(12): # bead bolts
        a=i*pi/6; c=(cos(a)*(RIM-.005),sin(a)*(RIM-.005)); b=len(P)
        P+=[(x,c[0]+.010*cos(j*pi/3),c[1]+.010*sin(j*pi/3)) for x in(h*.95,h*1.02) for j in range(6)]; F+=[(b+j,b+(j+1)%6,b+6+(j+1)%6,b+6+j) for j in range(6)]+[tuple(range(b+6,b+12))]
    for i in range(7): # tapered ribs with a slot between each pair
        for s in(-1,1):
            a0=i*2*pi/7; b=len(P)
            for r,t,g,x in((.075,.20,.10,h*.52),(.17,.27,.055,h*.50),(RIM-.045,.30,.06,h*.66)):
                for dt,dx in((-g,-.02),(-g*.55,.016),(g*.55,.016),(g,-.02)): q=a0+s*t+dt*(1 if r<.1 else 1); P.append((x+dx,r*cos(q),r*sin(q)))
            F+=[(b+j*4+l,b+j*4+l+1,b+j*4+l+5,b+j*4+l+4) for j in range(2) for l in range(3)]
    add('Rim','metal',P,F,sm=True)
    for part,(m,P,F,bv,sm) in acc.items():
        for suf,f in maps: obj(n+part+suf,[f(p) for p in P],F,m,bv,0,sm and not bv)
def corner(n,c): rough_wheel(n,[('L',lambda p:(c[0]+p[0],c[1]+p[1],c[2]+p[2])),('R',lambda p:(-c[0]-p[0],c[1]+p[1],c[2]+p[2]))])
FC,RC=(.99,-1.62,.555),(.99,1.52,.555); corner('WheelF',FC); corner('WheelR',RC)
def spare(n,c,tilt):
    ax=V((0,sin(tilt),cos(tilt))); u=V((1,0,0)); w=ax.cross(u); c=V(c); rough_wheel(n,[('',lambda p:c+ax*p[0]+u*p[1]+w*p[2])])
spare('SpareA',(0,1.17,1.22),rad(42)); spare('SpareB',(0,1.90,1.05),rad(42))
# ---- frame: every tube is bent, the main rail runs nose to tail
pipe('Rail',[(.60,-.86,1.24),(.615,-.62,1.44),(.60,-.22,1.83),(.585,.10,1.925),(.58,.62,1.93),(.57,1.20,1.77),(.55,1.80,1.50),(.50,2.36,1.16),(.44,2.46,1.00)],.030,'metal',10,5)
pipe('LowRail',[(.30,-2.34,.86),(.36,-1.95,.66),(.46,-1.2,.56),(.60,-.80,.545),(.62,.60,.545),(.52,.95,.62),(.46,1.6,.86),(.44,2.46,.93)],.032,'metal',10,4)
pipe('MidRail',[(.42,-2.22,1.00),(.52,-1.6,1.08),(.62,-.82,1.10),(.70,-.3,1.06),(.70,.62,1.10),(.60,1.5,1.16),(.46,2.44,1.04)],.024,'metal',8,4)
for i,(a,b,r) in enumerate([((.60,.60,1.92),(.68,.66,.56),.028),((.60,-.84,1.24),(.60,-.82,.55),.028),((.46,-1.2,.56),(.53,-1.45,1.09),.022),((.36,-1.98,.67),(.46,-2.0,1.04),.022),((.53,-1.45,1.09),(.37,-1.93,.66),.02),((.57,1.22,1.77),(.50,.98,.63),.024),((.57,1.22,1.77),(.45,1.75,.88),.022),((.55,1.80,1.50),(.45,1.75,.88),.022),((.68,.64,1.08),(.57,1.20,1.75),.022),((.55,1.80,1.50),(.44,2.42,.95),.018)]): pipe(f'Brace{i+1}',[a,b],r)
for i,(y,z,x,r) in enumerate([(.62,1.93,.58,.026),(1.42,1.69,.565,.020),(2.40,1.12,.48,.026),(-2.02,.68,.36,.024),(2.46,.93,.44,.026),(.66,1.12,.68,.024),(-1.45,1.085,.53,.022),(-.62,1.44,.615,.022)]): pipe(f'Cross{i+1}',[(-x,y,z),(x,y,z)],r,both=False)
pipe('RoofX1',[(-.585,.10,1.905),(.58,.62,1.905)],.018,both=False); pipe('RearX',[(-.57,.66,.62),(.57,.66,1.80)],.020,both=False)
pipe('Prow',[(-.60,-2.10,.92),(-.54,-2.40,.80),(0,-2.53,.765),(.54,-2.40,.80),(.60,-2.10,.92)],.028,'metal',10,5,False)
pipe('ProwLow',[(-.44,-2.02,.66),(-.36,-2.30,.655),(0,-2.40,.65),(.36,-2.30,.655),(.44,-2.02,.66)],.024,'metal',8,5,False)
pipe('ProwStay',[(.24,-2.495,.775),(.24,-2.35,.655)],.018)
pipe('TailHoop',[(-.80,2.36,1.02),(-.50,2.60,.98),(0,2.64,.97),(.50,2.60,.98),(.80,2.36,1.02)],.028,'metal',10,5,False)
pipe('TailLow',[(-.44,2.40,.92),(-.30,2.56,.74),(0,2.58,.72),(.30,2.56,.74),(.44,2.40,.92)],.022,'metal',8,5,False)
pipe('RockSlider',[(.66,-.86,.60),(.90,-.72,.555),(.95,-.1,.545),(.95,.50,.555),(.68,.72,.60)],.032,'metal',10,5)
for i,y in enumerate((-.45,.0,.42)): pipe(f'SliderStay{i+1}',[(.62,y,.55),(.95,y,.548)],.020)
# ---- floor, tub and nose core
core('Tub',[(-.84,.56,.58,.56,1.10),(-.60,.62,.64,.54,.92),(.62,.62,.64,.54,.80),(.70,.58,.60,.56,1.08)],'tyre')
core('NoseCore',[(-2.26,.42,.44,.78,.98),(-1.9,.26,.36,.70,1.06),(-1.3,.28,.40,.62,1.14),(-.80,.42,.52,.58,1.24)],'tyre')
skin('Skid',[[(0,-2.46,.76),(0,-2.05,.58),(0,-1.2,.50),(0,-.80,.50)],[(.26,-2.43,.765),(.28,-2.02,.61),(.34,-1.2,.51),(.46,-.80,.51)],[(.40,-2.36,.79),(.36,-1.98,.67),(.44,-1.2,.56),(.58,-.80,.545)]],'metal','mid',2,3)
# ---- bonnet, nose, wings
skin('Bonnet',[[(0,-2.46,1.035),(0,-2.0,1.165),(0,-1.45,1.285),(0,-.80,1.385)],[(.24,-2.44,1.033),(.26,-2.0,1.16),(.30,-1.45,1.28),(.34,-.79,1.38)],[(.50,-2.36,1.015),(.52,-1.97,1.115),(.55,-1.45,1.22),(.59,-.78,1.325)],[(.56,-2.31,.965),(.575,-1.95,1.04),(.61,-1.45,1.14),(.66,-.77,1.235)]],'cream','mid',2,3)
skin('Scoop',[[(0,-1.62,1.345),(0,-1.45,1.385),(0,-1.05,1.405),(0,-.86,1.385)],[(.13,-1.61,1.34),(.15,-1.45,1.375),(.16,-1.05,1.392),(.16,-.86,1.375)],[(.175,-1.58,1.268),(.20,-1.45,1.285),(.22,-1.05,1.340),(.22,-.86,1.360)]],'teal','mid',2,2)
loft('ScoopMouth',[[(0,-1.605,1.33),(0,-1.60,1.265)],[(.12,-1.595,1.325),(.155,-1.575,1.262)]],'tyre','mid',0,.01)
skin('NoseLip',[[(0,-2.47,1.020),(0,-2.52,.990),(0,-2.44,.962)],[(.27,-2.45,1.018),(.28,-2.495,.988),(.27,-2.42,.960)],[(.54,-2.345,.985),(.57,-2.38,.960),(.55,-2.30,.938)]],'teal','mid',3,2)
skin('Chin',[[(0,-2.47,.835),(0,-2.44,.79)],[(.28,-2.44,.838),(.28,-2.41,.79)],[(.55,-2.32,.850),(.53,-2.28,.79)]],'teal','mid',3,1)
for i in range(5): z=.955-i*.025; pipe(f'GrilleBar{i+1}',[(.012,-2.41,z),(.14,-2.40,z),(.25,-2.375,z)],.0075,'metal',5,2)
def round_lamp(n,x,y,z,r,tilt=0):
    hexpipe(n+'Bucket',x,z,[(r*.35,y+r*1.1),(r*.95,y+r*.45),(r*1.12,y),(r*1.12,y-.012),(r*.92,y-.012),(r*.86,y+.014)],'metal',0,18); hexpipe(n,x,z,[(r*.88,y+.012),(r*.55,y-.004),(.002,y-.010)],'lamp',0,18)
round_lamp('LampA',.335,-2.345,.900,.050); round_lamp('LampB',.460,-2.290,.900,.050)
def flare(n,top,xs,drop,c,Rr,a0,a1,k=9): # thin sheet from an inner line over a crown to a wheel-arch lip
    t=[p for p in cr([(0,y,z) for y,z in top],8)]; s=[t[round(i*(len(t)-1)/(k-1))] for i in range(k)]; a=[(c[1]-Rr*cos(rad(a0+(a1-a0)*i/(k-1))),c[2]+Rr*sin(rad(a0+(a1-a0)*i/(k-1)))) for i in range(k)]
    e=lambda i:1-abs(2*i/(k-1)-1)**2.2 # tapers the ends in plan
    return s,a,e
s,a,e=flare('w',[(-2.50,1.00),(-2.18,1.235),(-1.66,1.355),(-1.12,1.24),(-.62,.90)],0,0,(0,-1.62,.66),.71,24,166)
skin('WingF',[[(.60+.045*(i/8),p[1],p[2]-.075-.02*e(i)) for i,p in enumerate(s)],[(.80+.03*e(i),p[1],p[2]) for i,p in enumerate(s)],[(1.03+.09*e(i)-.13*max(0,1-i/3),p[1]*.92+q[0]*.08,p[2]-.028) for i,(p,q) in enumerate(zip(s,a))],[(1.09+.115*e(i)-.12*max(0,1-i/3),p[1]*.72+q[0]*.28,p[2]*.62+q[1]*.38-.02) for i,(p,q) in enumerate(zip(s,a))],[(1.07+.105*e(i)-.10*max(0,1-i/3),q[0],q[1]) for i,q in enumerate(a)]],'teal','pair',1,2,.006,.016)
pipe('WingStay',[(.55,-1.45,1.09),(.86,-1.5,1.24)],.014,k=6)
# ---- cab: door, sill, cowl, roof, brow, deck
skin('Door',[[(.700,-.74,1.265),(.715,-.30,1.235),(.715,.20,1.225),(.700,.66,1.27)],[(.825,-.74,1.185),(.845,-.30,1.165),(.845,.20,1.165),(.825,.66,1.20)],[(.850,-.72,1.03),(.865,-.30,1.02),(.870,.20,1.02),(.865,.62,1.04)],[(.785,-.70,.84),(.785,-.30,.80),(.785,.20,.80),(.800,.56,.83)],[(.800,-.66,.66),(.825,-.30,.63),(.825,.20,.63),(.805,.50,.66)]],'teal','pair',1,4)
loft('DoorFlash',[[(.862,-.70,1.02),(.878,-.30,1.050),(.880,.20,1.095),(.868,.62,1.135)],[(.863,-.70,1.00),(.877,-.30,1.015),(.882,.20,1.020),(.877,.62,1.035)],[(.850,-.70,.975),(.846,-.30,.945),(.838,.20,.915),(.842,.58,.885)]],'cream','pair',.003,.012)
skin('Cowl',[[(0,-.77,1.385),(0,-.60,1.430)],[(.34,-.76,1.375),(.35,-.59,1.420)],[(.62,-.745,1.290),(.655,-.58,1.330)],[(.70,-.73,1.21),(.72,-.57,1.25)]],'teal','mid',3,2)
skin('Roof',[[(0,-.36,1.905),(0,-.10,1.985),(0,.30,2.005),(0,.70,1.965)],[(.32,-.35,1.900),(.33,-.10,1.978),(.33,.30,1.996),(.32,.70,1.955)],[(.58,-.27,1.875),(.60,-.06,1.945),(.60,.30,1.962),(.57,.68,1.930)],[(.650,-.20,1.835),(.665,-.03,1.885),(.665,.30,1.900),(.635,.66,1.880)]],'cream','mid',3,3)
for i in range(3): pipe(f'RoofRib{i+1}',[(.10+i*.14,.02,1.995-i*.004),(.10+i*.14,.30,2.012-i*.006),(.10+i*.14,.60,1.985-i*.006)],.011,'cream',6,4)
skin('Rear bulkhead'.replace(' ',''),[[(0,.70,1.10),(0,.72,1.50)],[(.35,.69,1.10),(.34,.71,1.48)],[(.62,.66,1.10),(.58,.68,1.42)]],'tyre','mid',2,2)
for i in range(4): pipe(f'NetH{i+1}',[(.715-.018*i,-.20-.0*i,1.36+i*.125),(.715-.018*i,.60,1.36+i*.125)],.007,'tyre',5)
for i in range(6): pipe(f'NetV{i+1}',[(.725,-.20+i*.158,1.28),(.655,-.12+i*.142,1.80)],.007,'tyre',5)
# ---- rear flares, open above so the cage and spares show
s,a,e=flare('h',[(.70,1.06),(1.00,1.31),(1.46,1.405),(2.06,1.32),(2.70,1.17)],0,0,(0,1.52,.66),.71,12,152)
skin('Haunch',[[(.72-.05*(i/8),p[1],p[2]-.035) for i,p in enumerate(s)],[(.88+.04*e(i),p[1],p[2]) for i,p in enumerate(s)],[(1.03+.11*e(i),p[1]*.92+q[0]*.08,p[2]-.035) for i,(p,q) in enumerate(zip(s,a))],[(1.09+.125*e(i),p[1]*.72+q[0]*.28,p[2]*.60+q[1]*.40-.02) for i,(p,q) in enumerate(zip(s,a))],[(1.07+.11*e(i),q[0],q[1]) for i,q in enumerate(a)]],'teal','pair',1,2,.006,.016)
for i,(y,z,z2) in enumerate(((1.0,1.27,1.13),(1.62,1.34,1.155),(2.22,1.23,1.07))): pipe(f'HaunchStay{i+1}',[(.55,y,z2),(.80,y,z)],.015,k=6)
skin('TailPanel',[[(0,2.55,1.115),(0,2.60,1.05),(0,2.56,.98)],[(.40,2.52,1.12),(.42,2.56,1.055),(.40,2.52,.985)],[(.80,2.40,1.13),(.84,2.44,1.075),(.80,2.38,1.01)]],'cream','mid',3,2)
loft('TailLampBed',[[(.52,2.535,1.095),(.52,2.53,1.015)],[(.78,2.445,1.105),(.78,2.44,1.03)]],'tyre','pair',.003,.030); loft('TailLamp',[[(.545,2.547,1.078),(.545,2.543,1.036)],[(.755,2.470,1.085),(.755,2.466,1.048)]],'red','pair',.003,.018)
skin('Flap',[[(.84,2.18,.86),(.84,2.24,.68),(.84,2.25,.52)],[(1.14,2.16,.86),(1.14,2.22,.68),(1.14,2.23,.52)]],'tyre','pair',1,2,.003,.012)
# ---- cockpit
skin('Seat',[[(.13,-.16,.93),(.13,.18,.90),(.13,.34,1.12),(.13,.42,1.42),(.19,.47,1.64)],[(.18,-.20,.86),(.19,.20,.79),(.19,.44,1.08),(.19,.51,1.42),(.22,.52,1.68)],[(.46,-.20,.86),(.45,.20,.79),(.45,.44,1.08),(.45,.51,1.42),(.42,.52,1.68)],[(.51,-.16,.93),(.51,.18,.90),(.51,.34,1.12),(.51,.42,1.42),(.45,.47,1.64)]],'tyre','pair',1,3,.006,.03)
for i,x in enumerate((.25,.39)): skin(f'Harness{i+1}',[[(x-.022,.10,.86),(x-.022,.36,1.05),(x-.022,.47,1.44),(x-.022,.60,1.52)],[(x+.022,.10,.86),(x+.022,.36,1.05),(x+.022,.47,1.44),(x+.022,.60,1.52)]],'cream','pair',1,3,0,.008)
skin('Dash',[[(0,-.58,1.40),(0,-.40,1.36),(0,-.38,1.16)],[(.35,-.57,1.39),(.35,-.39,1.35),(.35,-.37,1.15)],[(.62,-.55,1.31),(.62,-.38,1.28),(.62,-.36,1.12)]],'tyre','mid',2,2)
pipe('SteerRing',[(.32+.15*cos(t*pi/9),-.22-.05*sin(t*pi/9),1.31+.14*sin(t*pi/9)) for t in range(19)],.013,'tyre',6,both=False,bent=False); pipe('SteerColumn',[(.32,-.42,1.24),(.32,-.22,1.31)],.018,both=False); pipe('SteerSpoke',[(.17,-.22,1.31),(.47,-.22,1.31)],.010,both=False)
# ---- suspension: boxed arms, coil-overs and bypass dampers
def arm(n,rows): loft(n,rows,'metal','pair',.006,.045)
arm('ArmLowF',[[(.36,-1.93,.63),(.36,-1.25,.60)],[(.58,-1.76,.545),(.58,-1.42,.535)],[(.83,-1.64,.44),(.83,-1.55,.44)]])
pipe('ArmUpA',[(.44,-1.80,.92),(.62,-1.72,.80),(.82,-1.60,.70)],.022); pipe('ArmUpB',[(.50,-1.36,.94),(.64,-1.48,.81),(.82,-1.60,.70)],.022)
pipe('KnuckleF',[(.83,-1.60,.40),(.86,-1.60,.52),(.82,-1.60,.72)],.042); pipe('HubF',[(.80,-1.60,.515),(1.0,-1.60,.515)],.065,k=14); pipe('HalfShaft',[(.30,-1.60,.68),(.84,-1.60,.515)],.024); pipe('SteerArm',[(.34,-1.86,.70),(.83,-1.76,.52)],.016)
damper('CoilF',(.66,-1.70,.52),(.62,-1.80,1.17),.058); damper('BypassF',(.66,-1.48,.52),(.62,-1.36,1.17),.048,False)
pipe('Tower',[(.52,-1.95,1.02),(.62,-1.82,1.18),(.63,-1.36,1.18),(.56,-1.20,1.08)],.022,div=4)
arm('TrailArm',[[(.60,.72,.60),(.60,.72,.53)],[(.62,1.10,.64),(.62,1.10,.48)],[(.62,1.55,.60),(.62,1.55,.44)]])
pipe('Axle',[(-.86,1.50,.515),(.86,1.50,.515)],.055,k=14,both=False); hexpipe('DiffHalf',.0,.515,[(.002,1.30),(.10,1.33),(.155,1.44),(.155,1.56),(.10,1.68),(.002,1.71)],'metal',0,16)
pipe('Panhard',[(-.40,1.30,.86),(.0,1.46,.68)],.02,both=False)
damper('CoilR',(.66,1.30,.62),(.625,1.02,1.31),.058); damper('BypassR',(.66,1.66,.60),(.63,2.00,1.24),.050,False)
for i,x in enumerate((.70,.74)): pipe(f'BypassTube{i+1}',[(x,1.80,.87),(x-.02,1.95,1.14)],.011,k=6)
pipe('Prop',[(0,.62,.60),(0,1.34,.52)],.035,both=False)
# ---- tank, exhaust, light bar, aerial, tow hooks
skin('Tank',[[(0,2.02,.68),(0,2.04,.60),(0,2.36,.66),(0,2.36,.88)],[(.26,2.02,.68),(.26,2.04,.61),(.26,2.36,.67),(.26,2.36,.88)],[(.33,2.04,.72),(.33,2.06,.68),(.33,2.34,.72),(.33,2.34,.86)]],'metal','mid',1,1)
pipe('Exhaust',[(.40,.55,.50),(.44,1.0,.56),(.40,1.35,.80),(.34,1.95,.84),(.33,2.40,.80),(.33,2.68,.84)],.036,'metal',12,4); hexpipe('ExhaustTip',.33,.84,[(.038,2.60),(.052,2.63),(.052,2.76),(.042,2.76),(.040,2.66)],'metal',0,16)
pipe('BarHoop',[(-.63,-.14,1.88),(-.58,-.30,2.02),(0,-.38,2.045),(.58,-.30,2.02),(.63,-.14,1.88)],.020,'metal',8,5,False)
for i in range(3): x=.105+i*.205; round_lamp(f'RoofLamp{i+1}',x,-.435+x*x*.20,2.045-x*x*.09,.074); pipe(f'RoofLampFoot{i+1}',[(x,-.375+x*x*.2,1.90),(x,-.37+x*x*.2,1.92)],.014,k=6)
pipe('Aerial',[(.56,.86,1.86),(.59,.98,2.05),(.60,1.08,2.16)],.006,'tyre',5,both=False)
pipe('TowHook',[(.16,-2.45,.80),(.16,-2.56,.77),(.16,-2.58,.71),(.16,-2.50,.69)],.013,'cream',6,4)
for o in C.objects: # even offset throws spikes at the wing corners
    if o.name[:-1] in('WingF','Haunch'): o.modifiers['s'].use_even_offset=False
bpy.data.objects.remove(bpy.data.objects['DiffHalfR'])
# ---- chop: pull everything above the waist down, lamps move as one so they stay round
f=lambda z:z if z<1.30 else 1.30+(z-1.30)*.80
for o in C.objects:
    if o.name.startswith(('Wheel','Spare','Coil','Bypass')): continue
    if o.name.startswith('RoofLamp') and 'Foot' not in o.name: 
        for v in o.data.vertices: v.co.z-=.125; v.co.y+=.02
    else:
        for v in o.data.vertices: v.co.z=f(v.co.z)
if os.environ.get('COUNT'):
    from collections import Counter; import re; dg=bpy.context.evaluated_depsgraph_get(); c=Counter()
    for o in C.objects: m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); c[re.sub(r'\d*[LR]?$','',o.name)]+=len(m.loop_triangles)
    print('>',c.most_common(22))
finish('sandskip',night=False,shots=(('front34',(4.6,-6.6,1.5),70),('rear34',(4.4,6.6,2.3),70),('side',(12,0,1.0),92),('front',(0,-9.5,1.1),92)))
