# sh tools/bl.sh tools/cabin_parts.py   makes the interior kit once. Out: art/cabins/parts.glb and parts.json. Then: python tools/bring_mods.py cabins
# Names are Part__Material. Points are given the Roblox way (right, up, back) from the seat row: x = 0 in the middle of the car, y = 0 the seat base, z = 0 the seat.
# Reference cabin: 5.2 wide inside. The game stretches Shell and Dash to the car. Seats, wheels and dials keep their size, people do not stretch.
import os
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(HERE+'/mods_parts.py',encoding='utf8').read()
exec(src.split('# ---- tyre')[0].replace('/art/mods/','/art/cabins/'))
def Q(x,y,z): return V((-x,z,y))
def bx(name,c,s,bev=.05,tip=0): box(name,Q(*c),(s[0],s[2],s[1]),bev,mathutils.Euler((tip,0,0)))
def slab(name,out,z0,z1): # an outline of (x, y) pushed from z0 to z1
    loft(name,[[Q(x,y,z0) for x,y in out],[Q(x,y,z1) for x,y in out]])
def ribbon(name,pts,w0,w1): # a panel across the car: pts (y, z) down the middle, from x = w0 to w1
    grid(name,[[Q(x,y,z) for y,z in pts] for x in(w0,w1)]); grid(name,[[Q(x,y-.0,z) for y,z in pts] for x in(w0,w1)],flip=True)
def pad(name,prof,w,side=.16,n=10): # soft cushion: prof (y, z) closed outline, bulging across the width w
    S=[]
    for i in range(n+1):
        u=-1+2*i/n; e=1-abs(u)**6*.22; cy=sum(p[0] for p in prof)/len(prof); cz=sum(p[1] for p in prof)/len(prof)
        S.append([Q(u*w/2,cy+(y-cy)*e,cz+(z-cz)*e) for y,z in prof])
    loft(name,S)
def back(name,y0,y1,z0,lean,t,w0,w1,n=8,round_=.25): # seat back: from y0 up to y1, leaning back
    S=[]
    for i in range(n+1):
        u=i/n; y=y0+(y1-y0)*u; z=z0+lean*u; w=w0+(w1-w0)*u; w*=1-max(0,u-(1-round_))**2/round_**2*.35; k=t*(1-.35*u)
        S.append([Q(w/2*cos(a)*(1 if abs(cos(a))>.3 else 1),y,z+k/2*sin(a)) for a in[2*pi*j/20 for j in range(20)]])
    loft(name,S)
def superback(name,y0,y1,z0,lean,t,w,n=7,top=.6): # squarer seat back
    S=[]
    for i in range(n+1):
        u=i/n; c=1 if u<.8 else 1-(u-.8)/.2*(1-top)*.6; y=y0+(y1-y0)*u; z=z0+lean*u; r=[]
        for j in range(20):
            a=2*pi*j/20; q=lambda v:abs(v)**.45*(1 if v>=0 else -1); r.append(Q(w/2*c*q(cos(a)),y,z+t/2*q(sin(a))*(1-.25*u)))
        S.append(r)
    loft(name,S)
# ---- seats. Cushion top at y = .85, back to y = 2.9
# Race: one shell, high sides, belts
S=[]
for i in range(13):
    u=i/12; y=.35+2.75*u; z=.62+.62*u; w=1.0-.12*u if u<.55 else 1.0-.12*u-.16*sin((u-.55)/.45*pi/2); d=.50*(1-abs(u-.25))+.12
    S.append([Q(x*w,y,z-d*abs(x)**3) for x in[-1+2*j/14 for j in range(15)]])
grid('SeatRace__Shell',S); grid('SeatRace__Shell',[[p+V((0,.07,0)) for p in r] for r in S],flip=True)
for s in(-1,1): grid('SeatRace__Shell',[[r[0 if s<0 else -1],r[0 if s<0 else -1]+V((0,.07,0))] for r in S],flip=s<0)
for y0,y1 in((.95,1.6),(1.66,2.3),(2.38,2.95)): superback('SeatRace__Seat',y0,y1,.55+(y0-.35)*.225,(y1-y0)*.225,.22,1.25)
pad('SeatRace__Seat',[(.42,.55),(.42,-.95),(.80,-1.02),(.92,-.9),(.74,.55)],1.35)
for s in(-1,1): bx('SeatRace__Shell',(s*.80,.68,-.2),(.16,.62,1.5),.07); bx('SeatRace__Belt',(s*.26,1.95,.70),(.13,1.75,.03),.01,-.22)
bx('SeatRace__Belt',(0,.95,-.1),(1.3,.03,.13),.01); bx('SeatRace__Steel',(0,1.0,-.1),(.2,.07,.2),.03)
# Sport: bolsters, separate headrest
pad('SeatSport__Seat',[(.42,.6),(.42,-1.0),(.78,-1.1),(.92,-.95),(.80,.0),(.76,.6)],1.12)
superback('SeatSport__Seat',.8,2.38,.62,.42,.34,1.1)
for s in(-1,1):
    bx('SeatSport__Side',(s*.72,.72,-.2),(.36,.56,1.6),.14)
    S=[]
    for i in range(9):
        u=i/8; y=.75+1.62*u; z=.50+.42*u-.16*sin(u*pi); r=.17-.05*u; S.append([Q(s*(.70-.06*u)+r*cos(a),y,z+r*1.35*sin(a)) for a in[2*pi*j/12 for j in range(12)]])
    loft('SeatSport__Side',S)
superback('SeatSport__Side',2.52,3.0,1.06,.08,.24,.74); tube('SeatSport__Steel',Q(-.2,2.3,1.05),Q(-.2,2.6,1.08),.03,8); tube('SeatSport__Steel',Q(.2,2.3,1.05),Q(.2,2.6,1.08),.03,8)
# Classic: fat pleats, piping
for i in range(6):
    x=-.72+i*.288; pad('SeatClassic__Seat',[(.42,.6),(.42,-1.0),(.70,-1.12),(.90,-1.0),(.93,-.5),(.84,.6)],.30,n=6)
    for v in list(bmof('SeatClassic__Seat').verts)[-77:]: v.co.x-=x
    superback('SeatClassic__Seat',.84,2.35,.62,.40,.36,.30,top=.95)
    for v in list(bmof('SeatClassic__Seat').verts)[-160:]: v.co.x-=x
path('SeatClassic__Trim',[Q(-.88,.55,-1.02),Q(-.88,.84,-1.12),Q(.88,.84,-1.12),Q(.88,.55,-1.02)],.035,8)
path('SeatClassic__Trim',[Q(-.88,.9,.58),Q(-.88,2.3,.98),Q(-.7,2.42,1.0),Q(.7,2.42,1.0),Q(.88,2.3,.98),Q(.88,.9,.58)],.035,8)
# ---- wheels. Origin: hub, facing the driver along +z, .55 radius
def rim(name,r,t,n=48,flat=0,sq=1):
    pts=[]
    for i in range(n):
        a=2*pi*i/n; x,y=r*cos(a),r*sin(a); y=max(y,-r+flat); pts.append((x,y))
    G=[]
    for i,(x,y) in enumerate(pts):
        l=math.hypot(x,y); u=(x/l,y/l); G.append([Q(x+u[0]*t*cos(b),y+u[1]*t*cos(b),t*sq*sin(b)) for b in[2*pi*j/10 for j in range(10)]])
    grid(name,G,True,True)
def disc(name,r,z0,z1,n=24): loft(name,[[Q(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for i in range(n)] for z in(z0,z1)])
rim('WheelRace__Grip',.54,.058,flat=.17); disc('WheelRace__Dark',.13,-.10,.03)
for a in(0,pi,-pi/2): r=.52 if a!=-pi/2 else .36; tube('WheelRace__Steel',Q(.1*cos(a),.1*sin(a),-.05),Q(r*cos(a),r*sin(a),0),.035,8)
bx('WheelRace__Mark',(0,.54,0),(.1,.125,.125),.02)
rim('WheelSport__Grip',.55,.062); disc('WheelSport__Dark',.19,-.10,.05); 
for a in(.12,pi-.12,-pi/2): bx('WheelSport__Dark',(.34*cos(a),.34*sin(a),-.02),(.36 if a!=-pi/2 else .14,.13 if a!=-pi/2 else .36,.05),.02)
disc('WheelSport__Steel',.07,.05,.065)
rim('WheelClassic__Grip',.62,.036); rim('WheelClassic__Steel',.36,.018); disc('WheelClassic__Steel',.13,-.08,.04)
for a in(.25,pi-.25,-pi/2): tube('WheelClassic__Steel',Q(.1*cos(a),.1*sin(a),-.02),Q(.61*cos(a),.61*sin(a),0),.026,8)
tube('Column__Dark',Q(0,0,-.08),Q(0,-.02,-1.0),.085,12)
for s in(-1,1): tube('Column__Dark',Q(s*.08,0,-.24),Q(s*.42,.05,-.2),.022,8)
# ---- dash. 5.2 wide, face at z = -2.75, top at y = 2.32
sec=lambda x:[(x,2.30,-3.95),(x,2.34,-3.2),(x,2.30,-2.86),(x,2.20,-2.74),(x,1.98,-2.76),(x,1.72,-2.86),(x,1.45,-3.05),(x,1.30,-3.6),(x,1.30,-3.95)]
def dash(name,f=lambda p,u:p,n=16): loft(name,[[Q(*f(p,-1+2*i/n)) for p in sec(-2.6+5.2*i/n)] for i in range(n+1)])
dash('DashSport__Dash'); bx('DashSport__Accent',(0,1.90,-2.76),(5.0,.10,.05),.02); bx('DashSport__Dark',(0,1.62,-2.82),(1.05,.5,.16),.04)
for x in(-2.2,2.2,-.36,.36): bx('DashSport__Dark',(x,2.1,-2.74),(.42 if abs(x)>1 else .5,.16,.06),.03)
dash('DashRace__Dash',lambda p,u:(p[0],p[1] if p[1]>2 else p[1]+.3,p[2])); bx('DashRace__Accent',(0,2.02,-2.72),(1.2,.42,.05),.03)
for i in range(5): x=-.44+.22*i; tube('DashRace__Steel',Q(x,1.95,-2.70),Q(x,2.02,-2.58),.022,8); disc_=0
for x in(-2.45,2.45): tube('DashRace__Bar',Q(x,.0,-2.6),Q(x*.98,3.8,-1.2),.085,12); tube('DashRace__Bar',Q(x*.98,3.8,-1.2),Q(x*.98,3.8,1.2),.085,12); tube('DashRace__Bar',Q(x,0,1.3),Q(x*.98,3.8,1.2),.085,12)
tube('DashRace__Bar',Q(-2.4,3.8,-1.2),Q(2.4,3.8,-1.2),.085,12); tube('DashRace__Bar',Q(-2.4,3.8,1.2),Q(2.4,3.8,1.2),.085,12); tube('DashRace__Bar',Q(-2.45,.3,1.3),Q(2.4,3.7,1.2),.07,12)
dash('DashClassic__Dash',lambda p,u:(p[0],p[1] if p[1]>2.25 else p[1]+.12,p[2]+(.05 if p[1]<2.25 else 0))); bx('DashClassic__Accent',(0,2.04,-2.70),(4.9,.36,.06),.03)
path('DashClassic__Steel',[Q(-2.5,2.25,-2.67),Q(2.5,2.25,-2.67)],.022,8); path('DashClassic__Steel',[Q(-2.5,1.84,-2.67),Q(2.5,1.84,-2.67)],.022,8)
bx('DashClassic__Steel',(0,2.04,-2.66),(.72,.26,.04),.03)
for x in(-.5,.5): tube('DashClassic__Steel',Q(x,2.04,-2.7),Q(x,2.04,-2.58),.06,12)
# ---- dials: hood and face. Origin: middle of the face, the game writes on the part called Face
def hood(name,w,h,d):
    S=[]
    for z in(-.35,d):
        S.append([Q(w*cos(a),max(h*sin(a),-.18),z) for a in[pi*j/16 for j in range(17)]])
    grid(name,S); grid(name,[[p+V((0,0,-.05)) for p in r] for r in S],flip=True); grid(name,[S[1],[p+V((0,0,-.05)) for p in S[1]]])
hood('Dials__Dark',.82,.42,.26); bx('Dials__Face',(0,.03,0),(1.44,.54,.03),.0)
# ---- middle: tunnel, lever, handbrake, pedals
slab('Console__Dash',[(-.36,0),(.36,0),(.33,.72),(.24,.82),(-.24,.82),(-.33,.72)],-3.0,.9)
tube('Console__Steel',Q(0,.78,-1.35),Q(0,1.32,-1.28),.03,8); loft('Console__Dark',[[Q(r*cos(2*pi*i/14),1.38+q,-1.27+r*sin(2*pi*i/14)) for i in range(14)] for q,r in((-.09,.03),(-.05,.085),(.03,.09),(.08,.05))])
loft('Console__Dark',[[Q(r*cos(2*pi*i/12),y,-1.35+r*sin(2*pi*i/12)) for i in range(12)] for y,r in((.80,.2),(.88,.13),(.98,.05))]); tube('Console__Dark',Q(.12,.85,-.55),Q(.12,1.12,-1.0),.045,10)
for x,w in((-.38,.2),(0,.24),(.34,.17)): bx('Pedals__Steel',(x,.62,-3.35),(w,.3,.04),.02,-.5); tube('Pedals__Steel',Q(x,.7,-3.4),Q(x,1.25,-3.6),.025,6)
# ---- shell: everything round you. 5.2 wide, floor y = 0, roof y = 3.95. Its skin faces inwards
def pan(name,rows,t=.05): G=[[Q(*p) for p in r] for r in rows]; grid(name,G); grid(name,G,flip=True)
W=2.6
pan('Shell__Floor',[[(-W,0,z),(W,0,z)] for z in(-3.9,-1.8,1.5)]); pan('Shell__Floor',[[(-W,y,-3.9),(W,y,-3.9)] for y in(0,2.3)]); pan('Shell__Lining',[[(-W,y,1.55),(W,y,1.55)] for y in(0,2.6)])
pan('Shell__Cowl',[[(x*(1-.12*u),2.30-.10*u*u,-3.9-1.0*u) for x in(-W,-1.3,0,1.3,W)] for u in(0,.5,1)])
top=lambda x:3.95-.16*(x/2.1)**2
pan('Shell__Lining',[[(x,top(x),z) for x in(-2.1,-1.4,-.7,0,.7,1.4,2.1)] for z in(-1.35,-.4,.6,1.5)])
for s in(-1,1):
    tube('Shell__Lining',Q(s*2.55,2.25,-3.75),Q(s*2.08,3.80,-1.35),.12,10); tube('Shell__Lining',Q(s*2.08,3.78,-1.4),Q(s*2.08,3.78,1.5),.12,10)
    tube('Shell__Lining',Q(s*2.52,2.2,1.05),Q(s*2.1,3.82,1.0),.19,10)
    # door: card, pull, armrest, sill, winder
    pan('Shell__Door',[[(s*(W-.02),.1,z),(s*(W-.12),1.2,z),(s*(W-.10),2.05,z),(s*(W+.05),2.22,z)] for z in(-3.6,-2.6,-1,1.3)])
    bx('Shell__Seat',(s*(W-.16),1.62,-.9),(.10,.62,2.6),.05); bx('Shell__Dark',(s*(W-.28),1.28,-.7),(.30,.14,1.7),.06); bx('Shell__Steel',(s*(W-.20),1.85,-1.9),(.06,.08,.42),.03); bx('Shell__Dark',(s*(W-.03),2.24,-1.1),(.20,.07,4.9),.03)
tube('Shell__Lining',Q(-2.1,3.82,-1.35),Q(2.1,3.82,-1.35),.10,10)
bx('Mirror__Dark',(0,3.42,-1.62),(1.0,.26,.09),.04); bx('Mirror__Glass',(0,3.42,-1.565),(.92,.19,.02),.0); tube('Mirror__Dark',Q(0,3.5,-1.65),Q(0,3.86,-1.5),.025,6)
for x in(-1.25,1.25): bx('Shell__Lining',(x,3.76,-1.42),(1.5,.06,.4),.03,.35)
P={k:v for k,v in P.items()}
exec(src.split('KEEP=')[1].split('\n',1)[1])
