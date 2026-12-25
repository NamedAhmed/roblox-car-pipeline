# Blender -b -t 8 -P tools/cabin_parts2.py  (append -- --draft for quick proofs)
"""Cockpit parts in studs. X right, Y up, Z back. Keep the wheel at its hub,
instruments at the display origin and everything else at seat or row origin.
The game scales only Shell and Dash along X, from 5.2 studs inside width.
"""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
with open(HERE+'/mods_parts.py', encoding='utf8') as f:
    src=f.read()
exec(src.split('# ---- tyre')[0].replace('/art/mods/','/art/cabins2/'))
from math import hypot, radians, sqrt
from mathutils import Matrix

def Q(x,y,z): return V((-x,z,y))

def part(name):
    global prefix
    prefix=name+'__'

def key(m): return prefix+m

def rect(w,h,r,n=2):
    a,b=w/2,h/2
    r=min(r,a*.998,b*.998)
    if r<=0: return [(a,b),(-a,b),(-a,-b),(a,-b)]
    return [(sx*(a-r)+r*cos(t),sy*(b-r)+r*sin(t))
            for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for t in [(i+j/n)*pi/2 for j in range(n+1)]]

def sections(m,rows,loop=False):
    rings=[[Q(*p) for p in row] for row in rows]
    if loop: grid(key(m),rings,True,True)
    else: loft(key(m),rings)

def panel(m,c,size,r=.02,b=.006,axis=2,n=2,warp=None):
    """Radius in the face plane is independent of the edge break."""
    i,j=((2,1),(0,2),(0,1))[axis]
    d=size[axis]/2
    b=min(b,d*.85,size[i]*.24,size[j]*.24)
    def point(x,y,z):
        p=list(c)
        p[i]+=x
        p[j]+=y
        p[axis]+=z
        return warp(*p) if warp else p
    sections(m,[[point(x,y,z) for x,y in rect(size[i]-2*e,size[j]-2*e,max(.0002,r-e) if r else 0,n)]
                for z,e in ([(-d,b),(-d+b,0),(d-b,0),(d,b)] if b else [(-d,0),(d,0)])])

def block(m,c,s): panel(m,c,s,0,0)
def rod(m,a,b,r,n=10,r2=None): tube(key(m),Q(*a),Q(*b),r,n,r2)
def spin(m,profile,n=24,axis=2,center=(0,0),loop=False):
    def p(d,x,y):
        x+=center[0]
        y+=center[1]
        return ((d,y,x),(x,d,y),(x,y,d))[axis]
    sections(m,[[p(d,r*cos(i*2*pi/n),r*sin(i*2*pi/n)) for i in range(n)] for d,r in profile],loop)

def cord(m,pts,r=.008,n=5,closed=False):
    # Transport the section through bends to avoid twisting the seam.
    pts=list(map(V,pts))
    rows=[]
    for i,p in enumerate(pts):
        tangent=(pts[(i+1)%len(pts) if closed else min(i+1,len(pts)-1)]-
                 pts[i-1 if closed or i else 0]).normalized()
        if not i: normal=tangent.orthogonal().normalized()
        side=tangent.cross(normal).normalized()
        normal=side.cross(tangent)
        rows.append([p+r*(normal*cos(2*pi*j/n)+side*sin(2*pi*j/n)) for j in range(n)])
    sections(m,rows,closed)

def stitch(pts,step=.058,r=.0035):
    a=V(pts[0])
    for p in pts[1:]:
        b=V(p)
        n=max(1,round((b-a).length/step))
        for i in range(n):
            rod('Stitch',a.lerp(b,(i+.08)/n),a.lerp(b,(i+.86)/n),r,3)
        a=b

def sidewall(m,stations):
    # Upholstery section at each height, with changing depth and corner roll.
    sections(m,[[(x+u,y,z+v) for u,v in rect(w,d,r,2)] for y,x,z,w,d,r in stations])

def seat(style):
    part('Seat'+style)
    race=style=='Race'
    classic=style=='Classic'
    util=style=='Utility'
    lounge=style=='Lounge'
    lean=.17 if util else .23
    def back(y): return .51+lean*(y-.8)-.052*sin((y-.8)*3.9)
    for s in (-1,1):
        x=s*.56
        panel('Steel',(x,.065,-.19),(.14,.13,1.58),.022,.01,1,1)
        panel('Shell',(x,.23,-.2),(.17,.26,1.31),.06,.012,0,1)
        block('Dark',(x,.13,-.2),(.19,.06,1.45))
        rod('Steel',(s*.74,.62,.43),(s*.87,.62,.43),.116,14)
        rod('Shell',(s*.86,.62,.43),(s*.89,.62,.43),.09,12)
    panel('Shell',(0,.435,-.17),(1.65,.26,1.66),.20,.052,1)
    panel('Side',(0,.613,-.205),(1.58,.265,1.72),.20,.075,1)
    # Shaped squab with a waterfall front lip.
    def cushion(x,y,z): return (x,y-.08*(z+.5)+.11*x*x,z)
    def insert(x,y,z): return (x,y,z+back(y)-.106*x*x)
    if classic:
        for i in range(7):
            x=(i-3)*.162
            panel('Seat',(x,.761,-.265),(.16,.204,1.57),.079,.045,1,2,cushion)
            panel('Seat',(x,1.56,.017),(.16,1.57,.20),.077,.046,2,2,insert)
    else:
        # Sweep each insert along its curved surface. Keep the thread on
        # the same cross-sections as the leather, including the lumbar roll.
        def upholstered(a,b,isback):
            def mapped(x,t,offset):
                if isback: return insert(x,t,-.095-offset)
                return cushion(x,.85+offset,t)
            stations=[(a+.001,-.044),(a+.012,-.014),(a+.038,0),((a+b)/2,.009),
                      (b-.038,0),(b-.012,-.014),(b-.001,-.044)]
            edge=[(-.558,-.145),(-.558,-.052),(-.533,-.012),(-.443,0),(0,0),
                  (.443,0),(.533,-.012),(.558,-.052),(.558,-.145)]
            sections('Seat',[[mapped(x,t,d+e) for x,d in edge] for t,e in stations])
            for s in (-1,1):
                stitch([mapped(s*.443,t,e+.001) for t,e in stations[1:-1]],.056)
        bottom=[-1.021,-.691,-.369,-.026,.49] if util else [-1.026,-.59,-.09,.494]
        upper=[.74,1.13,1.47,1.82,2.115 if race else 2.34]
        if util: upper=[.743,1.012,1.272,1.532,1.792,2.052,2.34]
        if lounge: upper=[.731,1.55,2.344]
        for limits,isback in [(bottom,False),(upper,True)]:
            for a,b in zip(limits,limits[1:]): upholstered(a,b,isback)
        if lounge:
            # Bias quilting is clipped to the central panels.
            for start,end in zip(upper,upper[1:]):
                for sign in (-1,1):
                    for i in range(-3,4):
                        mid=.5*(start+end)
                        intercept=mid+i*.289
                        lo,hi=sorted([(v-intercept)*sign for v in (start+.038,end-.038)])
                        lo,hi=max(-.441,lo),min(.441,hi)
                        if hi-lo<.02: continue
                        xs=sorted({lo,hi}|{x for x in (0,(mid-intercept)*sign) if lo<x<hi})
                        line=[]
                        for x in xs:
                            t=intercept+x*sign
                            outer=start+.038 if t<mid else end-.038
                            f=(t-mid)/(outer-mid)
                            z=f*back(outer)+(1-f)*(back(mid)-.009)
                            line.append((x,t,z-.095-.04696*abs(x)))
                        cord('Stitch',line,.0032,4)
    # Wraparound pan and independent thigh bolsters.
    high=.13 if race else -.085 if classic else -.05 if util else 0
    for s in (-1,1):
        bog=[(-1.055,.717,.18,.22),(-.992,.755,.255,.35),(-.81,.765,.32,.46),
             (-.48,.76,.337,.55+high),(.05,.76,.35,.612+high),(.47,.73,.362,.61+high),(.62,.72,.29,.44)]
        sections('Side', [[(s*(.676+u),y+v+.30*u,z) for u,v in rect(w,d,.138)] for z,y,w,d in bog])
        line=[(s*(.676-w*.14),y+d/2-.012,z) for z,y,w,d in bog]
        cord('Trim' if classic else 'Side',line,.012)
        stitch([(x+.032*s,y+.012,z) for x,y,z in line],.079)
    # The race back stops below two open belt guides. A bridge carries the head pad.
    top=2.12 if race else 2.38
    sidewall('Shell' if race else 'Side',[(y,0,back(y)+.155,w,d,.11)
             for y,w,d in [(.45,1.38,.25),(.74,1.61,.36),(1.28,1.55,.30),(1.74,1.51,.30),
                           (top-.18,1.66 if race else 1.47,.32),(top,1.53 if race else 1.22,.22)]])
    for s in (-1,1):
        stations=[]
        for y,x,w,d in [(.65,.662,.30,.34),(.88,.671,.36,.46),(1.22,.67,.346,.55),
                        (1.54,.655,.31,.49),(1.79,.65,.305,.45),(2.03,.679,.343,.46),
                        (2.24,.639,.283,.37),(2.35,.556,.17,.24)]:
            if race and y>1.7: x+=.057
            d+=high
            stations.append((y,s*x,back(y)+.133-d*.45,w,d,.126))
        sidewall('Side',stations)
        line=[(x-s*w*.09,y,z-d/2) for y,x,z,w,d,r in stations]
        cord('Trim' if classic else 'Side',line,.012)
        stitch([(x+s*.03,y,z-.002) for x,y,z in line],.075)
    if race:
        panel('Shell',(0,2.25,back(2.25)+.116),(.23,.31,.28),.052,.02)
        sidewall('Shell',[(y,0,back(y)+.125,w,.29,.105) for y,w in
                          [(2.365,1.49),(2.48,1.31),(2.67,.99),(2.99,.89),(3.085,.68)]])
        for s in (-1,1):
            x=s*.34
            # Closed bezel around a real through opening.
            sections('Dark',[[(x+u,2.24+v,back(2.24+v)+z) for u,v in rect(w,h,.07)]
                            for z,w,h in [(-.064,.526,.316),(-.084,.48,.248),(-.078,.39,.16),
                                          (.282,.39,.16),(.28,.51,.31)]],True)
            cord('Steel',[(x+u,2.24+v,back(2.24+v)-.084) for u,v in rect(.442,.212,.065)],.008,4,True)
            belt=[(x,2.22,back(2.22)+.28),(x,2.191,back(2.191)-.093),
                  (x,2.13,back(2.13)-.144),(x,1.63,back(1.63)-.14),
                  (s*.28,1.12,.328),(s*.17,.942,.14),(s*.05,.877,-.136)]
            sections('Belt',[[(xx+u,y+v,z+v) for u,v in rect(.153,.021,0)] for xx,y,z in belt])
            panel('Steel',(x,1.76,back(1.76)-.155),(.19,.125,.032),.021,.006,2,1)
            block('Belt',(x,1.76,back(1.76)-.177),(.15,.066,.02))
        for s in (-1,1):
            lap=[(s*.764,.512,-.067),(s*.565,.824,-.085),(s*.492,.914,-.121),
                 (s*.287,.908,-.132),(s*.063,.886,-.136)]
            sections('Belt',[[(x,y+u,z+v) for u,v in rect(.021,.137,0)] for x,y,z in lap])
            panel('Steel',(s*.194,.902,-.132),(.094,.046,.173),.02,.007,1,1)
            block('Belt',(s*.194,.925,-.132),(.047,.011,.134))
        rod('Steel',(0,.846,-.136),(0,.933,-.136),.103,16)
        rod('Mark',(0,.93,-.136),(0,.951,-.136),.071,12)
    else:
        for s in (-1,1):
            z=back(2.34)+.14
            rod('Steel',(s*.229,2.28,z),(s*.229,2.65,z+.043),.026)
            rod('Dark',(s*.229,2.34,z),(s*.229,2.405,z+.009),.053)
    cy=2.705 if race else 2.742
    cz=back(cy)+.008
    w=1.052 if lounge else .908 if util else .832
    panel('Side',(0,cy,cz),(w,.557,.377),.091 if util else .148,.085,2,3)
    panel('Seat',(0,cy,cz-.17),(w-.115,.458,.097),.12,.04)
    if lounge:
        for s in (-1,1):
            panel('Side',(s*.433,cy,cz-.18),(.217,.497,.264),.1,.066)
    cord('Trim' if classic else 'Side',[(x,cy+y,cz-.15) for x,y in rect(w-.05,.51,.131,3)],.011,5,True)

for style in ('Race','Classic','Sport','Lounge','Utility'): seat(style)


def wheel(style):
    part('Wheel'+style)
    classic=style=='Classic'
    race=style=='Race'
    util=style=='Utility'
    lounge=style=='Lounge'
    radius=.616 if classic else .545
    def grip(a,b,extra=0):
        x,y=cos(a),sin(a)
        d=max(0,1-abs(y-.24)*4)**2 if not classic else 0
        width=(.039 if classic else .066)+.031*d+extra
        flat=.16 if race else .048 if style=='Sport' else 0
        # Transition from the circular rim to the straight lower grip.
        h=max(0,min(1,(-radius+flat+.053-radius*y)/.106)) if flat else 0
        cy=radius*y+.053*h*h if h<1 else -radius+flat
        nx,ny=x*(1-h),y*(1-h)-h
        length=hypot(nx,ny)
        return (x*radius+nx/length*width*cos(b),
                cy+ny/length*width*cos(b),
                width*sin(b)*1.1+.009*d)
    def leather(m,a,b,extra=0,count=64,loop=False):
        sections(m,[[grip(a+(b-a)*i/count,j*pi/5,extra) for j in range(10)]
                    for i in range(count+(not loop))],loop)
    leather('Wood' if classic else 'Grip',0,2*pi,0,72,True)
    if not classic:
        if race: leather('Mark',pi/2-.079,pi/2+.079,.003,3)
        for a in (.52,pi-.52,pi+.48,2*pi-.48):
            leather('Dark',a-.012,a+.012,.002,1)
        for j in range(86):
            a=j*2*pi/86
            if abs(sin(a))<.22 or (race and sin(a)<-.7): continue
            rod('Stitch',grip(a,2.77,.001),grip(a+.051,2.46,.002),.0038,3)
        for s in (-1,1):
            # Sculpted shoulder and switch pad recessed into each spoke.
            sections('Dark', [[(s*x,y+u,z+v) for u,v in rect(h,t,.037)]
                     for x,y,z,h,t in [(.108,0,-.034,.301,.123),(.27,.022,-.014,.238,.119),
                                       (.414,.042,-.014,.19,.123),(.515,.038,-.012,.30,.111),
                                       (.55,.021,-.008,.29,.087)]])
            x=s*.353
            if race:
                for j in range(2):
                    a=x+s*(j-.5)*.096
                    spin('Steel',[(.035,.046),(.057,.046),(.062,.041)],12,2,(a,.049))
                    spin('Mark' if j else 'Button',[(.058,.033),(.078,.032),(.084,.027)],12,2,(a,.049))
                panel('Steel',(s*.403,.086,-.132),(.127,.45,.034),.047,.009)
                block('Dark',(s*.264,.04,-.159),(.316,.077,.047))
            else:
                panel('Trim' if util else 'Accent',(x,.03,.044),(.222,.186,.054),.044,.015)
                panel('Screen',(x,.034,.066),(.193,.149,.031),.034,.008)
                for j in (-1,1):
                    panel('Button',(x+s*.048,.034+j*.032,.083),(.065,.054,.021),.012,.005,2,1)
                    block('Steel',(x+s*.048,.034+j*.032,.095),(.027,.006,.004))
                block('Steel',(x+s*.048,.066,.095),(.006,.027,.004))
                rod('Button',(x-s*.077,.036,.088),(x-s*.006,.036,.088),.022,10)
                for j in range(3):
                    rod('Steel',(x-s*(.026+j*.014),.036,.088),(x-s*(.03+j*.014),.036,.088),.023,8)
        for s in ([-1,1] if util else [0]):
            profile=[(-.13,.142,.194),(-.25,.165,.121),(-.36,.207,.097),
                     (-.361 if race else -.422 if util else -.45,.253,.124),(-.396 if race else -.455 if util else -.508,.265,.103)]
            sections('Trim' if util else 'Dark', [[(s*x+u,y,-.035+v) for u,v in rect(w,.093,.029,1)]
                                                for y,x,w in profile])
            if not race:
                sections('Dark' if util else 'Accent', [[(s*x+u,y,.012+v) for u,v in rect(w*.57,.025,0)]
                                                       for y,x,w in profile[1:-1]])
    else:
        # Drilled radial spokes. Each tapered cell wraps an actual hole.
        for a in (.165,pi-.165,-pi/2):
            def spoke(x,y,z): return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z-.028*(x-.12))
            for j in range(5):
                start=.106+.101*j
                def point(i,z,outer):
                    t=2*pi*i/16
                    k=max(abs(cos(t)),abs(sin(t)))
                    x=start+.0505+cos(t)*(.0505/k if outer else .034-.0036*j)
                    y=sin(t)*((.082-.079*x)/k if outer else .034-.0036*j)
                    return spoke(x,y,z)
                sections('Steel',[[point(i,z,o) for i in range(16)] for z,o in
                                  [(-.031,True),(-.031,False),(-.005,False),(-.005,True)]],True)
            p=spoke(.568,0,0)
            rod('Steel',(p[0],p[1],-.03),(p[0],p[1],.003),.018,10)
        for i in range(14):
            a=(i+.5)*pi/7
            x,y=.616*cos(a),.616*sin(a)
            rod('Steel',(x,y,.036),(x,y,.044),.009,7)
    spin('Dark',[(-.17,.104),(-.12,.149),(-.04,.161),(-.026,.148)],24)
    if util:
        panel('Grip',(0,-.016,.029),(.493,.399,.208),.105,.062,2,4)
        panel('Steel',(0,.008,.137),(.25,.044,.012),.01,.003)
    else:
        r=.149 if classic else .158 if race else .242
        spin('Steel' if classic else 'Dark',[(-.079,r*.91),(-.034,r),(.051,r),(.06,r*.96)],36)
        spin('Steel' if not race else 'Mark',[(.053,r*.936),(.068,r*.936),(.072,r*.908)],36)
        spin('Grip' if not classic else 'Screen',[(.068,r*.896),(.09,r*.866),(.121,r*.751),(.13,r*.57)],36)
        if race or classic:
            for i in range(6):
                a=pi*i/3
                x,y=.111*cos(a),.111*sin(a)
                rod('Steel',(x,y,.09),(x,y,.121),.013,6)
                rod('Dark',(x,y,.12),(x,y,.123),.006,6)
        spin('Steel',[(.125,.069),(.137,.068),(.14,.062)],24)
        spin('Screen',[(.138,.059),(.144,.058)],24)
        for i in range(3):
            panel('Accent' if lounge else 'Steel',((i-1)*.023,0,.145),(.011,.057-abs(i-1)*.015,.005),0,0,
                  warp=lambda x,y,z:(x+.39*y,y,z))

for style in ('Race','Sport','Classic','Utility','Lounge'): wheel(style)

part('Column')
spin('Dark',[(-1.085,.18),(-.65,.201),(-.38,.191),(-.272,.174),(-.239,.15)],20)
spin('Shell',[(-.265,.135),(-.167,.135),(-.146,.119),(-.10,.111)],20)
spin('Steel',[(-.178,.136),(-.161,.136)],20)
for s in (-1,1):
    cord('Dark',[(s*.114,0,-.299),(s*.332,.063,-.288),(s*.689,.113,-.223)],.034,9)
    for a,b,r,m in [(.54,.647,.056,'Shell'),(.645,.66,.057,'Steel'),(.658,.792,.06,'Dark'),(.791,.812,.052,'Button')]:
        rod(m,(s*a,.113,-.223+.11*(a-.689)),(s*b,.113,-.223+.11*(b-.689)),r,12)
    for i in range(3):
        block('Steel',(s*(.676+.024*i),.157,-.184),(.009,.012,.013))

part('Dials')
# Display dimensions and the local origin are the SurfaceGui contract.
box(key('Face'),Q(0,.03,0),(1.44,.03,.54),0)
panel('Dark',(0,.027,-.062),(1.537,.616,.114),.044,.018)
for y in (-.255,.315): block('Trim',(0,y,.008),(1.47,.014,.022))
# Brow uses a broad crown so the extreme upper pixel corners stay clear.
def brow(x): return .418-.131*(abs(x)/.803)**4
outline=[(-.80,-.254),(-.811,.154),(-.791,.262)]+[(x,brow(x)) for x in [-.756+i*.0945 for i in range(17)]]+[(.791,.262),(.811,.154),(.80,-.254)]
sections('Dash',[[(x*k,y*h,z-.064*(x/.81)**2) for z,k,h in
                  [(-.49,.94,.70),(-.28,1,.96),(-.092,1.022,1),(.138,1.009,1),(.166,.991,.951),(.16,.952,.876),(-.31,.934,.817),(-.48,.91,.62)]]
                 for x,y in outline])
# Close the rear of the binnacle above the rectangular display.
sections('Dark',[[(x,.241,-.214),(x,.241,-.082),(x,brow(x)*.93,-.082),(x,brow(x)*.91,-.214)]
                 for x in [-.782+i*.09775 for i in range(17)]])
cord('Stitch',[(x,brow(x)-.006,.104-.064*(x/.81)**2) for x in [-.74+i*.0925 for i in range(17)]],.005,4)


def vent(x,y,z,w,h,count=5):
    panel('Trim',(x,y,z),(w,h,.066),.048,.012)
    panel('Vent',(x,y,z+.029),(w-.042,h-.041,.049),.035,.008)
    for i in range(count):
        yy=y+(h-.076)*((i+.5)/count-.5)
        block('Button',(x,yy,z+.059),(w-.078,.017,.056))
        block('Steel',(x,yy+.006,z+.086),(w-.083,.006,.006))
    for s in (-1,1): block('Dark',(x+s*.22*w,y,z+.058),(.019,h-.073,.038))
    panel('Steel',(x-.073*w,y,z+.1),(.099,.032,.049),.011,.006,2,1)

def keys(x,y,z,n,w,h=.079,m='Button'):
    for i in range(n):
        xx=x+w*(i-(n-1)/2)
        panel(m,(xx,y,z),(w-.009,h,.064),.012,.008,2,1)
        block('Steel',(xx,y+.012,z+.033),(.032,.006,.004))

def toggles(y,z,count,step,guard):
    for i in range(count):
        x=step*(i-(count-1)/2)
        rod('Steel',(x,y,z-.025),(x,y,z+.027),.043,6)
        rod('Dark',(x,y,z+.025),(x,y,z+.039),.029,10)
        d=.071 if i%3 else -.055
        rod('Steel',(x,y,z+.035),(x,y+d,z+.125),.011,8,.019)
        rod('Mark' if guard and i==0 else 'Button',(x,y+d*.68,z+.098),(x,y+d*1.12,z+.139),.022,8)
        if guard:
            cord('Steel',[(x-.065,y-.066,z),(x-.065,y-.063,z+.108),(x-.065,y-.04,z+.13),
                          (x-.065,y+.061,z+.123),(x-.065,y+.093,z+.098),(x-.065,y+.093,z)],.009,6)
        block('Trim',(x,y+.107,z+.009),(.059,.012,.013))

def climate(y,z):
    # Ribbed horizontal rollers on a recessed climate panel.
    panel('Dark',(0,y,z),(.789,.261,.151),.045,.018)
    for s in (-1,1):
        x=.241*s
        panel('Vent',(x,y,z+.069),(.24,.141,.049),.04,.007)
        rod('Steel',(x-.094,y,z+.097),(x+.094,y,z+.097),.056,12)
        rod('Button',(x-.071,y,z+.097),(x+.071,y,z+.097),.057,12)
        for j in range(-3,4):
            block('Trim',(x+.018*j,y,z+.152),(.006,.031,.006))
        block('Steel',(x,y+.091,z+.076),(.073,.008,.007))
    panel('Screen',(0,y,z+.082),(.187,.124,.038),.021,.006)
    cord('Mark',[(-.039,y-.027,z+.105),(0,y+.036,z+.105),(.039,y-.027,z+.105)],.007,4,True)

def dash(style):
    part('Dash'+style)
    race=style=='Race'
    util=style=='Utility'
    classic=style=='Classic'
    lounge=style=='Lounge'
    # Vary the section along X. The high point of the pad is 2.34.
    step=.061 if util else 0
    xs=[-2.6,-2.49,-2.22,-1.84,-1.26,-.91,-.58,-.47,0,.47,.58,.91,1.26,1.84,2.22,2.49,2.6]
    def bend(x):
        return .052*(x/2.6)**2+(.063 if abs(x)<.57 and not classic else 0)
    def beam(m,contour):
        sections(m,[[(x,y-(.047*(abs(x)/2.6)**4 if y>2.24 else 0),z+bend(x)*max(0,min(1,(z+3.89)*1.36)))
                      for y,z in contour] for x in xs])
    beam('Dash',[(2.284,-3.97),(2.323,-3.76),(2.34,-3.37),(2.333,-3.071),(2.301,-2.865),
                 (2.27,-2.77),(2.237,-2.735),(2.181+step*.54,-2.72),(2.154+step*.54,-2.746),
                 (2.147+step*.54,-2.911),(2.104,-3.92)])
    beam('Dark',[(2.176,-3.92),(2.167+step*.5,-2.762),(2.052,-2.787),
                 (1.793,-2.82),(1.667,-2.875),(1.45,-3.18),(1.282,-3.65),(1.282,-3.92)])
    beam('Door' if not race else 'Shell',[(1.824,-3.06),(1.815,-2.774),(1.776,-2.744),
                 (1.709,-2.75),(1.521,-2.862),(1.382,-3.019),(1.332,-3.392)])
    beam('Steel' if classic else 'Accent',[(1.86,-2.847),(1.855,-2.742),(1.836,-2.726),
                                       (1.808,-2.732),(1.801,-2.843)])
    if not race:
        cord('Side',[(x,2.28-.018*(x/2.6)**4,-2.773+bend(x)) for x in xs],.013,5)
        stitch([(x,2.243,-2.738+bend(x)) for x in xs],.072)
    for s in (-1,1):
        # Screen demister slots, side registers and knee bolster.
        panel('Vent',(s*1.311,2.322,-3.594),(1.798,.024,.139),.06,.005,1)
        for i in range(3):
            block('Button',(s*1.311,2.336,-3.64+i*.044),(1.662,.009,.016))
        vent(s*2.296,2.009,-2.715,.437,.286)
        panel('Dash',(s*1.351,1.571,-2.832),(1.492,.39,.172),.073,.027,2,2,
              lambda x,y,z:(x,y,z+.393*(y-1.571)))
    # Sunken glovebox lid, latch and release blade.
    for m,w,h,z in [('Dark',1.36,.323,-2.748),('Door',1.318,.288,-2.733)]:
        panel(m,(1.35,1.563,z),(w,h,.04),.042,.012,2,2,lambda x,y,z:(x,y,z+.393*(y-1.571)))
    panel('Dark',(1.35,1.629,-2.69),(.31,.084,.039),.031,.006,2,1)
    panel('Steel',(1.35,1.647,-2.657),(.23,.037,.043),.013,.006,2,1)
    for s in (-1,1):
        if util:
            panel('Vent',(s*1.329,2.008,-2.801),(1.48,.295,.139),.064,.02)
            panel('Trim',(s*1.338,1.88,-2.661),(1.631,.09,.275),.032,.017)
        else:
            panel('Wood' if classic or lounge else 'Shell',(s*1.322,2.009,-2.767),(1.533,.308,.093),.031,.016)
    if util:
        cord('Trim',[(.69,1.88,-2.726),(.707,1.967,-2.518),(.78,2.018,-2.476),
                     (1.89,2.018,-2.476),(1.97,1.967,-2.518),(1.99,1.88,-2.726)],.051,8)
        rod('Grip',(.947,2.018,-2.476),(1.714,2.018,-2.476),.058,10)
    elif not race:
        if lounge:
            vent(1.349,2.036,-2.683,1.301,.166,3)
        elif classic:
            for y in (1.868,2.16):
                panel('Steel',(0,y,-2.675),(4.198,.024,.053),.009,.005)
            for i in range(3):
                block('Steel',(1.737+i*.058,2.014,-2.715),(.023,.108,.019))
        else:
            vent(1.34,2.026,-2.712,1.362,.217,4)
    # Tapered centre stack joins the tunnel behind the shifter.
    sections('Shell' if race else 'Dash', [[(x,y,z+v) for x,v in rect(w,d,.086)]
            for y,w,z,d in [(.568,.717,-2.702,.797),(.841,.75,-2.693,.826),
                            (1.06,.794,-2.773,.736),(1.318,.912,-2.804,.58),
                            (1.703,1.094,-2.794,.441),(2.134,1.167,-2.819,.357)]])
    for s in (-1,1):
        cord('Steel' if classic else 'Accent',[(s*x,y,z) for x,y,z in
             [(.336,.762,-2.288),(.369,1.04,-2.394),(.433,1.305,-2.524),
              (.526,1.707,-2.588),(.55,2.096,-2.653)]],.017,6)
    if race:
        panel('Dark',(0,1.757,-2.568),(.935,1.008,.123),.068,.024)
        panel('Shell',(0,1.756,-2.505),(.862,.944,.04),.042,.01)
        for y in (1.569,1.834): toggles(y,-2.489,5,.151,True)
        panel('Screen',(0,2.072,-2.471),(.631,.157,.048),.026,.008)
        keys(0,1.371,-2.46,5,.137,.117)
        for x in (-.381,.381):
            for y in (1.335,2.166):
                rod('Steel',(x,y,-2.49),(x,y,-2.458),.022,6)
        vent(1.706,2.012,-2.677,.622,.254)
        for s in (-1,1):
            cord('Bar',[(s*2.47,0,-2.78),(s*2.47,2.27,-3.648),(s*2.051,3.664,-1.436),
                        (s*2.043,3.714,-1.26),(s*2.037,3.711,1.109),(s*2.431,0,1.402)],.078,10)
            rod('Grip',(s*2.043,3.714,-1.24),(s*2.04,3.712,-.304),.089,10)
        for z in (-1.26,1.108): rod('Bar',(-2.04,3.712,z),(2.04,3.712,z),.079)
        rod('Bar',(-2.431,.11,1.402),(2.036,3.708,1.108),.071)
    elif classic:
        panel('Wood',(0,2.008,-2.702),(1.197,.314,.089),.035,.014)
        panel('Steel',(0,2.006,-2.634),(1.021,.266,.075),.034,.011)
        panel('Dark',(0,2.041,-2.593),(.684,.142,.027),.012,.004)
        for i in range(27):
            block('Trim',((i-13)*.023,2.056,-2.577),(.006,.045 if i%5 else .073,.007))
        block('Mark',(.137,2.04,-2.569),(.012,.123,.009))
        keys(0,1.923,-2.569,6,.093,.061,'Trim')
        for x in (-.419,.419):
            spin('Steel',[(-2.611,.078),(-2.546,.076),(-2.529,.061)],16,2,(x,2.008))
            rod('Grip',(x,2.008,-2.534),(x,2.008,-2.516),.051,16)
        panel('Dark',(0,1.649,-2.558),(.927,.337,.102),.042,.015)
        toggles(1.626,-2.503,6,.142,False)
        vent(0,1.326,-2.487,.695,.201,4)
    elif lounge:
        # Flush widescreen set into walnut, with a continuous brass vent rail.
        panel('Wood',(0,1.97,-2.639),(1.19,.451,.131),.062,.015)
        panel('Accent',(0,1.97,-2.564),(1.102,.408,.078),.054,.012)
        panel('Screen',(0,1.97,-2.523),(1.063,.371,.033),.044,.008)
        for s in (-1,1): vent(s*.234,1.626,-2.57,.451,.168,3)
        panel('Wood',(0,1.348,-2.502),(.866,.329,.111),.039,.011)
        keys(0,1.407,-2.423,7,.109,.088,'Accent')
        block('Vent',(0,1.304,-2.435),(.667,.036,.03))
        climate(1.068,-2.387)
    else:
        wide=.975 if util else 1.039
        panel('Trim' if util else 'Dark',(0,1.941,-2.602),(wide,.579,.156),.061,.022)
        panel('Dark',(0,1.941,-2.532),(wide-.046,.539,.066),.041,.012)
        panel('Screen',(0,1.959,-2.496),(wide-.117,.433,.024),.027,.008)
        keys(0,1.595,-2.518,7,.129,.093,'Trim' if lounge else 'Button')
        for x in (-.207,.207): vent(x,1.427,-2.495,.393,.186,3)
        climate(1.158,-2.435)
        block('Trim',(0,1.708,-2.481),(.228,.009,.012))
    if not (race or classic):
        # Etched capacitive controls and a fine status scale below the glass.
        z=-2.505 if lounge else -2.483
        y=1.828 if lounge else 1.792
        for j in range(-2,3):
            x=j*.159
            if j==0:
                cord('Steel',[(x-.023,y,z),(x,y+.019,z),(x+.023,y,z),(x+.018,y-.014,z),(x-.018,y-.014,z)],.0035,4,True)
            elif abs(j)==1:
                s=1 if j>0 else -1
                cord('Steel',[(x-.011*s,y+.013,z),(x+.011*s,y,z),(x-.011*s,y-.013,z)],.004,4)
                block('Steel',(x+.019*s,y,z),(.005,.027,.005))
            else:
                for i in (-1,0,1): block('Steel',(x,y+i*.012,z),(.032,.004,.006))
        for j in range(3):
            block('Button',(-.339+j*.087,y+.271,z),(.07,.011,.01))
        block('Trim',(-.34,y+.271,z),(.056,.011,.012))
for style in ('Race','Sport','Classic','Utility','Lounge'): dash(style)


part('Console')
sections('Carpet', [[(x,y,z) for x,y in [(-.36,0),(-.351,h-.133),(-.271,h),(.271,h),(.351,h-.133),(.36,0)]]
                    for z,h in [(-3,.83),(-2.275,.788),(-1.904,.744),(-.492,.731),(.916,.698)]])
panel('Shell',(0,.748,-.786),(.666,.155,3.188),.142,.039,1)
panel('Accent',(0,.819,-1.178),(.618,.044,2.216),.117,.012,1)
panel('Dark',(0,.837,-1.173),(.577,.044,2.16),.093,.012,1)
for s in (-1,1):
    panel('Side',(s*.329,.655,-1.19),(.078,.345,2.229),.126,.027,0)
    stitch([(s*.368,.728,z) for z in (-2.176,-.208)],.076)
    for j in range(3):
        z=-2.093+j*.126
        panel('Button',(s*.195,.868,z),(.102,.042,.109),.014,.007,1,1)
        block('Steel',(s*.195,.892,z),(.046,.006,.009))
spin('Steel',[(.86,.138),(.885,.134),(.896,.123)],24,1,(0,-1.965))
spin('Grip',[(.892,.111),(.947,.113),(.958,.101)],24,1,(0,-1.965))
spin('Trim',[(.951,.092),(.961,.09)],24,1,(0,-1.965))
rod('Screen',(0,.958,-1.965),(0,.965,-1.965),.079,20)
for i in range(20):
    a=i*pi/10
    x,z=.11*sin(a),-1.965+.11*cos(a)
    rod('Button',(x,.901,z),(x,.943,z),.006,4)
for z in (-.87,-.48):
    spin('Steel',[(.845,.184),(.877,.188),(.89,.171),(.884,.154),(.846,.15)],20,1,(-.066,z),True)
    rod('Vent',(-.066,.85,z),(-.066,.863,z),.154,20)
panel('Shell',(0,.873,.37),(.628,.221,1.021),.148,.043,1)
panel('Side',(0,1,.37),(.639,.176,1.045),.141,.06,1)
cord('Stitch',[(x,1.085,z+.37) for x,z in rect(.501,.924,.09,3)],.005,4,True)

part('Lever')
spin('Steel',[(.837,.253),(.873,.25),(.884,.229),(.883,.203)],24,1,(0,-1.36))
# Gaiter folds pull toward the shaft, offset at successive heights.
sections('Grip',[[(r*cos(t)*(1+.102*cos(5*t+y*4)),y+.013*sin(t*3+r*13),z+r*sin(t)*(1+.116*cos(5*t+y*4)))
                   for t in [i*pi/10 for i in range(20)]] for y,r,z in
                  [(.868,.199,-1.36),(.908,.188,-1.358),(.933,.128,-1.35),(.968,.151,-1.347),
                   (1.007,.103,-1.344),(1.024,.119,-1.337),(1.059,.065,-1.327),(1.096,.055,-1.324)]])
rod('Steel',(0,1.062,-1.328),(0,1.353,-1.281),.043,14)
spin('Dark',[(1.28,.055),(1.341,.098),(1.431,.109),(1.477,.083)],18,1,(0,-1.28))
spin('Steel',[(1.466,.088),(1.485,.081),(1.494,.062)],18,1,(0,-1.28))
rod('Grip',(0,1.49,-1.28),(0,1.498,-1.28),.061,16)
for x in (-.032,0,.032): block('Steel',(x,1.499,-1.28),(.005,.004,.065))
block('Steel',(0,1.499,-1.28),(.068,.004,.005))

part('Handbrake')
panel('Grip',(.222,.89,-.402),(.104,.172,.389),.066,.021,0)
rod('Steel',(.222,.883,-.336),(.222,1.043,-.773),.034)
rod('Grip',(.222,1.008,-.683),(.222,1.138,-1.051),.054,12,.049)
rod('Steel',(.222,1.131,-1.034),(.222,1.155,-1.101),.029)

part('Pedals')
for x,w,h in ((-.368,.202,.29),(-.029,.254,.285),(.312,.154,.424)):
    def pedal(a,b,c): return a,b,c-.446*(b-.62)
    panel('Steel',(x,.62,-3.367),(w,h,.057),.037,.011,2,2,pedal)
    for i in range(7 if h>.3 else 5):
        y=.62+(i-(3 if h>.3 else 2))*.049
        panel('Grip',(x,y,-3.333),(w-.034,.029,.033),.011,.004,2,1,pedal)
    cord('Steel',[(x,.587,-3.387),(x,.776,-3.504),(x,1.091,-3.505),(x,1.367,-3.717)],.035,7)
rod('Dark',(-.525,1.331,-3.721),(.478,1.331,-3.721),.076)

part('Shell')
block('Floor',(0,-.033,-1.168),(5.2,.066,5.557))
block('Carpet',(0,1.152,-3.931),(5.2,2.328,.078))
block('Carpet',(0,1.28,1.544),(5.2,2.604,.084))
panel('Door',(0,2.543,1.491),(5.145,.124,.229),.047,.02,1)
panel('Carpet',(0,2.549,1.897),(5.13,.064,.732),.032,.011,1)
for s in (-1,1):
    panel('Side',(s*1.157,1.574,1.489),(2.169,1.679,.111),.22,.036,2)
    for y in (1.201,1.724,2.241):
        block('Door',(s*1.159,y,1.43),(1.92,.035,.032))
    panel('Vent',(s*1.234,2.59,1.899),(.783,.025,.477),.189,.008,1)
sections('Cowl',[[(x*(1-.12*u),2.295-.1*u*u+dy,-3.89-u) for u,dy in [(0,0),(.45,0),(1,0),(1,-.058),(0,-.065)]]
                 for x in (-2.6,-1.3,0,1.3,2.6)])
def roof(x): return 3.95-.16*(x/2.1)**2
sections('Lining',[[(x,roof(x)+dy,z) for z,dy in [(-1.39,.053),(-1.344,0),(-.86,-.03),(.712,0),(1.55,0),(1.55,.08),(-1.39,.11)]]
                   for x in [-2.1+i*.35 for i in range(13)]])
panel('Lining',(0,3.839,-1.293),(4.174,.132,.298),.064,.028,1,
      warp=lambda x,y,z:(x,y+roof(x)-3.95,z))
panel('Door',(0,3.858,-.933),(.558,.094,.56),.092,.02,1)
for x in (-.12,.12): panel('Glass',(x,3.806,-.953),(.191,.032,.238),.032,.009,1)
for s in (-1,1):
    # Boxed A and B posts with separately seated window gaskets.
    sections('Lining',[[(s*(x+u),y-.488*v,z+.33*v) for u,v in rect(w,.323,.074)]
                       for x,y,z,w in [(2.55,2.223,-3.8,.211),(2.502,2.408,-3.523,.193),
                                       (2.212,3.393,-2.005,.157),(2.092,3.768,-1.393,.197),(2.081,3.805,-1.313,.204)]])
    cord('Dark',[(s*2.576,2.198,-3.662),(s*2.184,3.439,-1.768),
                 (s*2.115,3.687,-1.331),(s*2.116,3.694,1.546)],.029,6)
    sections('Lining',[[(s*(x+u),y,z+v) for u,v in rect(w,d,.07)]
                       for x,y,z,w,d in [(2.507,2.115,1.045,.292,.346),(2.46,2.486,1.042,.239,.323),
                                         (2.118,3.645,1.021,.212,.296),(2.099,3.836,1,.219,.366)]])
    panel('Lining',(s*2.083,3.78,.052),(.192,.206,3.014),.078,.039,0)
    for z in (-.711,.048):
        panel('Door',(s*1.993,3.71,z),(.153,.119,.153),.04,.022,0,1)
    cord('Lining',[(s*1.96,3.711,-.71),(s*1.85,3.64,-.676),(s*1.835,3.632,-.591),
                   (s*1.835,3.632,-.055),(s*1.85,3.64,.019),(s*1.96,3.711,.048)],.035,8)
    panel('Lining',(s*1.106,3.769,-1.139),(1.365,.091,.512),.093,.025,1,
          warp=lambda x,y,z:(x,y+.124*(z+1.139)-.045*(abs(x)-1),z))
    rod('Steel',(s*.319,3.769,-1.321),(s*1.825,3.716,-1.321),.023)
    panel('Door',(s*1.119,3.721,-1.122),(.632,.022,.32),.041,.007,1,
          warp=lambda x,y,z:(x,y+.124*(z+1.139)-.045*(abs(x)-1),z))
    panel('Carpet',(s*1.344,.017,-2.065),(1.627,.038,2.489),.153,.012,1)
    cord('Floor',[(s*1.344+x,.039,-2.065+z) for x,z in rect(1.528,2.392,.115)],.012,4,True)
    # Door skin, sill, floating pull with two bolted bases, recessed release.
    sections('Door',[[(s*x,y,z) for x,y in [(2.64,0),(2.476,0),(2.444,.23),(2.465,.851),(2.416,1.158),
                      (2.423,1.885),(2.385,2.088),(2.427,2.184),(2.477,2.22),(2.642,2.222)]]
                     for z in (-3.924,1.557)])
    panel('Dash',(s*2.463,2.219,-1.152),(.223,.115,5.384),.049,.026,0)
    block('Vent',(s*2.535,2.279,-1.152),(.051,.023,5.33))
    panel('Seat',(s*2.411,1.611,-.788),(.136,.798,3.463),.191,.049,0,3,
          lambda x,y,z:(x,y+.091*max(0,-z-1.03),z))
    cord('Trim',[(s*2.356,y,z) for y,z in [(2.072,-2.395),(2.059,-2.19),(1.959,-1.011),(1.955,.781)]],.018,6)
    stitch([(s*2.342,y,z) for y,z in [(2.03,-2.352),(2.003,-2.149),(1.914,-1.011),(1.911,.781)]],.089)
    panel('Trim',(s*2.346,1.791,-1.877),(.115,.277,.739),.105,.027,0)
    panel('Dark',(s*2.328,1.79,-1.877),(.114,.249,.713),.092,.023,0)
    panel('Vent',(s*2.274,1.79,-1.877),(.028,.188,.629),.084,.011,0)
    panel('Button',(s*2.261,1.791,-1.63),(.046,.108,.091),.021,.008,0,1)
    block('Mark',(s*2.232,1.792,-1.63),(.015,.064,.023))
    cord('Steel',[(s*2.287,1.753,-2.149),(s*2.213,1.755,-2.099),(s*2.206,1.792,-1.796),
                  (s*2.224,1.817,-1.708)],.039,8)
    panel('Dark',(s*2.295,1.214,-.751),(.447,.232,2.412),.096,.054,0,3)
    panel('Side',(s*2.26,1.33,-.46),(.391,.128,1.626),.151,.043,1)
    cord('Stitch',[(s*2.086,1.372,-1.137),(s*2.086,1.372,.187)],.007,4)
    for m,x,w,d in [('Steel',2.322,.135,.225),('Grip',2.28,.123,.191)]:
        panel(m,(s*x,1.65,-1.43),(w,.169,d),.062,.019,0)
    panel('Grip',(s*2.234,1.655,-1.439),(.162,.161,.156),.055,.021,0)
    sections('Grip',[[(s*(x+u),y+v,z+v*.4) for u,v in rect(w,h,.052)]
                     for x,y,z,w,h in [(2.335,1.661,-1.481,.143,.133),(2.234,1.65,-1.387,.167,.157),
                         (2.163,1.596,-1.268,.128,.148),(2.135,1.418,-.813,.127,.133),
                         (2.146,1.348,-.688,.151,.142),(2.16,1.323,-.6,.171,.143)]])
    cord('Trim',[(s*2.18,1.673,-1.408),(s*2.106,1.623,-1.268),(s*2.078,1.446,-.813),
                 (s*2.074,1.375,-.688)],.011,5)
    # Seat belt height guide wraps the inner face of the B post.
    panel('Dark',(s*2.167,3.063,1.046),(.187,.39,.194),.063,.021,0)
    rod('Steel',(s*2.208,3.133,1.032),(s*2.029,3.133,1.032),.04,10)
    cord('Grip',[(s*2.045,3.134,1.032),(s*2.042,3.008,.907),(s*2.042,2.967,.941),
                 (s*2.042,2.967,1.124),(s*2.042,3.008,1.16),(s*2.045,3.134,1.032)],.021,6)
    sections('Grip',[[(s*(x+u),y,1.031+v) for u,v in rect(.019,.154,0)] for x,y in
                     [(2.093,3.001),(2.042,2.984),(2.02,2.92),(2.269,2.179),(2.302,1.221),(2.345,.154)]])
    panel('Button',(s*2.206,1.339,-1.694),(.229,.059,.408),.041,.012,1)
    for z in (-1.79,-1.633):
        panel('Dark',(s*2.206,1.375,z),(.146,.056,.132),.024,.009,1,1)
        block('Steel',(s*2.206,1.405,z+.048),(.113,.009,.019))
    for m,x,r in [('Trim',2.386,.367),('Vent',2.366,.34)]:
        rod(m,(s*2.488,.628,-2.041),(s*x,.628,-2.041),r,26)
    for i in range(-7,8):
        block('Button',(s*2.36,.628+i*.042,-2.041),(.021,.016,2*sqrt(.318**2-(i*.042)**2)))
    for i in range(-6,7):
        block('Shell',(s*2.359,.628,-2.041+i*.043),(.013,2*sqrt(.315**2-(i*.043)**2),.009))
    panel('Trim',(s*2.344,.631,-2.26),(.021,.052,.117),.015,.004,0,1)
    # Open storage bin with a rolled upper lip.
    for z in (-1.528,.451): panel('Door',(s*2.369,.538,z),(.271,.507,.057),.026,.011,2,1)
    block('Dark',(s*2.372,.31,-.539),(.264,.089,2.015))
    panel('Door',(s*2.259,.53,-.539),(.103,.555,2.048),.097,.019,0)
    panel('Dark',(s*2.264,.806,-.539),(.085,.039,1.932),.017,.009,1)

part('Mirror')
panel('Dark',(0,3.42,-1.626),(1,.282,.121),.079,.031,2,3)
panel('Glass',(0,3.42,-1.563),(.929,.221,.025),.055,.009,2,3)
panel('Button',(0,3.27,-1.608),(.13,.05,.098),.017,.008)
cord('Dark',[(0,3.428,-1.659),(0,3.562,-1.744),(0,3.721,-1.455),(0,3.85,-1.307)],.038,9)
panel('Dark',(0,3.814,-1.351),(.231,.121,.248),.039,.017,1)


# Export in the same right-handed Blender space used in mods_parts.py.
# Keep the GLB free of preview shaders and UVs. Split the normal at hard breaks.
scene=bpy.context.scene
draft='--draft' in sys.argv
styles=['sport','classic','race','utility','lounge']
J={}
objects={}
def bake(k,b):
    bmesh.ops.dissolve_degenerate(b,edges=b.edges[:],dist=.00001)
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
    for f in b.faces: f.smooth=True
    for e in b.edges:
        e.smooth=e.calc_face_angle(0)<radians(53)
    m=bpy.data.meshes.new(k)
    b.to_mesh(m)
    b.free()
    lo=V([min(v.co[i] for v in m.vertices) for i in range(3)])
    hi=V([max(v.co[i] for v in m.vertices) for i in range(3)])
    c=(lo+hi)*.5
    m.transform(Matrix.Translation(-c))
    o=bpy.data.objects.new(k,m)
    scene.collection.objects.link(o)
    o.location=c
    mod=o.modifiers.new('Face weighted bevels','WEIGHTED_NORMAL')
    mod.keep_sharp=True
    mod.weight=38
    return o,dict(c=list(c),s=list(hi-lo),t=len(m.loop_triangles))

for k,b in P.items():
    objects[k],J[k]=bake(k,b)
totals={}
for k,v in J.items():
    p=k.split('__')[0]
    totals[p]=totals.get(p,0)+v['t']
def assembly(style):
    suffix=style.title()
    return ['Shell','Mirror','Dash'+suffix,'Seat'+suffix,'Seat'+suffix,'Console','Lever',
            'Handbrake','Pedals','Column','Wheel'+suffix,'Dials']
print('PARTS',totals,flush=True)
print('CABINS',{s:sum(totals[k] for k in assembly(s)) for s in styles},flush=True)
if not draft:
    with open(R+'parts.json','w') as f: json.dump(J,f,indent=0)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=R+'parts.glb',export_format='GLB',use_selection=True,
                              export_materials='NONE',export_apply=True,export_animations=False,export_yup=True)
if '--export-only' in sys.argv: sys.exit()

# Preview only. Simulate the two instrument types in Cockpit.luau on the
# unchanged display so rim visibility can be checked without exporting gauges.
P={}
for kind in ('needle','cream','digital'):
    part(kind)
    if kind=='digital':
        for j in range(24): block('Hot' if j>=18 else 'Ink',(-.659+j*.057,.196,.018),(.043,.112,.004))
    else:
        for s in (-1,1):
            x=s*.447
            rod('Paper' if kind=='cream' else 'Screen',(x,.03,.015),(x,.03,.018),.247,48)
            for j in range(21):
                a=radians(-130+13*j)
                def tick(r,z): return (x+r*sin(a),.03+r*cos(a),z)
                rod('Hot' if s<0 and j>=18 else 'Black' if kind=='cream' else 'Ink',
                    tick(.183 if j%4==0 else .203,.021),tick(.225,.021),.005,4)
            a=radians(-24 if s<0 else -69)
            rod('Hot',tick(-.038,.026),tick(.205,.026),.009,5)
            rod('Black',(x,.03,.025),(x,.03,.034),.029,16)
for k,b in P.items(): objects[k],_=bake(k,b)
def label(kind,txt,x,y,height,tone='Ink'):
    k=kind+'__'+tone
    curve=bpy.data.curves.new('SurfaceGui','FONT')
    curve.body=txt
    curve.align_x=curve.align_y='CENTER'
    curve.size=height
    o=bpy.data.objects.new(k,curve)
    scene.collection.objects.link(o)
    o.location=Q(x,y,.021)
    o.rotation_euler=(pi/2,0,pi)
    objects[k+str(len(objects))]=o
label('digital','68',-.342,-.062,.336)
label('digital','3',.487,-.05,.354)
for kind in ('needle','cream'):
    label(kind,'3',0,.03,.204)
    for s in (-1,1):
        for j in range(6):
            a=radians(-130+52*j)
            label(kind,str(round(j*(1.6 if s<0 else 36))),s*.447+.155*sin(a),.03+.155*cos(a),.059,
                  'Black' if kind=='cream' else 'Ink')
label('digital','mph',-.031,-.121,.075)

colors={'Seat':'623f2d','Side':'312f31','Shell':'26272a','Belt':'c1261c','Dash':'292a2e',
        'Cowl':'25262a','Accent':'95999e','Steel':'c4c6ca','Bar':'888989','Mark':'ee351f',
        'Grip':'202123','Floor':'1a1b1c','Door':'38383a','Lining':'68615f','Glass':'94a7af',
        'Dark':'161719','Face':'0b0c10','Trim':'94999c','Stitch':'c0ae99','Button':'444649',
        'Screen':'10171e','Vent':'08090a','Carpet':'212123','Wood':'834422',
        'Ink':'eef4fc','Paper':'e3d3ad','Hot':'fa471d','Black':'131310'}
palettes={
    'sport':{},
    'race':dict(Seat='242528',Side='1c1c1d',Dash='1c1e20',Accent='af1f14',Lining='232427',Door='242527',Stitch='b13724'),
    'classic':dict(Seat='792d23',Side='712a20',Dash='322821',Door='512e28',Accent='703e21',Lining='b8ac96',Trim='d1c3a9'),
    'utility':dict(Seat='656259',Side='4b4a42',Dash='353837',Door='4e514e',Accent='6d706b',Lining='787770',Trim='c4bfb1'),
    'lounge':dict(Seat='56152b',Side='351220',Dash='201620',Door='34202a',Accent='b28e5c',Lining='4a3644',Trim='bb945e')}
def material(m,col):
    mat=bpy.data.materials.new(m)
    if bpy.app.version < (5,0,0): mat.use_nodes=True
    node=mat.node_tree.nodes.get('Principled BSDF')
    rgb=[(int(col[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
    node.inputs['Base Color'].default_value=rgb
    metal=m in ('Steel','Trim','Bar','Accent','Glass')
    node.inputs['Metallic'].default_value=.81 if metal else 0
    node.inputs['Roughness'].default_value=(.11 if m in ('Screen','Glass') else .26 if metal or m=='Wood'
                                           else .72 if m in ('Carpet','Lining','Floor') else .48)
    if m in ('Ink','Hot','Paper'):
        node.inputs['Emission Color'].default_value=rgb
        node.inputs['Emission Strength'].default_value=.82
    return mat

def point(o,at): o.rotation_euler=(Q(*at)-o.location).to_track_quat('-Z','Y').to_euler()
def area(pos,at,size,power,color):
    light=bpy.data.lights.new('Softbox','AREA')
    light.energy=power
    light.shape='DISK'
    light.size=size
    light.color=color
    o=bpy.data.objects.new('Light',light)
    scene.collection.objects.link(o)
    o.location=Q(*pos)
    point(o,at)

world=bpy.data.worlds.new('Studio')
scene.world=world
if bpy.app.version < (5,0,0): world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.66,.735,.846,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=1.07
area((-4.6,4.4,-1.4),(0,1,-1.9),3.7,257,(1,.924,.852))
area((3.9,4,-.56),(.26,1.1,-2.14),3.4,205,(.78,.872,1))
area((.7,5.46,-4.38),(0,1.6,-1.13),4.31,370,(.95,.972,1))
cam=bpy.data.cameras.new('Driver')
camera=bpy.data.objects.new('Driver',cam)
scene.collection.objects.link(camera)
scene.camera=camera
cam.sensor_fit='VERTICAL'
cam.angle=radians(70)
cam.clip_start=.025
scene.render.engine='CYCLES'
scene.cycles.samples=3 if draft else 9
scene.cycles.max_bounces=4
scene.cycles.use_denoising=True
scene.render.resolution_x,scene.render.resolution_y=(800,450) if draft else (1600,900)
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.18
def pose(x=0,y=0,z=0,tip=0,sx=1):
    return Matrix.Translation(Q(x,y,z)) @ Matrix.Rotation(radians(tip),4,'X') @ Matrix.Diagonal((sx,1,1,1))
for o in objects.values(): o.hide_render=True
def preview(style):
    driver=-1.32
    wide=4.6/5.2
    camera.location=Q(driver,3.05,-.2)
    point(camera,(driver+.56,2.194,-2.291))
    kind={'classic':'cream','race':'digital'}.get(style,'needle')
    mats={k:material(k,v) for k,v in (colors|palettes[style]).items()}
    items=[]
    for k,o in objects.items():
        p,m=k.split('__')
        if p not in assembly(style)+[kind]: continue
        if p.startswith('Dash') or p=='Shell': transforms=[pose(sx=wide)]
        elif p.startswith('Seat'): transforms=[pose(driver),pose(-driver)]
        elif p.startswith('Wheel') or p=='Column': transforms=[pose(driver,2.06 if '--fit' in sys.argv else 2,-1.86 if '--fit' in sys.argv else -2.1,math.degrees(math.atan2(.34,.94)))]
        elif p=='Dials' or p==kind:
            transforms=[pose(driver,2.178,-2.62,14)@Matrix.Scale(.715,4) if '--fit' in sys.argv else pose(driver,2.36,-2.62,14)]
        elif p=='Pedals': transforms=[pose(driver)]
        else: transforms=[pose()]
        o.data.materials.clear()
        o.data.materials.append(mats[m.rstrip('0123456789')])
        for at in transforms:
            item=o.copy()
            scene.collection.objects.link(item)
            item.matrix_world=at@o.matrix_world
            item.hide_render=False
            items.append(item)
    if '--seat' in sys.argv:
        camera.location=Q(-.43,2.96,-2.368)
        point(camera,(1.22,1.55,.1))
    scene.render.filepath=R+style+'.png'
    bpy.ops.render.render(write_still=True)
    for item in items: bpy.data.objects.remove(item,do_unlink=True)
bpy.context.view_layer.update()
for style in styles:
    if not any(s in sys.argv for s in styles) or style in sys.argv: preview(style)

