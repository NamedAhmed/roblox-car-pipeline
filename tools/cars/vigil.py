# Brief: solemn, sinister, ornate. 6.0 x 2.15 x 1.35 m. Wheelbase 4.45, front tyres 0.74 x 0.19, rear 0.94 x 0.32.
# Remember it by: the rear body is a chapel. Lit lancet windows between carved columns, running round a curved apse tail.
# The V8 breathes through upright organ pipes. Budget 55,000 triangles.
# Materials: lacquer (black over violet), violet, iron, steel, stained (glass and lamps, colour per pane), tyre.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from car_kit import *
import numpy as np
M['lacquer']=mat('lacquer',(.015,.007,.028),.15); M['violet']=mat('violet',(.050,.010,.095),.2,.25); M['iron']=mat('iron',(.085,.075,.07),.42,.85); M['steel']=mat('steel',(.42,.40,.38),.26,.9); M['tyre']=mat('tyre',(.016,.016,.018),.7); M['stained']=mat('stained',(1,1,1),.25)
for n in('lacquer','violet'): b=M[n].node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=.8; b.inputs['Coat Roughness'].default_value=.05
nt=M['stained'].node_tree; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; b=nt.nodes['Principled BSDF']; nt.links.new(at.outputs[0],b.inputs['Base Color']); nt.links.new(at.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=2.4
# ---- helpers the kit lacks
def smooth(o,deg=35):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(deg)); return o
def pairobj(n,P,F,m,bev=0,thick=0,deg=35,both=True):
    a=smooth(obj(n+('L' if both else ''),P,F,m,bev,thick,True),deg)
    if both: smooth(obj(n+'R',[flip(p) for p in P],F,m,bev,thick,True),deg)
def grid(n,rows,m,thick=0,deg=35,both=True,bev=0):
    w=len(rows[0]); pairobj(n,[p for r in rows for p in r],[(i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j) for i in range(len(rows)-1) for j in range(w-1)],m,bev,thick,deg,both)
class Kit: # collects many small sweeps and turnings into one mesh
    def __init__(s): s.P=[]; s.F=[]
    def sweep(s,pts,r,k=6,flat=1):
        pts=[V(p) for p in pts]; N=len(pts); u=None; b=len(s.P)
        for i,p in enumerate(pts):
            d=(pts[min(i+1,N-1)]-pts[max(i-1,0)]).normalized(); u=(d.orthogonal() if u is None else u-d*u.dot(d)).normalized(); w=d.cross(u); q=r[i] if isinstance(r,(list,tuple)) else r
            s.P+=[p+(u*math.cos(j*2*pi/k)+w*math.sin(j*2*pi/k))*q for j in range(k)]
        s.F+=[(b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j) for i in range(N-1) for j in range(k)]+[tuple(range(b,b+k)),tuple(range(b+(N-1)*k,b+N*k))]
    def turn(s,at,prof,k=8,axis=(0,0,1),tw=0,flute=0): # prof: radius, distance along axis
        a=V(axis).normalized(); u=a.orthogonal().normalized(); w=a.cross(u); at=V(at); b=len(s.P); N=len(prof)
        for i,(r,h) in enumerate(prof): s.P+=[at+a*h+(u*math.cos(j*2*pi/k+tw*h)+w*math.sin(j*2*pi/k+tw*h))*r*(1-flute*(j%2)) for j in range(k)]
        s.F+=[(b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j) for i in range(N-1) for j in range(k)]+[tuple(range(b,b+k)),tuple(range(b+(N-1)*k,b+N*k))]
    def done(s,n,m,both=True,deg=35): pairobj(n,s.P,s.F,m,deg=deg,both=both)
def panes(n,polys,both=True): # polys: (points, colour), wound to face out
    for sfx,f in((('L',0),('R',1)) if both else (('',0),)):
        P=[];F=[]
        for p,_ in polys: F.append(tuple(range(len(P),len(P)+len(p)))); P+=[flip(q) for q in p[::-1]] if f else p
        d=bpy.data.meshes.new(n+sfx); d.from_pydata([tuple(p) for p in P],[],F); d.materials.append(M['stained']); a=d.color_attributes.new('Col','FLOAT_COLOR','CORNER')
        for q,(_,c) in zip(d.polygons,polys):
            for l in q.loop_indices: a.data[l].color=(*c,1)
        C.objects.link(bpy.data.objects.new(n+sfx,d))
RUBY,VIO,COB,AMB,ROSE=(.62,.006,.012),(.17,.008,.36),(.012,.05,.36),(.95,.30,.02),(.70,.02,.10)
lerp=lambda x,T:float(np.interp(x,[a for a,_ in T],[b for _,b in T]))
# ---- chapel plan: u is metres along the wall from the cowl, round the apse to the centre of the tail
AY,AX,AL=2.18,.70,.80
wx=[(-1.05,.50),(-.80,.575),(-.50,.635),(-.1,.675),(.5,.70),(1.4,.71),(AY,AX)]
line=[(lerp(y,wx),y) for y in np.linspace(-1.05,AY,40)]+[(AX*math.cos(a),AY+AL*math.sin(a)) for a in np.linspace(0,pi/2,41)[1:]]
ds=[0]
for a,b in zip(line,line[1:]): ds.append(ds[-1]+math.hypot(a[0]-b[0],a[1]-b[1]))
UE=ds[-1]; ulerp=lambda u,i:float(np.interp(u,ds,[p[i] for p in line])); uy=lambda y:float(np.interp(y,[p[1] for p in line],ds)); UA=uy(AY)
def nrm(u):
    a,b=max(0,u-.03),min(UE,u+.03); tx,ty=ulerp(b,0)-ulerp(a,0),ulerp(b,1)-ulerp(a,1); L=math.hypot(tx,ty); return (0,1) if u>UE-.004 else (ty/L,-tx/L)
EAVE=lambda y:lerp(y,[(-.62,1.03),(0,1.075),(1.2,1.09),(2.2,1.06),(3,1.03)])
RIDGE=lambda y:lerp(y,[(-.62,1.13),(-.1,1.215),(.8,1.262),(1.6,1.262),(2.2,1.235)])
def W(u,z,o=0): # wall point: leans in as it climbs, o is out from the wall
    x,y=ulerp(u,0),ulerp(u,1); nx,ny=nrm(u); k=o-.075*max(0,(z-.55)/.55)**1.7-.05*max(0,(.42-z)/.25)**1.5; return (x+nx*k,y+ny*k,z)
def roof(u,q,o=0): # q 0 at the eave, 1 on the ridge
    e=W(u,EAVE(ulerp(u,1))); y1=min(e[1],AY); z1=RIDGE(y1); a=q*pi/2; c,s=math.cos(a)**.92,math.sin(a); z=e[2]+(z1-e[2])*s; return (e[0]*c+nrm(u)[0]*o*c,y1+(e[1]-y1)*c+nrm(u)[1]*o*c,z+o*s)
# ---- window bays
def lancet(w,h,n=5): # half outline mirrored: jambs then a two-centred pointed arch, counter clockwise from bottom left
    R=w*1.18; sp=h-math.sqrt(R*R-(R-w/2)**2); A=[(-w/2+R-R*math.cos(a),sp+R*math.sin(a)) for a in np.linspace(0,math.acos((R-w/2)/R),n+1)]
    left=[(-w/2,0),(-w/2,sp*.5)]+A; return [(-x,y) for x,y in left]+[(x,y) for x,y in left[::-1][1:]]
def clip(poly,a,b,c): # keep a*x+b*y<=c
    R=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        dp,dq=a*p[0]+b*p[1]-c,a*q[0]+b*q[1]-c
        if dp<=0: R.append(p)
        if dp*dq<0: t=dp/(dp-dq); R.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return R
def shrink(poly,e):
    A=sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(poly,poly[1:]+poly[:1])); R=poly
    if A<0: poly=poly[::-1]; R=poly
    for p,q in zip(poly,poly[1:]+poly[:1]):
        dx,dy=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dy)
        if L<1e-6: continue
        nx,ny=dy/L,-dx/L; R=clip(R,nx,ny,nx*p[0]+ny*p[1]-e)
        if len(R)<3: return []
    return R
def leaded(out,cx,cy,rr,seed,step=.068): # border strip, roundel in the head, diamonds in the field
    out=out if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(out,out[1:]+out[:1]))>0 else out[::-1]
    R=[]; inn=shrink(out,.026)
    for p,q in zip(out,out[1:]+out[:1]): # border pieces
        dx,dy=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dy)
        if L<.004: continue
        nx,ny=dy/L,-dx/L; m=max(1,round(L/.085))
        for i in range(m):
            a,b=(p[0]+dx*i/m,p[1]+dy*i/m),(p[0]+dx*(i+1)/m,p[1]+dy*(i+1)/m); R.append(([a,b,(b[0]-nx*.022,b[1]-ny*.022),(a[0]-nx*.022,a[1]-ny*.022)],COB if (len(R)+seed)%4 else AMB))
    c8=[(cx+rr*math.cos(i*pi/6),cy+rr*math.sin(i*pi/6)) for i in range(12)]; r3=rr*.42
    R.append(([(cx+r3*math.cos(i*pi/4),cy+r3*math.sin(i*pi/4)) for i in range(8)],AMB))
    for i in range(6): a=i*pi/3; R.append(([(cx+r*math.cos(a+t),cy+r*math.sin(a+t)) for r,t in((r3*1.12,.06),(rr*.97,.03),(rr*1.0,pi/6),(rr*.97,pi/3-.03),(r3*1.12,pi/3-.06))],RUBY if i%2 else ROSE))
    H=step*1.5
    for i in range(-9,10):
        for j in range(-12,13):
            x0,y0=(i*step),(j*H+(i%2)*H/2)+cy*.35; d=clip(clip(clip(clip(inn,1/step,1/(H/2),1+x0/step+y0/(H/2)),-1/step,1/(H/2),1-x0/step+y0/(H/2)),1/step,-1/(H/2),1+x0/step-y0/(H/2)),-1/step,-1/(H/2),1-x0/step-y0/(H/2))
            if len(d)<3: continue
            mx,my=sum(p[0] for p in d)/len(d),sum(p[1] for p in d)/len(d)
            L=math.hypot(mx-cx,my-cy)
            if L<rr*1.05: continue
            nx,ny=(mx-cx)/L,(my-cy)/L; d=clip(d,-nx,-ny,-(nx*cx+ny*cy+rr*1.06)) # keep outside the roundel
            if len(d)>2: R.append((d,(VIO,RUBY,VIO,RUBY,COB,AMB)[(i+2*j+seed)%6]))
    return [(s,c) for s,c in((shrink(p,.0032),c) for p,c in R) if len(s)>2]
Z0=.45
glass=[]; tr=Kit(); cols=Kit(); wallP=[]; wallF=[]
def bay(u0,u1,z0,w,h,seed,sill): # wall patch with a hole, deep splayed jamb, iron back, panes, tracery
    global wallP,wallF
    uc=(u0+u1)/2; H=[(uc+x,sill+y) for x,y in lancet(w,h)]; k=len(H); e=lambda u:EAVE(ulerp(u,1)); Bd=[]
    for i,(u,z) in enumerate(H): # matching point on the bay border
        x,y=u-uc,z-sill
        if i<2: Bd.append((u1,z0 if i==0 else z))
        elif i>=k-2: Bd.append((u0,z0 if i==k-1 else z))
        else:
            m=(i-2)/(k-5) # climbs the right edge, crosses the eave, comes down the left
            Bd.append((u1,z+(e(u1)-z)*m/.28) if m<.28 else (u0,z+(e(u0)-z)*(1-m)/.28) if m>.72 else (u1+(u0-u1)*(m-.28)/.44,e(u1+(u0-u1)*(m-.28)/.44)))
    b=len(wallP); L=[Bd,[((a+2*c)/3,(p+2*q)/3) for (a,p),(c,q) in zip(Bd,H)],H]
    for r in L: wallP+=[W(u,z) for u,z in r]
    wallP+=[W(uc+(u-uc)*.93,sill+.008+(z-sill)*.965,-.045) for u,z in H]; wallF+=[(b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j) for i in range(3) for j in range(k)]
    wallF+=[]
    inn=[(x*.93,.008+y*.965) for x,y in lancet(w,h)]; back.append([W(uc+x,sill+y,-.050) for x,y in inn])
    for p,c in leaded(inn,0,h-w*.62,w*.27,seed): glass.append(([W(uc+x,sill+y,-.044) for x,y in p],c))
    tr.sweep([W(u,z,.004) for u,z in [H[-1]]+H],.0085,6) # iron hood round the opening
    tr.sweep([W(uc-w*.56,sill-.012,.012),W(uc+w*.56,sill-.012,.012)],.014,6)
    t=W(uc,sill+h+.018,.012); tr.turn(t,[(.004,-.02),(.016,0),(.006,.018),(.011,.028),(.001,.05)],6) # finial
back=[]
uD0,uD1=uy(-.60),uy(.12); B0=[uD1+i*(uy(1.44)-uD1)/4 for i in range(5)]
Bh=[B0[-1]+i*(uy(2.30)-B0[-1])/3 for i in range(4)]; aw=(UE-Bh[-1])/2.5; Ba=[Bh[-1]+i*aw for i in range(3)]
for i in range(4): bay(B0[i],B0[i+1],Z0,.235,.56,i,.49)
for i in range(3): bay(Bh[i],Bh[i+1],.80,.17,.20,i+1,.825)
for i in range(2): bay(Ba[i],Ba[i+1],Z0,.225,.53,i,.485)
um=(uD0+uD1)/2; bay(uD0,um,.66,.235,.275,2,.725); bay(um,uD1,.66,.235,.275,3,.725) # chopped door glass, twin low lancets
cpan=len(back)
# centre of the apse is its own unmirrored bay, so mirror the wall about the tail
uC0=Ba[-1]
grid('ApseLow',[[W(u,z) for u in np.linspace(uC0,UE,5)] for z in(Z0,.485)],'lacquer')
def cw(x): # tail centre: x signed distance from the middle
    return lambda z,o=0:(lambda p:p if x>=0 else flip(p))(W(UE-abs(x),z,o))
w,h,sill=.27,.545,.485; hc=UE-uC0; H=[(x,sill+y) for x,y in lancet(w,h)]; k=len(H); Bd=[]
for i,(x,z) in enumerate(H):
    m=(i-2)/(k-5); e=EAVE(3); Bd.append((hc,z) if i<2 else (-hc,z) if i>=k-2 else (hc,z+(e-z)*m/.28) if m<.28 else (-hc,z+(e-z)*(1-m)/.28) if m>.72 else (hc-2*hc*(m-.28)/.44,e))
P=[];L=[Bd,H]
for r in L: P+=[cw(x)(z) for x,z in r]
P+=[cw(x*.93)(sill+.008+(z-sill)*.965,-.045) for x,z in H]
pairobj('ApseCentre',P,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(2) for j in range(k)],'lacquer',both=False)
inn=[(x*.93,.008+y*.965) for x,y in lancet(w,h)]; cp=[cw(x)(sill+y,-.050) for x,y in inn]; pairobj('ApseCentreBack',cp,[tuple(range(len(cp)))],'iron',both=False)
panes('ApseCentreGlass',[([cw(-x)(sill+y,-.044) for x,y in p][::-1],c) for p,c in leaded(inn,0,h-.165,.085,1)],False)
tk=Kit(); tk.sweep([cw(x)(z,.004) for x,z in [H[-1]]+H],.0095,6); tk.sweep([cw(-.16)(sill-.012,.012),cw(0)(sill-.012,.012),cw(.16)(sill-.012,.012)],.014,6); t=cw(0)(sill+h+.01,.012); tk.turn(t,[(.004,-.02),(.018,0),(.006,.02),(.012,.032),(.001,.058)],6); tk.done('ApseCentreIron','iron',False)
pairobj('Nave',wallP,wallF,'lacquer')
pairobj('GlassBack',[p for r in back for p in r],[tuple(range(sum(map(len,back[:i])),sum(map(len,back[:i+1])))) for i in range(len(back))],'iron')
G=[(p[::-1],c) if (V(p[1])-V(p[0])).cross(V(p[2])-V(p[1])).dot(V((p[0][0],p[0][1]-min(p[0][1],AY),0)))<0 else (p,c) for p,c in glass]; panes('SideGlass',G)
# ---- carved columns, twisted shafts, ribs over the vault
def column(u,z0,z1,r):
    a=V(W(u,z0,r*.35)); b=V(W(u,z1,r*.35)); d=b-a; H=d.length; cols.turn(a,[(r*1.75,0),(r*1.75,.018),(r*1.25,.032),(r*1.45,.045),(r,.062)],8,d)
    cols.turn(a,[(r*.98,.055+(H-.13)*i/9) for i in range(10)],8,d,tw=9,flute=.24); cols.turn(a,[(r,H-.085),(r*1.35,H-.072),(r*1.05,H-.06),(r*1.35,H-.035),(r*2.0,H-.012),(r*2.0,H+.004)],8,d)
for u in B0: column(u,Z0,EAVE(ulerp(u,1)),.026)
column(um,.66,EAVE(ulerp(um,1)),.018)
for u in Bh[1:-1]: column(u,.80,EAVE(ulerp(u,1)),.020)
for u in Ba: column(u,Z0,EAVE(ulerp(u,1)),.026)
cols.done('Columns','iron',deg=50)
Ru=sorted(set([uD0+i*(uD1-uD0)/5 for i in range(6)]+[a+(b-a)*q for a,b in zip(B0+Bh[1:]+Ba[1:],(B0+Bh[1:]+Ba[1:]+[UE])[1:]) for q in(0,.5,1)]))
grid('Roof',[[roof(u,q) for u in Ru] for q in(0,.12,.27,.44,.62,.81,1)],'lacquer',deg=60)
ribs=Kit()
for u in B0+Bh[1:]+Ba[1:]: ribs.sweep([roof(u,q,.004) for q in np.linspace(0,.985,9)],[.017]*8+[.012],6)
ribs.sweep([W(u,EAVE(ulerp(u,1)),.006) for u in Ru],.015,6); ribs.done('Ribs','iron')
ir=Kit(); ys=np.linspace(-.1,AY,9); ir.sweep([(0,y,RIDGE(y)+.006) for y in ys],.016,6)
cy=np.arange(.12,AY-.02,.147) # roof cresting: trefoil spears joined by small arches
for i,y in enumerate(cy):
    z=RIDGE(y); hh=.062+.02*(i%2); ir.turn((0,y,z),[(.008,0),(.006,hh*.45),(.013,hh*.55),(.005,hh*.66),(.014,hh*.8),(.001,hh*1.25)],5)
    if i<len(cy)-1: ir.sweep([(0,y+.147*q,z+.012+.038*math.sin(pi*q)**.7) for q in(0,.12,.3,.5,.7,.88,1)],.0045,4)
z=RIDGE(AY); ir.turn((0,AY,z-.01),[(.05,0),(.05,.012),(.022,.03),(.012,.05),(.026,.062),(.012,.075),(.018,.09),(.001,.145)],8); ir.done('Cresting','iron',False)
# ---- lower body: door, cowl, sill board, windscreen
def lowwall(n,us,z1,m='lacquer',thick=.012): grid(n,[[W(u,.24+(z1(u)-.24)*q) for u in us] for q in(0,.3,.62,1)],m,thick)
top=lambda u:lerp(ulerp(u,1),[(-1.05,.66),(-.60,.735)])
lowwall('Cowl',list(np.linspace(0,uD0-.008,6)),top)
lowwall('Door',list(np.linspace(uD0+.006,uD1-.006,6)),lambda u:.655)
lowwall('NaveLow',list(np.linspace(uD1+.006,uy(1.5),6)),lambda u:Z0+.004); lowwall('ApseSkirt',list(np.linspace(uy(1.5),UE,14)),lambda u:Z0+.004)
grid('CowlTop',[[(W(uy(y),top(uy(y)))[0]*math.cos(a)**.72,y,top(uy(y))+(.17+.025*(y+1.05)/.45)*math.sin(a)) for a in np.linspace(0,pi/2,7)] for y in(-1.06,-.9,-.75,-.60,-.50)],'lacquer',.012)
grid('Firewall',[[(.495*math.cos(a)**.72*q,-1.045,.66+.165*math.sin(a)*q) for a in np.linspace(0,pi/2,7)] for q in(.02,1)]+[[(.50*(1-i/6),-1.045,.24) for i in range(7)]],'violet')
A=lambda q:(0,-.74+.24*q,.875+.23*q); Bq=lambda q:tuple(V(W(uD0,top(uD0)))*(1-q)+V(W(uD0,EAVE(-.6)))*q) # vee screen, leaning back
grid('Windscreen',[[tuple(V(A(q))*(1-t)+V(Bq(q))*t+V((0,-.05*math.sin(pi*t),.0))) for t in(0,.2,.4,.6,.8,1)] for q in(0,.5,1)],'lacquer')
fr=Kit(); T=np.linspace(0,1,7); arc=lambda q:[tuple(V(A(q))*(1-t)+V(Bq(q))*t+V((0,-.05*math.sin(pi*t),.0))) for t in T]
fr.sweep(arc(0),.013); fr.sweep(arc(1),.016); fr.sweep([A(0),A(1)],.012); fr.sweep([Bq(0),Bq(1)],.017)
for t in(.36,.70): fr.sweep([tuple(V(A(q))*(1-t)+V(Bq(q))*t+V((0,-.05*math.sin(pi*t)-.003,0))) for q in(0,1)],.005,5)
fr.done('ScreenFrame','iron')
u0=uD0; grid('RoofFront',[[tuple(V(a)*(1-q)+V(roof(uD0,s))*q) for a,s in zip(arc(1)[::-1],np.linspace(0,1,7))] for q in(0,.5,1)],'lacquer',deg=60)
RW_=(.885,2.0,.47); RA_=.525
# haunch: a pointed-arch section drawn round the rear wheel, its toe runs out along the sill
sec=[(.655,.0),(.72,.035),(.80,.075),(.880,.108),(.95,.080),(1.02,.042),(1.065,.0),(1.06,-.035)]
th=[(-7,.50,.1),(9,.34,.5),(26,.145,.85),(46,.05,1),(66,.012,1),(84,.0,1),(102,.0,1),(120,.02,1),(138,.075,.9),(154,.18,.7),(168,.33,.35)]
rows=[]
for x,dr in sec:
    r=[]
    for a,ex,ht in th: a=math.radians(a); R=RA_+max(0,dr)*ht+(ex if dr>0 else 0)*(1 if x<1.03 else .55)*max(0,min(1,dr/.042)); R=RA_+(R-RA_) if dr>=0 else RA_+dr*0-.0; r.append((min(x,1.065)-(.05 if a<.1 else 0)*(x>.9),RW_[1]-R*math.cos(a),RW_[2]+R*math.sin(a)))
    rows.append(r)
grid('Haunch',rows[:-1],'violet',.016,deg=50)
K=Kit(); K.sweep([(p[0],p[1],p[2]+.004) for p in rows[3]],[.004]+[.010]*9+[.003],6); K.sweep([(p[0]+.002,p[1],p[2]) for p in rows[6]],.011,6)
# sill board with a scrolled iron rail
Y=np.linspace(-1.0,1.36,9); bx=[.56,.72,.82,.86,.875,.885,.89,.90,.90]
grid('Sill',[[(lerp(y,wx)-.02,y,.31) for y in Y],[(x-.03,y,.285) for x,y in zip(bx,Y)],[(x,y,.255) for x,y in zip(bx,Y)],[(x-.02,y,.19) for x,y in zip(bx,Y)],[(x-.14,y,.165) for x,y in zip(bx,Y)]],'violet',.014,deg=50)
K.sweep([(x+.004,y,.262) for x,y in zip(bx,Y)],.010,6)
def scroll(p0,su,sz,s,rad=.0055): # an S scroll on the wall, su metres along, sz high
    pts=[]
    for i in range(12): a=i*.62; r=(1-i/13); pts.append((s*(.27-.23*r*math.cos(a)),.27-.27*r*math.sin(a)))
    A_=[(x*2*su,.5*sz+ (y-.27)*2*sz) for x,y in pts]; full=A_[::-1]; K.sweep([W(p0[0]+x,p0[1]+z,.012) for x,z in full],[.003]+[rad]*(len(full)-2)+[.004],5)
for i in range(4):
    c=(B0[i]+B0[i+1])/2
    for s in(1,-1): scroll((c,.355),.13,.085,s)
for u in B0[1:-1]: K.turn(W(u,.37,.012),[(.016,-.055),(.007,-.03),(.018,0),(.007,.03),(.012,.05),(.002,.08)],6)
for c in((Ba[0]+Ba[1])/2,(Ba[1]+Ba[2])/2,UE-.0):
    for s in((1,-1) if c<UE-.01 else (-1,)): scroll((c,.355),.12,.085,s)
K.sweep([W(u,.455,.012) for u in np.linspace(uD1,uy(1.40),8)],.010,6); K.sweep([W(u,.455,.012) for u in np.linspace(Bh[-1],UE,9)],.010,6); K.sweep([W(u,.27,.010) for u in np.linspace(uy(2.45),UE,9)],.013,6)
for i in range(3): # pointed louvres in the cowl, one iron hood each, stepping up towards the door
    u=.11+i*.105; h=.20+.05*i; o=lancet(.066,h,3); pairobj(f'Louvre{i+1}',[W(u+x,.36+y,.009) for x,y in o],[tuple(range(len(o)))],'tyre'); K.sweep([W(u+x,.36+y,.013) for x,y in [o[-1]]+o],.0065,5); K.sweep([W(u,.37,.013),W(u,.36+h*.86,.013)],.0045,5)
# strap hinges and ring handle on the door
for z in(.40,.58):
    K.sweep([W(u,z,.012) for u in np.linspace(uD0+.02,uD0+.36,5)],[.011,.011,.010,.008,.003],6)
    for s in(1,-1): K.sweep([W(uD0+.24+x,z+s*y,.012) for x,y in((0,0),(.05,.012),(.09,.04),(.075,.068),(.045,.058),(.052,.04))],[.006]*5+[.003],5)
K.turn(W(uD1-.09,.56,0),[(.022,0),(.022,.010),(.010,.024),(.001,.03)],8,(1,0,0)); K.sweep([W(uD1-.09+.034*math.sin(a),.525-.034*math.cos(a)+.0,.022) for a in np.linspace(-2.7,2.7,10)],.006,5)
K.done('Ironwork','iron',deg=50)
# flying buttresses from the haunch blade to the eave
F_=Kit()
for y in(1.63,2.02):
    u=uy(y); e=W(u,EAVE(y)-.02,.012); x0=.875; zb=RW_[2]+math.sqrt(max(0,(RA_+.108)**2-(y-RW_[1])**2)); F_.sweep([(x0,y,zb-.02),(x0-.004,y,zb+.035),(x0-.045,y,zb+.085),(e[0]+.03,y,e[2]-.03),e],[.016,.014,.011,.010,.012],6); F_.turn((x0,y,zb-.01),[(.026,0),(.026,.02),(.014,.035),(.012,.075),(.020,.085),(.001,.165)],6)
F_.done('Buttress','iron',deg=50)
# tail lanterns, ruby
def lantern(n,c,s,cols_,m='iron',k=6):
    L=Kit(); c=V(c); L.turn(c,[(.012*s,-.15*s),(.03*s,-.125*s),(.062*s,-.105*s),(.062*s,-.09*s)],k); L.turn(c,[(.074*s,.088*s),(.074*s,.10*s),(.045*s,.135*s),(.022*s,.15*s),(.026*s,.165*s),(.010*s,.18*s),(.016*s,.195*s),(.001*s,.25*s)],k)
    z=V((0,0,1)); u=z.orthogonal().normalized(); w=z.cross(u); q=[]
    dirs=[u*math.cos(j*2*pi/k)+w*math.sin(j*2*pi/k) for j in range(k)]
    for j in range(k):
        L.sweep([c+dirs[j]*.060*s-z*.095*s,c+dirs[j]*.070*s+z*.092*s],.006*s,4); a,b=dirs[j],dirs[(j+1)%k]
        q.append(([c+a*.054*s-z*.092*s,c+b*.054*s-z*.092*s,c+b*.0635*s+z*.09*s,c+a*.0635*s+z*.09*s],cols_[j%len(cols_)]))
    L.done(n+'Cage',m,deg=30); panes(n,q)
lantern('TailLamp',(.80,2.86,.60),.74,(RUBY,))
t=Kit(); t.sweep([(.80,2.86,.49),(.80,2.85,.45),(.72,2.78,.41),(.52,2.68,.36)],.013,6); t.done('TailBracket','iron')
# ---- chassis, front axle, dark core
core('Core',[(-1.04,.40,.44,.20,.72),(-.55,.56,.56,.18,.76),(1.36,.62,.62,.18,.80),(1.44,.60,.56,.20,.80),(2.4,.58,.56,.22,.80),(2.72,.42,.40,.26,.80),(2.90,.18,.18,.28,.80)],'tyre')
ch=Kit(); ch.sweep([(.30,-2.62,.36),(.31,-2.45,.385),(.33,-2.0,.33),(.40,-1.3,.27),(.44,-.95,.26)],.036,8)
ch.done('Rail','violet')
FWc=(.80,-2.45,.37); c=Kit(); c.sweep([(-.0,-2.45,.27),(.35,-2.45,.27),(.52,-2.45,.33),(.68,-2.45,.37)],.024,8); c.sweep([(.0,-2.45,.415),(.2,-2.45,.40),(.42,-2.45,.345),(.55,-2.45,.33)],.016,6); c.sweep([(.0,-2.45,.44),(.2,-2.45,.43),(.32,-2.45,.40)],.014,6)
c.sweep([(.50,-2.45,.30),(.47,-1.6,.27),(.47,-1.0,.27)],[.018,.022,.018],8); c.sweep([(.50,-2.45,.36),(.47,-1.9,.32),(.47,-1.6,.29)],.012,6); c.sweep([(-.6,-2.36,.30),(.6,-2.36,.30)],.011,6); c.turn((.66,-2.45,.27),[(.03,0),(.034,.05),(.034,.15),(.03,.20)],8)
c.sweep([(.56,-2.45,.36),(.50,-2.38,.52),(.36,-2.32,.60)],.016,6); c.turn((.40,-2.33,.575),[(.035,-.02),(.035,.02)],10,(.3,0,1)); c.done('FrontAxle','steel')
# ---- radiator portal
def arch(w,h,n=8):
    R=w*1.05; sp=h-math.sqrt(R*R-(R-w/2)**2); return [(w/2,0),(w/2,sp*.5)]+[(w/2-R+R*math.cos(a),sp+R*math.sin(a)) for a in np.linspace(0,math.acos((R-w/2)/R),n)]
O=[arch(.50,.66),arch(.56,.71),arch(.54,.70),arch(.40,.585),arch(.38,.57)]; yy=[-2.02,-2.12,-2.235,-2.25,-2.19]; zz=[.36,.35,.35,.395,.40]
grid('RadiatorShell',[[(x,y,z+q) for x,q in o] for o,y,z in zip(O,yy,zz)],'violet',deg=40); a=O[4]; n=len(a)
pairobj('RadiatorCore',[(x,-2.18,.40+q) for x,q in a]+[(0,-2.18,.40)],[tuple(range(n+1))],'tyre'); a=O[0]; pairobj('RadiatorBack',[(x,-2.02,.36+q) for x,q in a]+[(0,-2.02,.36)],[tuple(range(n+1))],'tyre')
gr=Kit(); hz=lambda x:np.interp(x,[p[0] for p in O[4]][::-1],[p[1] for p in O[4]][::-1])
for x in(.045,.09,.135): gr.sweep([(x,-2.215,.40),(x,-2.222,.62),(x,-2.215,.40+float(hz(x))-.01)],.0075,6); gr.turn((x,-2.226,.60),[(.006,-.02),(.014,0),(.006,.02)],6)
gr.sweep([(0,-2.215,.40),(0,-2.222,.62),(0,-2.215,.955)],.0085,6); gr.sweep([(0,-2.228,.60),(.187,-2.224,.60)],.008,6)
gr.sweep([((.058+.030*math.cos(4*a))*math.cos(a),-2.232,.775+(.058+.030*math.cos(4*a))*math.sin(a)) for a in np.linspace(-pi/2,pi/2,17)],.008,6) # open quatrefoil
o=O[2]; gr.sweep([(x,-2.243,.35+q) for x,q in o],.012,6); gr.turn((0,-2.17,1.05),[(.035,0),(.035,.012),(.014,.025),(.022,.04),(.010,.055),(.001,.12)],8); gr.done('RadiatorIron','iron',deg=45)
lantern('Lamp',(.45,-2.24,.66),1.12,((1,.62,.22),(1,.50,.12))); t=Kit(); t.sweep([(.29,-2.16,.46),(.38,-2.20,.44),(.45,-2.24,.475),(.45,-2.24,.50)],.014,6); t.sweep([(.29,-2.16,.52),(.33,-2.18,.50),(.35,-2.19,.46),(.33,-2.18,.44)],.007,5); t.done('LampBracket','iron')
# ---- V8 with an organ of upright pipes
E0,E1=-1.86,-1.14
grid('Block',[[(x,y,z) for x,z in((0,.24),(.13,.25),(.18,.33),(.20,.45),(.23,.56),(.12,.64),(0,.64))] for y in(E0,E1)],'violet',.02,30); 
e=Kit(); e.turn((0,E0-.015,.36),[(.10,0),(.10,-.03),(.03,-.035),(.03,-.05)],16,(0,1,0)); e.turn((0,E0-.015,.56),[(.065,0),(.065,-.03),(.03,-.04)],14,(0,1,0)); e.turn((.17,E0+.0,.47),[(.05,.02),(.05,-.05),(.02,-.055)],12,(0,1,0))
hd=V((.62,0,.78)); 
def slab(k,c,n,w,y0,y1,h,r=.02): # bevelled bar along y, facing n
    n=V(n).normalized(); s=V((n.z,0,-n.x)); c=V(c); q=[(-w,0),(-w,h-r),(-w+r,h),(w-r,h),(w,h-r),(w,0)]; b=len(k.P)
    for y in(y0,y0+r,y1-r,y1):
        i=.0 if y in(y0+r,y1-r) else r*.6; k.P+=[c+V((0,y,0))+s*(a*(1-i/w))+n*(z-(i if z>0 else 0)) for a,z in q]
    m=6; k.F+=[(b+i*m+j,b+i*m+(j+1)%m,b+(i+1)*m+(j+1)%m,b+(i+1)*m+j) for i in range(3) for j in range(m)]+[tuple(range(b,b+m)),tuple(range(b+3*m,b+4*m))]
slab(e,(.19,0,.53),hd,.095,E0+.01,E1-.01,.10); vc=Kit(); slab(vc,V((.19,0,.53))+hd*.10,hd,.075,E0+.03,E1-.03,.062)
for i in(-2,-1,0,1,2): slab(e,V((.19,0,.53))+hd*.155+V((hd.z,0,-hd.x))*i*.024,hd,.0065,E0+.07,E1-.07,.016,.004)
vc.done('RockerCover','violet',deg=30)
slab(e,(0,0,.62),(0,0,1),.12,E0+.06,E1-.06,.09)
for i in range(4): # ram stacks
    y=E0+.13+i*.153; e.turn((.055,y,.70),[(.036,0),(.034,.07),(.036,.10),(.055,.135),(.050,.132),(.030,.10)],12,(.10,0,1))
e.sweep([(.13,E0+.08,.735),(.13,E1-.08,.735)],.008,6); e.turn((0,E1-.0,.66),[(.05,0),(.055,.05),(.05,.11),(.02,.125)],12)
for i in range(4): y=E0+.10+i*.175; e.sweep([(0,E1,.76),(.12,E1-.02,.80),(.20,y+.05,.735),(.245,y,.69)],.005,5)
e.done('Engine','steel',deg=35)
fan=Kit(); fan.turn((0,E0-.06,.50),[(.03,0),(.03,-.05),(.01,-.06)],10,(0,1,0)); fan.done('Pulley','iron',False)
org=Kit(); mo=Kit(); hs=(.98,1.10,1.22,1.32)
for i in range(4):
    y=E0+.075+i*.19; y1=E0+.10+i*.165; z=hs[i]; org.sweep([(.262,y,.545),(.33,y,.53),(.385,(y+y1)/2,.565),(.41,y1,.64),(.418,y1,.76),(.43,y1,z)],[.027,.027,.027,.027,.033,.037],12)
    d=V((.012,0,1)).normalized(); mo.turn((.421,y1,.80),[(.037,-.012),(.041,-.004),(.041,.004),(.037,.012)],12); mo.turn((.4295,y1,z),[(.038,-.02),(.046,-.008),(.046,.004),(.034,.004),(.030,-.05)],12) # foot collar and crown
    mo.sweep([(.462+x,y1+q,.845+w) for x,q,w in((-.003,-.026,0),(.0,0,-.006),(-.003,.026,0))],.006,5); mo.sweep([(.462+x,y1+q,.89+w) for x,q,w in((-.003,-.026,0),(.003,0,.026),(-.003,.026,0))],.006,5) # organ lip
mo.sweep([(.452,E0+.10,.94),(.456,E1-.12,.94)],.007,6)
org.done('OrganPipe','steel',deg=60); mo.done('OrganTrim','iron',deg=45)
# ---- rose-window wheels
def rose(n,c,R,W_,rim,k,dish):
    h=W_/2; lathe(n+'Tyre',c,[(rim,-h*.8),(R*.90,-h),(R*.972,-h*.88),(R,-h*.55),(R,h*.55),(R*.972,h*.88),(R*.90,h),(rim+.012,h*.86),(rim,h*.7)],40,'tyre')
    lathe(n+'Rim',c,[(rim+.010,h*.78),(rim+.012,h*.90),(rim-.016,h*.90),(rim-.026,h*.55),(rim-.030,-h*.6),(.05,-h*.6)],40,'violet'); lathe(n+'Drum',c,[(rim*.62,-h*.6),(rim*.62,h*.0),(rim*.56,h*.08),(.05,h*.08)],24,'steel')
    s=Kit(); X=lambda r:c[0]+h*(dish+(.62-dish)*(r/rim)**2); pt=lambda r,a:(X(r),c[1]+r*math.cos(a),c[2]+r*math.sin(a)); st=2*pi/k
    for i in range(k): # each petal is a pointed arch, neighbours cross
        a=i*st; s.sweep([pt(.055,a-st*.12),pt(rim*.45,a-st*.32),pt(rim*.72,a-st*.42),pt(rim*.88,a-st*.27),pt(rim*.985,a)],[.009,.009,.009,.009,.010],5); s.sweep([pt(.055,a+st*.12),pt(rim*.45,a+st*.32),pt(rim*.72,a+st*.42),pt(rim*.88,a+st*.27),pt(rim*.985,a)],[.009,.009,.009,.009,.010],5)
        s.turn(pt(rim*.70,a),[(.004,-.01),(.017,0),(.004,.012)],6,(1,0,0))
    s.turn((c[0]+h*.0,c[1],c[2]),[(.06,0),(.066,h*dish),(.05,h*dish+.03),(.028,h*dish+.045),(.034,h*dish+.062),(.018,h*dish+.08),(.001,h*dish+.10)],10,(1,0,0)); s.done(n+'Rose','steel',deg=50)
rose('WheelF',FWc,.37,.19,.245,8,.75); rose('WheelR',RW_,.47,.32,.295,10,.45)
worn('iron',(.075,.066,.062),(.40,.33,.24),.42,.8,.45); worn('steel',(.36,.34,.32),(.62,.60,.56),.28,.5,.45)
if __name__=='__main__': finish('vigil',shots=(('a',(3.4,-3.4,1.2),50),('b',(2.6,5.0,1.3),62),('c',(4.2,-.5,.5),40),('d',(1.8,-4.6,1.5),75)) if os.environ.get('CLOSE') else None)
