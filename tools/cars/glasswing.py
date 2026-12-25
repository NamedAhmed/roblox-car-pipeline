# Glasswing | taut, crystalline, open
# 4.60 x 1.98 x 1.19 m. Nose at -Y.
# 2.75 m wheelbase. 260/700 front, 300/710 rear.
# A single arc of glass over ivory seats and a glazed front power unit.
# 70k triangles including the four forged wheels.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car_kit import *
import bmesh
from math import sin, cos, sqrt, radians
from mathutils import Matrix
out=ROOT+'/art/glasswing'
os.makedirs(out,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0

def surface(key,name,color,rough,metal=0,emit=0,trans=0):
    m=M[key]=mat(name,color,rough,metal,emit)
    m.diffuse_color=(*color,1)
    b=m.node_tree.nodes.get('Principled BSDF')
    if trans:
        b.inputs['Transmission Weight'].default_value=trans
        b.inputs['IOR'].default_value=1.46
    if key=='p':
        b.inputs['Coat Weight'].default_value=.46
        b.inputs['Coat Roughness'].default_value=.115

surface('p','paint_body',(.012,.235,.145),.205,.65)
surface('g','canopy_crystal',(.75,.941,.97),.048,trans=1)
surface('lens','glass_optic',(.90,.99,1),.055,trans=1)
surface('a','satin_graphite',(.047,.057,.066),.28,.72)
surface('s','steel_bright',(.57,.60,.62),.235,.84)
surface('c','chrome_palladium',(.76,.8,.84),.109,.97)
surface('t','rubber_tyre',(.018,.02,.023),.62)
surface('b','plastic_ebony',(.011,.014,.018),.39)
surface('f','carbon_aero',(.023,.028,.033),.32,.4)
surface('r','cast_rotor',(.215,.211,.202),.42,.63)
surface('k','satin_copper',(.73,.226,.049),.295,.47)
surface('h','lamp_ice',(.78,.94,1),.16,0,4)
surface('red','tail_ruby',(.94,.009,.014),.2,.07,2.2)
surface('ruby','satin_garnet',(.32,.005,.009),.2,.44)
surface('u','leather_oyster',(.75,.60,.435),.48)
surface('d','leather_spruce',(.017,.046,.04),.51)
surface('v','fabric_sand',(.48,.323,.193),.64)
surface('m','carpet_ash',(.027,.035,.033),.86)
surface('led','plastic_display',(.38,.91,.84),.27,0,1.6)

def seq(a,b,n): return [a+(b-a)*i/n for i in range(n+1)]
def mix(a,b,t): return a+(b-a)*t
def mesh(name,verts,faces,m,bevel=0,smooth=True):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.00004)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    for edge in bm.edges:
        edge.smooth=smooth and (edge.calc_face_angle(0)<.68)
    bm.to_mesh(data)
    bm.free()
    data.materials.append(M[m])
    o=bpy.data.objects.new(name,data)
    C.objects.link(o)
    if smooth: data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    if bevel:
        q=o.modifiers.new('Edge radius','BEVEL')
        q.width=bevel
        q.segments=1 if bevel<.005 else 2
        q.angle_limit=.69
        q.harden_normals=True
    return o

# Open rows, closed sections, or true double skins with a shared perimeter.
def grid(n,rows,m='p',offset=None,bev=0,loop=False,ends=False,smooth=True):
    nr,nc=len(rows),len(rows[0])
    v=[tuple(p) for row in rows for p in row]
    f=[]
    for i in range(nr-1):
        for j in range(nc if loop else nc-1):
            a=i*nc+j
            b=i*nc+(j+1)%nc
            f.append((a,b,b+nc,a+nc))
    if loop and ends: f.extend([tuple(range(nc)),tuple(range(len(v)-nc,len(v)))])
    if offset is not None:
        z=len(v)
        v.extend([tuple(V(p)+V(offset(p) if callable(offset) else offset)) for p in v])
        f.extend([tuple(a+z for a in reversed(face)) for face in f])
        edge=list(range(nc))+list(range(2*nc-1,z,nc))+list(range(z-2,z-nc-1,-1))+list(range(z-2*nc,0,-nc))
        f.extend([(a,b,b+z,a+z) for a,b in zip(edge,edge[1:]+edge[:1])])
    return mesh(n,v,f,m,bev,smooth)

def block(n,at,dims,m,bev=.003,rx=0,rz=0):
    R=Matrix.Rotation(rx,3,'X') @ Matrix.Rotation(rz,3,'Z')
    a,b,c=[d/2 for d in dims]
    return grid(n,[[V(at)+R@V((x,y,z)) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]] for z in (-c,c)],m,bev=bev,loop=True,ends=True)

def rail(n,pts,r,m,k=5):
    pts=[V(p) for p in pts]
    rows=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        u=d.orthogonal().normalized() if i==0 else (u-u.dot(d)*d).normalized()
        w=d.cross(u)
        rows.append([p+r*(u*cos(t)+w*sin(t)) for t in seq(0,2*pi,k)[:-1]])
    return grid(n,rows,m,loop=True,ends=True)

def ring(n,org,normal,profile,m,k=40):
    a=V(normal).normalized()
    b=a.orthogonal().normalized()
    c=a.cross(b)
    return grid(n,[[V(org)+a*x+(cos(t)*b+sin(t)*c)*r for t in seq(0,2*pi,k)[:-1]] for r,x in profile],m,loop=True)

# Station splines. Width, crown, shoulder datum, shut-line width, canopy rail.
stations=[
 (-2.30,.830,.473,.515,.452,.452),(-2.16,.894,.544,.608,.470,.470),
 (-1.85,.955,.628,.755,.517,.517),(-1.42,.979,.724,.823,.648,.648),
 (-1.10,.960,.742,.792,.773,.773),(-.90,.939,.856,.753,.781,.745),
 (-.46,.908,1.080,.707,.790,.654),(-.12,.907,1.177,.699,.788,.589),
 (.28,.926,1.201,.724,.782,.563),(.72,.968,1.156,.784,.757,.535),
 (1.00,.990,1.080,.826,.723,.520),(1.38,.998,.948,.858,.657,.491),
 (1.78,.979,.829,.847,.540,.469),(2.06,.936,.792,.807,.487,.467),
 (2.30,.856,.763,.755,.444,.444)]
def shape(y):
    i=next((i for i in range(len(stations)-1) if y<=stations[i+1][0]),len(stations)-2)
    a,b=stations[i:i+2]
    h=b[0]-a[0]
    t=(y-a[0])/h
    def slope(j,k):
        l,r=stations[max(0,j-1)],stations[min(len(stations)-1,j+1)]
        return (r[k]-l[k])/(r[0]-l[0])
    return tuple(mix(a[k],b[k],t*t*(3-2*t))+h*t*(1-t)*((1-t)*slope(i,k)-t*slope(i+1,k)) for k in range(1,6))
def wy(x,y):
    return y+.30*(x/.9)**2*max(0,(-1.62-y)/.68)**2-.163*(x/.9)**2*max(0,(y-1.8)/.5)**2
def point(x,y,z): return (x,wy(x,y),z)
def crown(y,t):
    w,z,h,a,b=shape(y)
    return point(t*b,y,z-(.028+.030*max(0,1-abs(y-.28)/1.34)**1.5)*t*t)
def belt(y):
    w,z,h,a,b=shape(y)
    k=max(0,min(1,(y+1.10)/.28,(1.78-y)/.46))
    return mix(z-.028,h-.035,k) if -1.10<=y<=1.78 else z-.028
def shoulder(y,t,s):
    w,z,h,a,b=shape(y)
    x=mix(a,w*.964,t)
    f=t*t*(3-2*t)
    return point(s*x,y,mix(belt(y),h,f)+.009*sin(pi*t))
def glassedge(y,s):
    x,yy,z=crown(y,s)
    return x,yy,z
def sidepane(y,t,s):
    a=shape(y)[3]
    x,yy,z=glassedge(y,s)
    return mix(x,s*a,t)+s*.010*sin(t*pi),yy,mix(z,belt(y),t)
def arch(y):
    d=min(abs(y+1.395),abs(y-1.355))
    return .35+sqrt(max(0,.391**2-d*d)) if d<=.39101 else .198
def side(y,s):
    w,z,h,a,b=shape(y)
    lo=arch(y)
    tuck=max(0,1-(abs(y)/1.01)**4)
    return [shoulder(y,1,s)]+[point(s*(w-d),y,mix(h,lo,f)) for d,f in [
      (.010,.066),(.001,.138),(.000,.235),(.012+.023*tuck,.48),
      (.019+.052*tuck,.70),(.023+.058*tuck,.79),(.024+.034*tuck,1)]]
def arc(y): return [y-.391*cos(t) for t in seq(0,pi,28)]
front=seq(-2.30,-1.786,9)[:-1]+arc(-1.395)+[-.971,-.925]
doors=seq(-.919,.820,18)
rear=[.826,.927]+arc(1.355)+seq(1.746,2.30,9)[1:]
sides=[(1,'L'),(-1,'R')]
for s,l in sides:
    for name,ys in [('WingF',front),('Door',doors),('Haunch',rear)]:
        n=name+l
        grid(n,[[shoulder(y,t,s) for t in seq(0,1,5)]+side(y,s)[1:] for y in ys],
             'p',(-s*.010,0,-.009))
        if name!='Door':
            yc=-1.395 if name=='WingF' else 1.355
            path=[(yc-.391,.198)]+[(y,arch(y)) for y in arc(yc)]+[(yc+.391,.198)]
            rows=[]
            for y,z in path:
                w=shape(y)[0]-.024
                a=(y-yc)/.391
                v=max(0,(z-.35)/.391)
                rows.append([point(s*(w+dx),y+a*dr,z+v*dr) for dx,dr in [(-.012,.026),(.005,.017),(.009,.004),(.006,-.002),(-.034,-.002)]])
            grid(n,rows,'p')
            grid('Well'+l,[[point(s*.631,y,min(z,.627) if yc<0 else z),point(s*.792,y,z-.025),point(s*(shape(y)[0]-.043),y,z)] for y,z in path],'b')
            for f in [-1,1]:
                y=yc+f*.391
                yy=min((q for q in ys if f*(q-y)>.0001),key=lambda q:abs(q-y))
                x=shape(y)[0]-.024
                grid(n,[[point(s*(x+dx),y,.198),point(s*(x+dx),y,.35),V(side(yy,s)[-1])+V((s*dx,0,0))] for dx in [-.012,.002]],'p',loop=True,ends=True)
            grid('Liner'+l,[[point(s*.631,y,min(z,.627) if yc<0 else z),point(s*.631,y,.166)] for y,z in path[1:-1]],'b')
    for y in [-.922,.823]:
        rail('Jamb'+l,[shoulder(y,t,s) for t in seq(0,1,5)]+side(y,s)[1:],.0055,'b')
    grid('Sill'+l,[[(s*x,y,z) for x,z in [(.714,.255),(w-.078,.237),(w-.029,.185),(w-.014,.148),(.71,.144)]] for y in [-1,-.89,-.61,0,.61,.89,.962] for w in [shape(y)[0]]],'p',loop=True,ends=True,bev=.006)
    grid('Sill'+l,[[(s*x,y,z) for x,z in [(.69,.15),(w-.013,.159),(w+.006,.136),(w+.004,.117),(.69,.116)]] for y in [-1,-.89,-.61,0,.61,.89,.96] for w in [shape(y)[0]]],'f',loop=True,ends=True,bev=.003)


# Glazing. Keep the removable roof, windscreen and backlight independent.
for name,ys in [('Windscreen',seq(-1.10,-.14,15)),('Roof',seq(-.14,.69,10)),('RearGlass',seq(.69,1.78,15))]:
    grid(name,[[crown(y,t) for t in seq(-1,1,12)] for y in ys],'g',(0,0,-.007))
for y in [-1.10,-.14,.69,1.78]:
    rail('Roof',[crown(y,t) for t in seq(-1,1,20)],.012 if y in (-.14,.69) else .016,'b',8)
for s,l in sides:
    ys=seq(-1.10,1.78,27)
    rail('Roof',[glassedge(y,s) for y in ys],.023,'a',7)
    rail('Roof',[(x+s*.014,y,z+.021) for x,y,z in [glassedge(y,s) for y in ys]],.006,'s')
    rail('Roof',[sidepane(y,1,s) for y in ys],.014,'a')
    for name,ya,yb,m in [('WingF',-1.10,-.922,'a'),('SideGlass',-.922,.823,'g'),('Haunch',.823,1.78,'p')]:
        grid(name+l,[[sidepane(y,t,s) for t in seq(0,1,4)] for y in seq(ya,yb,13)],m,(-s*.007,0,-.003))
    rail('Door'+l,[sidepane(.817,t,s) for t in seq(0,1,6)],.017,'a')
    grid('Door'+l,[[(s*x,y,z) for x,z in [(.708,.638),(.709,belt(y)-.023),(shape(y)[3],belt(y)-.007),(shape(y)[0]-.067,shape(y)[2]-.023),(.800,.607)]] for y in doors],'d',loop=True,ends=True)
    # Flush pull and swept pedestal.
    x,y,z=side(.634,s)[2]
    block('Handle'+l,(x,y,z),(.026,.157,.029),'b',.011,rz=-s*.113)
    block('Handle'+l,(x+s*.010,y,z+.002),(.017,.136,.017),'s',.006,rz=-s*.113)
    rail('MirrorArm'+l,[(s*.807,-.707,.719),(s*.913,-.675,.790),(s*1.005,-.643,.820)],.019,'a',8)
    grid('Mirror'+l,[[(s*(1.019+r*.103*cos(t)),y+.024*cos(t),.829+r*.046*sin(t)+.009*cos(t)) for t in seq(0,2*pi,16)[:-1]] for y,r in [(-.732,.18),(-.714,.61),(-.663,.971),(-.607,1),(-.600,.87)]],'p',loop=True,ends=True)

    grid('MirrorGlass'+l,[[(s*(1.019+r*.094*cos(t)),y+.024*cos(t),.829+r*.039*sin(t)+.009*cos(t)) for t in seq(0,2*pi,16)[:-1]] for y,r in [(-.609,1),(-.593,.94)]],'c',loop=True,ends=True)

# Separate framed bonnet. The reveal drops to the perimeter of a real glazed opening.
def hood(y,t):
    x,yy,z=crown(y,t)
    return point(t*shape(y)[3],y,z)
for name,ya,yb in [('Bonnet',-2.30,-1.10),('Boot',1.78,2.30)]:
    fn=hood
    for s,l in sides:
        rail('Seal',[fn(y,s) for y in seq(ya,yb,12)],.005,'b')
    if name=='Boot':
        grid(name,[[fn(y,t) for t in seq(-1,1,12)] for y in seq(ya,yb,8)],'p',(0,0,-.025),.003)
        continue
    for a,b in [(ya,-2.091),(-1.175,yb)]:
        grid(name,[[fn(y,t) for t in seq(-1,1,16)] for y in seq(a,b,5)],'p',(0,0,-.022),.002)
    ys=seq(-2.091,-1.175,13)
    for s,l in sides:
        grid(name,[[fn(y,s*t) for t in seq(.75,1,4)] for y in ys],'p',(0,0,-.022),.002)
        rail(name,[fn(y,s*.75) for y in ys],.012,'a')
    for y in [ys[0],ys[-1]]:
        rail(name,[fn(y,t) for t in seq(-.75,.75,10)],.012,'a')
    grid(name,[[fn(y,t) for t in seq(-.75,.75,10)] for y in ys],'g',(0,0,-.008))

# Curved front apron and rear fascia, at the same transverse seams as the upper panels.
def cap(y,t):
    if abs(t)<=.5: return hood(y,2*t)
    return shoulder(y,2*abs(t)-1,1 if t>0 else -1)
ts=seq(-1,1,24)
for y,n,d in [(-2.30,'NosePlate',1),(2.30,'BumperR',-1)]:
    grid(n,[[(x*(1+dx),yy+d*dy,h+dz) for dx,dy,dz in [(0,0,0),(.012,-.003,-.014),(.023,.001,-.052),(.025,.015,-.091),(.021,.037,-.117)]] for t in ts for x,yy,h in [cap(y,t)]],'p',(0,d*.021,-.008),.002)
    grid(n,[[(x*1.022,yy+d*.034,h-.098),(x*1.04,yy+d*.116,.295),(x*1.03,yy+d*.044,.148)] for t in ts for x,yy,h in [cap(y,t)]],'b')
    grid('Splitter' if d==1 else 'Diffuser',[[(x*1.046,yy+d*dy,z) for dy,z in [(-.014,.113),(-.019,.132),(.011,.162),(.124,.168),(.21,.110)]] for t in ts for x,yy,h in [cap(y,t)]],'f',loop=True,ends=True,bev=.003)
    for s,l in sides:
        grid(n,[[(x,yy,h-.084),(x*1.035,yy+d*.021,.304),(x*1.038,yy+d*.01,.15)] for t in seq(.885,1,5) for x,yy,h in [cap(y,s*t)]],'p',(0,d*.037,0),.004)
for s,l in sides:
    for n,ys in [('WingF',front[:10]),('Haunch',rear[-10:])]:
        grid(n+l,[[point(s*(shape(y)[0]-dx),y,z) for dx,z in [(.026,.221),(.024,.193),(.043,.159),(.107,.147),(.129,.215)]] for y in ys],'p',loop=True,ends=True)
    # Projectors in an upswept pocket near the top of the nose.
    def eye(t,y,dz=0):
        x,yy,z=shoulder(y,t,s)
        return x,yy,z+.008+dz
    grid('Lamp'+l,[[eye(t,-2.29+.118*t+v*(.056+.175*t)) for t in seq(.075,.94,14)] for v in seq(0,1,4)],'a',(0,0,-.014),.002)
    rail('Lamp'+l,[eye(t,-2.29+.118*t+.007,.009) for t in seq(.08,.94,16)],.009,'h',8)
    rail('Lamp'+l,[eye(t,-2.29+.118*t+.043+.175*t,.007) for t in seq(.37,.94,12)],.004,'s')
    for t in [.39,.56,.73]:
        x,y,z=eye(t,-2.29+.118*t+.024+.076*t,.011)
        rail('Lamp'+l,[(x,y+.026,z+.015),(x,y-.011,z-.003)],.023,'c',12)
        rail('Lamp'+l,[(x,y-.011,z-.003),(x,y-.015,z-.005)],.017,'h',12)
    def tail(t,z):
        x,y,h=cap(2.30,s*t)
        return x,y+.012,z+.023*t*t
    grid('Tail'+l,[[tail(t,z) for z in (.628,.715)] for t in seq(0,1,20)],'a',(0,-.026,0),.003)
    rail('Tail'+l,[tail(t,.678) for t in seq(0,1,20)],.012,'red',8)
    rail('Tail'+l,[tail(t,.650) for t in seq(.46,1,12)],.004,'red')
    for t in seq(.24,.62,2):
        x,y,z=tail(t,.26)
        block('Diffuser'+l,(x,y-.137,.203),(.016,.273,.172),'f',.004,rx=.16)
block('Floor',(0,0,.152),(1.42,2.043,.082),'m',.016)
for y in [-1.54,1.58]:
    block('Chassis',(0,y,.208),(1.21,1.12,.15),'f',.016)
block('Dash',(0,-.760,.555),(1.29,.411,.209),'d',.05)
block('Bulkhead',(0,.866,.48),(1.585,.083,.556),'m',.025)
for s,l in sides:
    block('Door'+l,(s*.759,-.03,.441),(.095,1.69,.463),'d',.038)
    
for axle,y,xc,R,W in [('F',-1.395,.826,.35,.26),('R',1.355,.814,.355,.30)]:
    for s,l in sides:
        n='Wheel'+axle+l
        org=(s*xc,y,R)
        def turn(prof,m,k=48):
            ring(n,org,(s,0,0),[(r,W/2+dx) for r,dx in prof],m,k)
        turn([(.252,-W),(.324,-W),(.347,.018-W),(R,.033-W),(R,-.033),(.346,-.016),(.331,-.004),(.301,.003),(.279,.001),(.271,.005),(.253,.001),(.252,-W)],'t')
        turn([(.237,-W+.009),(.243,-W+.009),(.258,.002),(.256,.009),(.244,.009),(.237,-.004),(.237,-W+.009)],'a')
        turn([(.244,.008),(.245,.010),(.253,.010),(.254,.008)],'s')
        turn([(.046,-.082),(.196,-.082),(.196,-.062),(.046,-.062),(.046,-.082)],'r',32)
        turn([(0,-.072),(.064,-.072),(.064,-.009),(.055,.001),(0,.001)],'a',24)
        for t in seq(0,2*pi,10)[:-1]:
            grid(n,[[(s*(xc+W/2+dx),y+r*cos(t+angle+u),R+r*sin(t+angle+u)) for u,dx in [(-w,d),(.72*w,d+.004),(w,d-.004),(.91*w,d-.028),(-w,d-.028)]] for r,angle,w,d in [(.046,0,.23,-.012),(.14,.177,.117,.003),(.247,.15,.053,.005)]],'s',loop=True,ends=True,bev=.002)
        block(n,(s*(xc+W/2-.065),y+.16,R+.018),(.067,.077,.197),'k',.018,rx=.129)



# Boxed power bay with two exposed silver inverters and copper bus bars.
for y,h,w in [(-1.082,.700,1.36),(-2.083,.515,1.25),(.845,.72,1.54),(1.786,.798,1.19)]:
    block('Firewall',(0,y,(h+.18)/2),(w,.044,h-.18),'b',.012)
for s,l in sides:
    grid('Bay'+l,[[(s*x,y,z) for x,z in [(.586,.28),(.598,.385),(.615,.641 if y>1 else .494)]] for y in [-2.064,-1.517,-1.089]],'b',(-s*.024,0,0))
    grid('Parcel'+l,[[(s*x,y,z) for x,z in [(.60,.271),(.613,.665),(.624,.794)]] for y in [.861,1.28,1.773]],'d',(-s*.024,0,0))
    block('Power'+l,(s*.215,-1.589,.411),(.312,.708,.232),'a',.042,rx=.154)
    block('Power'+l,(s*.215,-1.589,.529),(.257,.652,.049),'a',.021,rx=.154)
    block('Power'+l,(s*.218,-1.589,.553),(.176,.62,.017),'f',.007,rx=.154)
    for i,y in enumerate(seq(-1.842,-1.356,8)):
        block('Power'+l,(s*.218,y,.567+.156*(y+1.589)),(.150,.023,.016),'a' if i%2 else 's',.003,rx=.154)
    rail('Power'+l,[(s*.282,-1.92,.45),(s*.278,-1.995,.452),(s*.093,-2.008,.455),(s*.046,-1.917,.474),(s*.046,-1.307,.576),(s*.203,-1.22,.572),(s*.203,-1.219,.401)],.016,'k',8)
    rail('Brace'+l,[(s*.54,-1.325,.549),(s*.423,-1.556,.555),(s*.332,-1.98,.44)],.022,'s',8)
block('Drive',(0,-1.604,.36),(.936,.805,.129),'a',.033)
block('Shelf',(0,1.285,.715),(1.26,.89,.079),'d',.026,rx=.052)
block('BootTub',(0,2.005,.463),(1.26,.415,.361),'m',.027)
for s,l in sides:
    block('BootTub',(s*.427,2.005,.664),(.047,.399,.158),'m',.009)
for y in [1.834,2.167]:
    block('BootTub',(0,y,.657),(.899,.044,.144),'m',.009)

# The split chin sweeps up at the air guides, then wraps back under each lamp.
def fy(x): return -2.30+.30*(x/.90)**2
def ry(x): return 2.30-.163*(x/.90)**2
for s,l in sides:
    grid('Chin'+l,[[(s*x,fy(x)+dy,z+dz) for dy,dz in [(.049,.022),(.007,.022),(-.005,.009),(.002,-.018),(.069,-.043)]] for x,z in [(0,.178),(.22,.177),(.392,.183),(.473,.199),(.526,.228),(.578,.268),(.629,.294),(.689,.306),(.755,.302),(.802,.29)]],'p',loop=True,ends=True,bev=.003)
    grid('Chin'+l,[[(s*(x+dx),fy(x+dx)+dy,z) for dx,dy in [(-.032,.042),(-.021,.005),(.018,.006),(.038,.076)]] for x,z in [(.463,.389),(.491,.333),(.548,.238),(.593,.154)]],'p',loop=True,ends=True,bev=.004)
    for z in [.218,.252,.286,.32,.35]:
        rail('NosePlate',[(s*x,fy(x)+.067,z) for x in seq(0,.498-(z-.24)*.6,5)],.006,'a',5)
    for x in [.632,.683,.734]:
        rail('Chin'+l,[(s*x,fy(x)+.032,.163),(s*(x-.027),fy(x-.027)+.021,.301)],.009,'a',5)
    # Broad rear undercut with a rising carbon ramp and paired bright exhaust outlets.
    grid('BumperR',[[(s*x,ry(x)-dy,z+dz) for dy,dz in [(.084,.122),(.017,.098),(-.007,.051),(-.011,.023),(.012,.004),(.065,-.023)]] for x,z in [(0,.376),(.278,.378),(.413,.365),(.551,.341),(.675,.301),(.737,.286),(.824,.267)]],'p',loop=True,ends=True,bev=.004)
    grid('Diffuser',[[(s*x,ry(x)-dy,z+dz) for dy,dz in [(.21,-.12),(.010,-.095),(.001,-.042),(.012,0),(.146,.028)]] for x,z in [(0,.356),(.294,.352),(.412,.319),(.504,.234),(.63,.211),(.804,.204)]],'f',loop=True,ends=True,bev=.003)
    for z in seq(.492,.613,4):
        rail('TailLow',[(s*x,ry(x)-.045,z) for x in seq(0,.78,6)],.007,'a',5)
    for x in [.545,.685]:
        org=(s*x,ry(x)-.017,.276)
        ring('Diffuser',org,(0,1,0),[(.052,-.105),(.052,.038),(.058,.043),(.063,.039),(.063,-.105),(.052,-.105)],'s',20)
        rail('Diffuser',[(s*x,ry(x)-.108,.276),(s*x,ry(x)-.009,.276)],.053,'b',20)
    rail('Tail'+l,[(s*x,ry(x)+.011,.396-.095*(x-.485)) for x in seq(.492,.754,7)],.007,'ruby',6)
grid('Diffuser',[[(x,ry(x)-dy,z) for dy,z in [(.059,.139),(.049,.301),(.102,.33),(.14,.123)]] for x in seq(-.515,.515,10)],'b',loop=True,ends=True,bev=.002)
block('TailLow',(0,2.273,.517),(.412,.034,.132),'a',.011)
block('TailLow',(0,2.294,.517),(.391,.013,.113),'b',.006)
for x in [-.171,.171]:
    rail('TailLow',[(x,2.301,.554),(x,2.307,.554)],.006,'s',8)
# Split kite emblem, with a negative-space centre.
for s,l in sides:
    rail('NosePlate',[(0,-2.252,.504),(s*.041,-2.210,.525),(s*.012,-2.22,.52),(0,-2.252,.504)],.0045,'c')
    rail('TailLow',[(0,2.304,.493),(s*.042,2.304,.534),(s*.009,2.304,.524),(0,2.304,.493)],.004,'s')


# Cushion at z .343. Back reclined 23 degrees. The eye point sits 675 mm above
# the cushion with 150 mm left to the roof at the driver's centreline.
for s,l in sides:
    cx=s*.37
    n='Seat'+l
    def bucket(rows,profile,m):
        grid(n,[[(cx+u*w,y+d*depth,z) for u,d in profile] for z,y,w,depth in rows],m,loop=True,ends=True)
    bucket([(.201,.096,.21,.19),(.243,.082,.247,.235),(.325,.074,.246,.248),(.343,.068,.209,.221)],
           [(-1,-.81),(-.83,-1),(.83,-1),(1,-.81),(1,.83),(.80,1),(-.80,1),(-1,.83)],'d')
    block(n,(cx,.049,.318),(.374,.451,.061),'v',.025,rx=-.082)
    bucket([(.263,.283,.208,.078),(.373,.308,.245,.093),(.468,.348,.25,.078),(.585,.398,.216,.069),
            (.713,.458,.248,.079),(.764,.477,.223,.067),(.818,.508,.137,.061),(.944,.569,.128,.068),(.982,.585,.097,.052)],
           [(-1,-.91),(-.8,-1),(-.69,-.49),(.69,-.49),(.8,-1),(1,-.91),(.97,.2),(.77,.93),(-.77,.93),(-.97,.2)],'u')
    block(n,(cx,.334,.528),(.316,.069,.401),'v',.022,rx=-.40)
    block(n,(cx,.484,.885),(.221,.073,.149),'u',.027,rx=-.37)
    for z in [.413,.461,.509,.557,.605,.653]:
        rail(n,[(cx+u,.295+.423*(z-.528),z) for u in [-.144,.144]],.0025,'u',4)
    for j in [-1,1]:
        x=cx+.195*j
        block(n,(x,.070,.349),(.094,.464,.112),'u',.037,rx=-.058)
        rail(n,[(x,.221,.35),(x+.011*j,.252,.444),(x-.018*j,.292,.552),(x+.005*j,.361,.694),(x-.027*j,.408,.744)],.037,'u',8)
        block(n,(cx+j*.109,.377,.748),(.069,.042,.038),'a',.009,rx=-.32)
        block(n,(cx+j*.109,.354,.747),(.053,.019,.021),'b',.003,rx=-.32)
    block(n,(cx-s*.243,.189,.369),(.052,.072,.076),'b',.009,rx=-.22)
    block(n,(cx-s*.243,.188,.407),(.039,.048,.012),'ruby',.002,rx=-.22)
    # Stitched upper card, armrest and recessed door release.
    n='Door'+l
    grid(n,[[(s*x,y,z+dz) for x,dz in [(.734,.019),(.703,.014),(.697,-.012),(.707,-.071),(.739,-.113)]] for y,z in [(-.827,.597),(-.551,.562),(-.086,.512),(.286,.49),(.606,.532),(.787,.583)]],'u',loop=True,ends=True,bev=.003)
    rail(n,[(s*.701,y,z) for y,z in [(-.78,.605),(-.55,.571),(-.094,.525),(.285,.501),(.601,.543),(.776,.591)]],.005,'s')
    block(n,(s*.683,.057,.462),(.095,.473,.061),'d',.020)
    block(n,(s*.708,-.195,.581),(.023,.194,.051),'a',.009,rx=-.091)
    rail(n,[(s*.698,-.26,.588),(s*.673,-.172,.581),(s*.673,-.123,.581)],.009,'s')
    grid('Jamb'+l,[[(s*x,y,z) for x,z in [(.707,.193),(.703,.244),(.789,.241),(.817,.218),(.82,.166)]] for y in [-.997,.943]],'b',loop=True,ends=True,bev=.004)
    for y in [-.948,.857]:
        block('Jamb'+l,(s*.799,y,.44),(.166,.067,.464),'a',.018)

# A continuous dash roll folds over the passenger side. Deep instrument binnacle.
grid('Fascia',[[(x,y,z-.055*(x/.771)**4) for y,z in [(-.986,.612),(-.907,.685),(-.723,.690),(-.56,.665),(-.510,.633),(-.513,.581),(-.561,.509),(-.636,.451),(-.87,.426)]] for x in seq(-.761,.761,14)],'d',loop=True,ends=True,bev=.006)
grid('KneeRoll',[[(x,y,z-.035*(x/.756)**4) for y,z in [(-.56,.54),(-.498,.526),(-.494,.493),(-.542,.432),(-.617,.420),(-.62,.485)]] for x in seq(-.74,.74,12)],'u',loop=True,ends=True,bev=.004)
for x,w in [(-.416,.481),(.015,.249),(.65,.108)]:
    block('Vents',(x,-.509,.589),(w,.041,.067),'b',.013)
    for z in [.572,.589,.606]:
        block('Vents',(x,-.487,z),(w-.018,.009,.006),'a',.001)
    block('Vents',(x,-.481,.59),(.036,.016,.011),'s',.002)
rail('DashBlade',[(x,-.49,.554-.023*(x/.71)**4) for x in seq(-.71,.71,16)],.007,'s')
grid('Cowl',[[(.37+r*cos(t),y,.597+h*sin(t)) for t in seq(-.12,pi+.12,18)] for y,r,h in [(-.825,.23,.089),(-.697,.245,.15),(-.533,.241,.175),(-.447,.223,.166)]],'d',(0,0,-.018),.002)
block('Instruments',(.37,-.531,.612),(.389,.047,.115),'b',.018)
for x,r in [(.37,.073),(.238,.041),(.502,.041)]:
    ring('Dial',(x,-.497,.656),(0,1,0),[(r,-.011),(r,0),(r-.005,.003),(r-.006,-.01)],'s',28)
    for t in seq(-.65,pi+.65,16 if r>.07 else 8):
        rail('Dial',[(x+a*cos(t),-.493,.656+a*sin(t)) for a in [r*.78,r*.88]],.0016,'led',4)
    rail('Dial',[(x,-.491,.656),(x-r*.62,-.491,.656+r*.35)],.0027,'k',5)
for i in range(6):
    block('Dial',(.316+i*.021,-.492,.588),(.014,.006,.006),'led' if i<4 else 'k',.0008)

# The rim, boss, metal spokes and buttons all rotate together.
hub=V((.37,-.266,.564))
axis=V((0,.957,.29)).normalized()
up=V((0,-axis.z,axis.y))
def steering(x,z,d=0): return hub+V((x,0,0))+up*z+axis*d
rail('Column',[hub-.311*axis,hub],.053,'b',14)
grid('SteerWheel',[[steering(cos(t)*(.158+.017*cos(u)),max(-.136,sin(t)*.158)+.017*sin(t)*cos(u),.017*sin(u)) for u in seq(0,2*pi,8)[:-1]] for t in seq(0,2*pi,44)],'d',loop=True)
rail('SteerWheel',[hub-axis*.035,hub+axis*.022],.064,'a',24)
rail('SteerWheel',[hub+axis*.021,hub+axis*.030],.057,'b',24)
for j in [-1,1]:
    for p,q in [((.04,-.021),(.154,.012)),((.024,-.041),(.047,-.134))]:
        rail('SteerWheel',[steering(j*p[0],p[1]),steering(j*q[0],q[1])],.014,'s',7)
    rail('SteerWheel',[steering(.067*j,-.009,.008),steering(.119*j,.004,.008)],.019,'a',8)
    for u in [.076,.097,.118]:
        rail('SteerWheel',[steering(u*j,.246*(u-.106),d) for d in [.024,.030]],.005,'s',6)
    rail('SteerWheel',[steering(0,-.019,.031),steering(j*.027,.011,.031),steering(j*.006,.004,.031)],.003,'s')
    rail('Paddle',[steering(j*.122,z,-.046) for z in [-.036,.079]],.011,'s')
rail('SteerWheel',[steering(x,.158) for x in [-.008,.008]],.0175,'k',8)
for x,w in [(.312,.062),(.446,.096)]:
    rail('Pedal',[(x,-.79,.51),(x,-.709,.306)],.013,'a')
    block('Pedal',(x,-.697,.30),(w,.024,.115),'s',.006,rx=.44)
    for z in [.268,.299,.33]:
        block('Pedal',(x,-.681-.47*(z-.30),z),(w*.78,.008,.007),'b',.001,rx=.44)

# Floating tunnel and machined selector.
grid('Tunnel',[[ (x,y,h+z) for x,z in [(-.104,-.166),(-.11,-.03),(-.088,0),(.088,0),(.11,-.03),(.104,-.166)]] for y,h in [(-.637,.555),(-.484,.52),(-.247,.383),(-.022,.365),(.255,.401),(.674,.413)]],'d',loop=True,ends=True,bev=.006)
block('Tunnel',(0,-.367,.463),(.174,.269,.034),'a',.011,rx=-.535)
block('Tunnel',(0,-.362,.478),(.145,.237,.018),'b',.008,rx=-.535)
for j in range(6):
    y=-.445+.028*j
    block('Dial',(-.021,y,.496-(y+.362)*.594),(.059-.005*j,.004,.003),'led' if j!=2 else 'k',.001,rx=-.535)
block('Tunnel',(0,.176,.405),(.208,.291,.073),'u',.025,rx=.065)
rail('Selector',[(0,-.127,.364),(0,-.127,.427)],.042,'s',18)
rail('Selector',[(0,-.127,.426),(0,-.127,.432)],.037,'a',18)
for y in [-.418,-.341]:
    rail('Dial',[(.036,y-.004,.497-(y+.362)*.594),(.036,y+.005,.506-(y+.362)*.594)],.019,'s',12)
    rail('Dial',[(.036,y+.005,.506-(y+.362)*.594),(.036,y+.007,.51-(y+.362)*.594)],.015,'a',12)
for j in [-1,1]:
    for y in [-.184,-.122,-.06]:
        block('Tunnel',(j*.073,y,.38),(.032,.038,.016),'a',.003)
    # Parked wipers, with trailing blades following the screen.
    pts=[crown(-1.056+(t+.21)*.055,j*t) for t in seq(-.04,.77,10)]
    rail('Wiper',[(x,y,z+.012) for x,y,z in pts],.007,'b')
    rail('Wiper',[(j*.569,-1.106,.746),(j*.509,-1.042,.774),(j*.257,-1.041,.792)],.007,'a')


# Turbine hubs and five polished wheel fasteners.
for axle,y,xc,R,W in [('F',-1.395,.826,.35,.26),('R',1.355,.814,.355,.30)]:
    for s,l in sides:
        n='Wheel'+axle+l
        face=xc+W/2
        ring(n,(s*face,y,R),(s,0,0),[(.023,.001),(.024,.008),(.030,.008),(.032,0)],'s',16)
        rail(n,[(s*(face+dx),y,R) for dx in [0,.009]],.021,'p',14)
        for a in seq(0,2*pi,5)[:-1]:
            rail(n,[(s*(face+dx),y+.043*cos(a),R+.043*sin(a)) for dx in [0,.010]],.009,'s',6)
        ring(n,(s*face,y,R),(s,0,0),[(.295,.002),(.297,.004),(.300,.003)],'t',40)
        for a in seq(0,2*pi,12)[:-1]:
            rail(n,[(s*(face+dx),y+.169*cos(a),R+.169*sin(a)) for dx in [-.063,-.060]],.005,'a',5)

# Rising blade follows the pressed door recess and exposes the inlet at its trailing end.
for s,l in sides:
    path=[(-.632,.873,.878),(-.418,.835,.886),(-.125,.771,.879),(.176,.697,.855),(.439,.608,.817),(.608,.512,.779),(.701,.479,.745),(.742,.481,.641),(.751,.505,.583)]
    def inset(y,t,dx):
        P=side(y,s)
        ts=[0,.066,.138,.235,.48,.70,.79,1]
        i=next(i for i in range(7) if t<=ts[i+1])
        x,yy,z=V(P[i]).lerp(V(P[i+1]),(t-ts[i])/(ts[i+1]-ts[i]))
        return x+s*dx,yy,z
    grid('SideBlade'+l,[[inset(y,mix(a,b,u),.008) for u in [0,.2,.47,.72,1]] for y,a,b in path],'f',(-s*.015,0,0))
    grid('SideBlade'+l,[[inset(y,mix(a,b,t),dx) for t,dx in [(.75,.009),(.90,.018),(1,.017),(1.07,.002)]] for y,a,b in path],'p',(-s*.011,0,-.003))
    rail('SideBlade'+l,[inset(y,b,.017) for y,a,b in path],.004,'s')
    for u in [.31,.49,.67]:
        rail('SideBlade'+l,[inset(y,mix(a,b,u),.011) for y,a,b in path[4:-1]],.004,'a')

shots=(('front34',(4.8,-6.7,1.65),57),('rear34',(-4.6,6.8,2.3),57),
       ('side',(11.5,0,.83),74),('high',(3.65,-5.5,7.8),40))
def views(prefix):
    paths=[]
    for key,eye,lens in shots:
        cam=S.camera
        cam.location=(eye[0]*.947,eye[1]*.947,.60+eye[2]*.615)
        cam.rotation_euler=(V((0,0,.6))-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        S.render.filepath=out+'/'+prefix+'_'+key+'.png'
        paths.append(S.render.filepath)
        bpy.ops.render.render(write_still=True)
    subprocess.run(['ffmpeg','-v','error','-y',*[x for p in paths for x in('-i',p)],'-filter_complex','[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack',out+'/'+prefix+'.png'],check=True)
def count():
    from collections import Counter
    q=Counter()
    dg=bpy.context.evaluated_depsgraph_get()
    for o in C.objects:
        if o.type!='MESH': continue
        m=o.evaluated_get(dg).data
        m.calc_loop_triangles()
        q[o.name.split('.')[0]]+=len(m.loop_triangles)
    print('> triangles',sum(q.values()),q.most_common(18),flush=True)
count()
finish('glasswing',night=False,shots=shots)


def cockpit():
    cam=S.camera
    cam.location=(.37,.322,1.018)
    cam.rotation_euler=(V((.17,-.90,.558))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=19
    cam.data.clip_start=.012
    S.render.filepath=out+'/seat.png'
    bpy.ops.render.render(write_still=True)
cockpit()
cam=S.camera
cam.location=(0,-8.47,1.24)
cam.rotation_euler=(V((0,-.28,.58))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=92
S.render.filepath=out+'/front.png'
bpy.ops.render.render(write_still=True)
clay=mat('study_china',(.455,.441,.424),.37)
for o in C.objects:
    if o.type=='MESH' and o.data.materials[0].name.split('_')[0] in ('paint','satin','steel','chrome','carbon','cast'):
        o.data.materials[0]=clay
S.cycles.samples=10 if os.getenv('FAST') else 32
views('clay')

