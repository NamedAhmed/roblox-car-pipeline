# Glasswing: near-future street racer for wet neon nights.
# Mood: low, clean, silent.  Length 4.8, width 2.06, height 1.07.
# Wheelbase 2.8, tyres .70 by .26 front, .75 by .32 rear.
# Remembered for: one clear teardrop canopy from nose to tail, rear wings standing off it with open air between.
# Budget: 35,000 triangles.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from car_kit import *
sin,cos,rad=math.sin,math.cos,math.radians
M['paint']=mat('paint',(.004,.040,.026),.24,.55); M['metal']=mat('satin',(.16,.165,.17),.34,.85); M['tyre']=mat('rubber',(.013,.013,.014),.62)
M['lamp']=mat('line',(.80,.93,1),.3,0,3.2); M['red']=mat('redline',(1,.025,.03),.3,0,2.4)
def pearl(): # colour turns from bottle green to blue as the panel curves away, under a clear coat
    t=M['paint'].node_tree; b=t.nodes['Principled BSDF']; w=t.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value=.35; m=t.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; m.inputs[6].default_value=(.006,.082,.044,1); m.inputs[7].default_value=(.015,.105,.095,1)
    t.links.new(w.outputs['Facing'],m.inputs[0]); t.links.new(m.outputs[2],b.inputs['Base Color']); b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.04
def clear(): # see-through but still mirrors the lights at a shallow angle
    M['glass']=mat('canopy',(.5,.6,.56),.03); t=M['glass'].node_tree; n=t.nodes; w=n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value=.22; a=n.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(.72,.84,.80,1); g=n.new('ShaderNodeBsdfGlossy'); g.inputs[0].default_value=(.85,.95,.93,1); g.inputs['Roughness'].default_value=.03; m=n.new('ShaderNodeMixShader')
    t.links.new(w.outputs['Fresnel'],m.inputs[0]); t.links.new(a.outputs[0],m.inputs[1]); t.links.new(g.outputs[0],m.inputs[2]); t.links.new(m.outputs[0],n['Material Output'].inputs[0])
pearl(); clear()
# ---- helpers the kit does not have
def cr(p,n):
    p=[V(q) for q in p]; e=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; o=[]
    for i in range(1,len(e)-2):
        a,b,c,d=e[i-1:i+3]
        for j in range(n): t=j/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-1]]
def skin(n,rows,m='paint',mode='pair',u=3,v=3,bev=.005,thick=.016):
    a=[cr(r,v) for r in rows]; g=list(zip(*[cr(c,u) for c in zip(*a)])); r=loft(n,g,m,mode,bev,thick)
    for o in (r if isinstance(r,tuple) else (r,)): 
        if 's' in o.modifiers: o.modifiers['s'].use_even_offset=False
        if 'b' in o.modifiers: o.modifiers['b'].angle_limit=.9; o.modifiers['b'].segments=1
    return r
def pipe(n,pts,r,m='metal',k=8,div=5,both=True):
    p=cr(pts,div) if len(pts)>2 else [V(q) for q in pts]; P=[]; u=None; N=len(p)
    for i in range(N):
        d=(p[min(i+1,N-1)]-p[max(i-1,0)]).normalized(); u=(d.orthogonal() if u is None else u-d*u.dot(d)).normalized(); w=d.cross(u); P+=[p[i]+(u*cos(j*2*pi/k)+w*sin(j*2*pi/k))*r for j in range(k)]
    F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(N-1) for j in range(k)]+[tuple(range(k)),tuple(range((N-1)*k,N*k))]
    obj(n+('L' if both else ''),P,F,m,0,0,True)
    if both: obj(n+'R',[flip(q) for q in P],F,m,0,0,True)
def pick(pts,k): t=cr([(0,y,z) for y,z in pts],8); return [t[round(i*(len(t)-1)/(k-1))] for i in range(k)]
def arc(c,R,a0,a1,k): return [(c[1]-R*cos(rad(a0+(a1-a0)*i/(k-1))),c[2]+R*sin(rad(a0+(a1-a0)*i/(k-1)))) for i in range(k)]
def aero_wheel(n,c,R,W,rim,spin):
    h=W/2; g=.006; lathe(n+'Tyre',c,[(rim,-h*.8),(R*.90,-h),(R*.97,-h*.90),(R,-h*.55),(R,-h*.42),(R-g,-h*.40),(R-g,-h*.32),(R,-h*.30),(R,h*.30),(R-g,h*.32),(R-g,h*.40),(R,h*.42),(R,h*.55),(R*.97,h*.90),(R*.90,h),(rim+.012,h*.93),(rim,h*.80)],44,'tyre')
    lathe(n+'Rim',c,[(rim+.010,h*.84),(rim+.008,h*.95),(rim-.008,h*.95),(rim-.014,h*.70),(rim-.02,-h*.7)],44,'metal'); lathe(n+'Back',c,[(.02,h*.42),(rim-.016,h*.42)],40,'tyre')
    P=[];F=[]; N=7 # swept petals that almost close, thin dark slots between
    for i in range(N):
        b=len(P); rs=(.055,.10,.15,.20,rim-.020); q=5
        for j,r in enumerate(rs):
            tw=spin*(j/4)**1.3*.55; gap=.012/r
            for l in range(q): a=i*2*pi/N+tw+gap+(2*pi/N-2*gap)*l/(q-1); P.append((c[0]+h*(.70+.24*sin(pi*(.25+.55*j/4)))-.010*(l==0),c[1]+r*cos(a),c[2]+r*sin(a)))
        F+=[(b+j*q+l,b+j*q+l+1,b+(j+1)*q+l+1,b+(j+1)*q+l) for j in range(4) for l in range(q-1)]
    obj(n+'PetalL',P,F,'metal',0,.008,True); obj(n+'PetalR',[flip(p) for p in P],F,'metal',0,.008,True)
    lathe(n+'Cap',c,[(0,h*.96),(.030,h*.95),(.046,h*.88),(.050,h*.6)],20,'paint')
FC,RC=(.865,-1.45,.35),(.855,1.36,.375); aero_wheel('WheelF',FC,.35,.26,.245,1); aero_wheel('WheelR',RC,.375,.32,.262,1)
# ---- canopy: elliptical sections along one spine. y, half width, base z, top z
CAN=[(-2.06,.10,.505,.520),(-1.70,.27,.560,.625),(-1.20,.445,.625,.780),(-.60,.580,.680,.955),(.05,.630,.715,1.060),(.62,.575,.735,1.062),(1.20,.405,.755,.985),(1.75,.235,.775,.880),(2.10,.12,.785,.812)]
def station(y,grow=0):
    p=cr([(a,b,c) for _,a,b,c in CAN],12); q=cr([(a,0,0) for a,*_ in CAN],12); i=max([0]+[i for i in range(len(q)-1) if q[i][0]<=y]); t=min(1,max(0,(y-q[i][0])/(q[i+1][0]-q[i][0]))); e=p[i].lerp(p[i+1],t); return e[0]+grow,e[1],e[2]+grow
def hoop(y,g=0,n=9): w,b,t=station(y,g); return [(w*sin(i*pi/2/(n-1))**.9,y,b+(t-b)*cos(i*pi/2/(n-1))**.85) for i in range(n)]
ys=[-2.06+4.16*i/28 for i in range(29)]
secs=[hoop(y,0,10) for y in ys]; loft('Windscreen',[[s[j] for s in secs] for j in range(10)],'glass','mid',0,0); [setattr(p,'use_smooth',True) for p in bpy.data.objects['Windscreen'].data.polygons]
edge=lambda y,g=.012:(station(y)[0]+g,y,station(y)[1]-.004)
pipe('CanopySeal',[edge(-2.05+4.13*i/12,.004) for i in range(13)],.0085,'metal',5,2)
for i,y in enumerate((-.42,.70)): w=[(x*.985,yy+(.10 if i==0 else -.05)*(1-(z-station(y)[1])/(station(y)[2]-station(y)[1])),z-.012) for x,yy,z in hoop(y,-.012,7)]; pipe(f'Hoop{i+1}',[flip(p) for p in w[::-1]][:-1]+w,.013,'tyre',6,2,False)
# ---- inside: tub, seats, dash, yoke
core('Tub',[(-1.30,.30,.36,.16,.40),(-.80,.62,.52,.15,.46),(.55,.62,.52,.15,.46),(.80,.44,.44,.16,.60)],'tyre')
core('Spine',[(.82,.40,.42,.15,.70),(1.40,.25,.26,.18,.725),(2.05,.12,.09,.24,.755)],'tyre')
core('NoseBox',[(-2.24,.62,.62,.16,.41),(-1.88,.56,.40,.15,.48),(-1.30,.52,.40,.15,.54),(-.86,.56,.46,.15,.60)],'tyre')
skin('Seat',[[(.10,-.28,.50),(.10,.12,.48),(.10,.32,.66),(.13,.46,.88)],[(.15,-.30,.46),(.15,.13,.42),(.15,.39,.64),(.17,.50,.92)],[(.39,-.30,.46),(.39,.13,.42),(.39,.39,.64),(.36,.50,.92)],[(.44,-.28,.50),(.44,.12,.48),(.44,.32,.66),(.40,.46,.88)]],'metal','pair',2,3,.004,.03)
skin('Dash',[[(0,-1.02,.655),(0,-.72,.70),(0,-.68,.60)],[(.28,-.98,.645),(.28,-.70,.69),(.28,-.66,.59)],[(.44,-.88,.62),(.48,-.64,.655),(.48,-.60,.57)]],'metal','mid',3,2)
pipe('Yoke',[(.17,-.46,.72),(.18,-.47,.63),(.27,-.48,.605),(.36,-.47,.63),(.37,-.46,.72)],.012,'tyre',6,4,False); pipe('YokeStem',[(.27,-.70,.62),(.27,-.48,.615)],.016,'tyre',6,both=False)
# ---- nose: blade over a dark slot, light line inside the slot, chin under it
top=[(0,-2.44),(.30,-2.42),(.60,-2.32),(.84,-2.10),(.965,-1.86)]
skin('Nose',[[(0,-2.44,.395),(0,-2.36,.435),(0,-2.085,.505)],[(.30,-2.42,.395),(.29,-2.33,.438),(.24,-2.02,.520)],[(.60,-2.32,.400),(.56,-2.22,.455),(.50,-1.99,.535)],[(.84,-2.10,.405),(.79,-2.05,.470),(.74,-1.95,.545)],[(.965,-1.86,.410),(.945,-1.875,.460),(.90,-1.89,.515)]],'paint','mid',3,2)
skin('SlotBack',[[(x*.965,y+.075,.395),(x*.965,y+.12,.140)] for x,y in top],'tyre','mid',2,1,0,0)
skin('Lamp',[[(x*.972,y+.052,.352+.012*x),(x*.972,y+.054,.340+.012*x)] for x,y in ((.24,-2.427),(.42,-2.392),(.60,-2.32),(.84,-2.10),(.945,-1.90))],'lamp','pair',3,1,0,.010)
skin('Chin',[[(x,y+.012,.292+.01*x),(x*1.01,y-.004,.235),(x*.97+c,y+.055,.155)] for x,y,c in ((.36,-2.408,.10),(.60,-2.32,0),(.84,-2.10,0),(.965,-1.86,0))],'paint','pair',3,2)
skin('Splitter',[[(x*1.01,y-.045,.118),(x*.90,y+.16,.128)] for x,y in top],'tyre','mid',2,1,.003,.012)
for i in range(3): z=.262-i*.036; pipe(f'MouthBar{i+1}',[(-.40-i*.03,-2.345,z),(0,-2.392,z),(.40+i*.03,-2.345,z)],.007,'metal',5,3,False)
# ---- front wings: valley beside the glass, crown over the tyre
Y=(-2.0,-1.62,-1.22,-.80)
skin('Bonnet',[[edge(y) for y in Y],[(.36,Y[0],.507),(.50,Y[1],.555),(.60,Y[2],.625),(.68,Y[3],.690)],[(.60,-1.965,.535),(.66,Y[1],.640),(.71,Y[2],.690),(.775,Y[3],.700)]],'paint','pair',3,2)
k=9; s=pick([(-1.95,.545),(-1.68,.722),(-1.38,.790),(-1.05,.758),(-.70,.665)],k); a=arc(FC,.380,2,172,k)
f=lambda i:1-abs(2*i/(k-1)-1)**2.4
skin('WingF',[[(.615+.17*i/(k-1),p[1],p[2]-.030-.012*f(i)) for i,p in enumerate(s)],[(.745+.075*i/(k-1),p[1],p[2]) for i,p in enumerate(s)],[(.90+.045*f(i)+.02*i/(k-1),p[1]*.9+q[0]*.1,p[2]-.034) for i,(p,q) in enumerate(zip(s,a))],[(.955+.055*f(i),p[1]*.6+q[0]*.4,p[2]*.5+q[1]*.5-.012) for i,(p,q) in enumerate(zip(s,a))],[(.972+.043*f(i),q[0],q[1]) for i,q in enumerate(a)]],'paint','pair',3,2)
# ---- sides: door pinched hard at the waist, sill blade standing off below
Y=(-.68,-.25,.20,.60)
skin('Door',[[edge(y) for y in Y],[(.800,-.68,.690),(.780,-.25,.705),(.765,.20,.722),(.72,.58,.738)],[(.945,-.66,.610),(.905,-.25,.625),(.890,.20,.655),(.865,.56,.690)],[(.955,-.70,.500),(.850,-.25,.490),(.790,.20,.500),(.735,.52,.520)],[(.930,-.80,.330),(.840,-.25,.290),(.780,.20,.280),(.730,.50,.280)]],'paint','pair',3,3)
skin('Sill',[[(.93,-1.00,.285),(.90,-.35,.245),(.93,.35,.240),(.95,.93,.265)],[(.985,-.99,.225),(.985,-.35,.190),(1.00,.35,.185),(1.0,.96,.215)],[(.93,-.97,.135),(.93,-.35,.125),(.95,.35,.125),(.95,.90,.160)]],'paint','pair',2,3)
skin('SillGap',[[(.70,-.98,.31),(.70,.90,.31)],[(.93,-.98,.20),(.93,.90,.20)]],'tyre','pair',1,3,0,.01)
skin('WingVent',[[(.955,-.985,.62),(.945,-.985,.36)],[(.90,-.83,.64),(.88,-.83,.34)]],'tyre','pair',1,2,.002,.010)
# ---- body behind the doors: narrow, tapering with the glass
Y=(.62,1.05,1.55,2.08)
skin('Flank',[[edge(y) for y in Y],[(.625,.62,.62),(.455,1.05,.64),(.30,1.55,.67),(.15,2.08,.72)],[(.60,.62,.38),(.42,1.05,.40),(.28,1.55,.45),(.14,2.08,.56)]],'paint','pair',3,2)
# ---- rear wings: closed shells with their own inner wall, open air to the body
k=11; s=pick([(.50,.700),(.86,.835),(1.30,.908),(1.80,.858),(2.36,.735)],k); a=arc(RC,.408,8,150,k)
f=lambda i:1-abs(2*i/(k-1)-1)**2.6
skin('Haunch',[[(.665+.0*i,p[1]+.02,max(.46,p[2]-.32)) for i,p in enumerate(s)],[(.655+.10*(1-f(i))*(i<k/2),p[1],p[2]-.055) for i,p in enumerate(s)],[(.755+.05*(1-f(i))*(i<k/2),p[1],p[2]) for i,p in enumerate(s)],[(.915+.055*f(i),p[1]*.94+q[0]*.06,p[2]-.045) for i,(p,q) in enumerate(zip(s,a))],[(.955+.075*f(i),p[1]*.62+q[0]*.38,p[2]*.50+q[1]*.50-.01) for i,(p,q) in enumerate(zip(s,a))],[(.965+.062*f(i),q[0],q[1]) for i,q in enumerate(a)]],'paint','pair',3,2)
for i,(y,z,zz) in enumerate(((.95,.70,.755),(1.62,.725,.795))): x=edge(y)[0]; skin(f'Bridge{i+1}',[[(x-.02,y-.10,z),(x-.02,y,z+.012),(x-.02,y+.14,z-.008)],[(.68,y-.02,zz),(.68,y+.07,zz+.010),(.68,y+.18,zz-.010)]],'paint','pair',1,2,.003,.014)
skin('IntakeBlade',[[(.80,.60,.60),(.80,.95,.62)],[(.93,.54,.585),(.965,.90,.60)]],'metal','pair',1,1,.003,.010)
# ---- tail: blade, slot with the red line, lower lip, diffuser
tl=[(0,2.235),(.30,2.255),(.62,2.33),(.86,2.32),(.965,2.20)]
skin('TailBlade',[[(x*.99,y-.20+.05*(x>.7),.775-.02*x),(x,y-.06,.785-.02*x),(x,y+.06,.768-.02*x)] for x,y in tl],'paint','mid',3,2,.004,.014)
skin('TailSlot',[[(x*.96,y-.055,.745-.02*x),(x*.96,y-.065,.640)] for x,y in tl],'tyre','mid',2,1,0,0)
skin('TailLamp',[[(x*.972,y-.030,.708-.012*x),(x*.972,y-.031,.696-.012*x)] for x,y in tl],'red','mid',3,1,0,.010)
skin('TailLip',[[(x,y+.020,.652),(x*1.0,y+.035,.610),(x*.97,y-.03,.545)] for x,y in tl],'paint','mid',3,2)
skin('TailMesh',[[(x*.95,y-.05,.56),(x*.93,y-.09,.36)] for x,y in tl[:4]],'tyre','mid',2,1,0,.01)
skin('Diffuser',[[(x,1.80,.135),(x,2.10,.20),(x,2.26-.05*(x>.6),.330)] for x in(0,.35,.70)],'tyre','mid',1,2,.003,.014)
for i in range(4): x=.09+i*.175; loft(f'DiffuserFin{i+1}',[[(x,1.90,.15),(x,2.12,.21),(x,2.27-.02*i,.335)],[(x,1.92,.115),(x,2.10,.130),(x,2.28-.02*i,.235)]],'metal','pair',.002,.010)
# ---- what shows through the gaps: arms, half shafts, dampers lying flat
pipe('RearArm',[(.30,1.10,.50),(.55,1.24,.52),(.72,1.36,.50)],.017); pipe('RearArmB',[(.28,1.66,.50),(.55,1.50,.52),(.72,1.36,.50)],.017); pipe('Shaft',[(.25,1.36,.375),(.75,1.36,.375)],.026); pipe('Damper',[(.34,1.22,.60),(.62,1.34,.56)],.030,k=12); pipe('FrontArm',[(.48,-1.25,.30),(.76,-1.45,.28)],.016); pipe('FrontArmB',[(.48,-1.68,.30),(.76,-1.45,.28)],.016)
# ---- mirror stalks: thin camera blades
skin('Mirror',[[(.80,-.56,.735),(.80,-.47,.735)],[(.90,-.545,.795),(.90,-.485,.795)],[(1.0,-.53,.815),(1.0,-.44,.815)]],'paint','pair',3,1,.004,.016)
if os.environ.get('COUNT'):
    from collections import Counter; import re; dg=bpy.context.evaluated_depsgraph_get(); c=Counter()
    for o in C.objects: m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); c[re.sub(r'\d*[LR]?$','',o.name)]+=len(m.loop_triangles)
    print('>',c.most_common(16))
bpy.context.view_layer.update()
finish('glasswing',shots=(('front34',(4.6,-6.6,1.9),60),('rear34',(4.2,6.4,3.9),58),('side',(12,0,1.0),76),('front',(0,-9.5,1.5),80)))
