# blender -b art/skyline/skyline_parts.blend --python tools/split_bay.py   what you see under the bonnet and in the boot of the Skyline -> art/skyline/bay.npz + tex/up maps sky_Bay_*
import sys,os; H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); sys.path.insert(0,H)
from split import *
import bmesh
MAT=dict( # colour, roughness, metal, dirt
 body=((.016,.016,.018),.62,0,.5),iron=((.05,.05,.052),.6,.6,.7),alu=((.42,.42,.42),.42,.9,.55),bright=((.72,.72,.70),.22,1,.2),cover=((.018,.018,.02),.5,.2,.35),pipe=((.30,.23,.17),.42,.9,.6),rubber=((.012,.012,.012),.8,0,.4),
 core=((.03,.03,.032),.7,.5,.5),brass=((.45,.30,.10),.4,.9,.5),white=((.55,.53,.46),.5,0,.45),red=((.32,.02,.015),.45,0,.3),blue=((.02,.05,.22),.5,0,.3),steel=((.35,.35,.36),.38,.95,.5),cloth=((.022,.022,.02),.95,0,.3),yellow=((.5,.3,.03),.5,.3,.4))
S=bpy.context.scene; SET=[]; now='Bay'
def add(bm,mat,smooth=True,bev=0):
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,profile=.7,affect='EDGES')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    d=bpy.data.meshes.new(mat); bm.to_mesh(d); bm.free(); o=bpy.data.objects.new(mat,d); S.collection.objects.link(o); d.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat)); d.polygons.foreach_set('use_smooth',[smooth]*len(d.polygons)); SET.append((now,o)); return o
def box(lo,hi,mat,bev=.02,rot=None):
    lo,hi=V(lo),V(hi); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); M=mathutils.Matrix.Translation((lo+hi)/2)@(mathutils.Euler(rot).to_matrix().to_4x4() if rot else mathutils.Matrix())@mathutils.Matrix.Diagonal((*(hi-lo),1)); bm.transform(M); return add(bm,mat,True,bev)
def lathe(a,b,rs,mat,n=16,cap=True): # round thing along a->b. rs: (how far along, radius)
    a,b=V(a),V(b); R=(b-a).to_track_quat('Z','Y').to_matrix(); L=(b-a).length; bm=bmesh.new(); W=[]
    for t,r in rs: W.append([bm.verts.new(a+R@V((r*math.cos(q*math.tau/n),r*math.sin(q*math.tau/n),t*L))) for q in range(n)])
    for u,v in zip(W,W[1:]):
        for i in range(n): bm.faces.new((u[i],u[(i+1)%n],v[(i+1)%n],v[i]))
    if cap: bm.faces.new(W[0]); bm.faces.new(W[-1])
    return add(bm,mat)
def rod(a,b,r,mat,n=12): return lathe(a,b,[(0,r),(1,r)],mat,n)
def pipe(pts,r,mat,n=8,k=5,loop=False): # smooth tube through points
    p=[V(q) for q in pts]; C=[]; m=len(p)
    for i in range(m if loop else m-1):
        a,b,c,d=(p[(i-1)%m],p[i],p[(i+1)%m],p[(i+2)%m]) if loop else (p[max(i-1,0)],p[i],p[i+1],p[min(i+2,m-1)])
        for j in range(k): t=j/k; C.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not loop: C.append(p[-1])
    bm=bmesh.new(); W=[]; q=len(C); up=V((0,0,1))
    for i,c in enumerate(C):
        d=((C[(i+1)%q]-C[i-1]) if loop else (C[min(i+1,q-1)]-C[max(i-1,0)])).normalized(); u=up-d*up.dot(d); u=u.normalized() if u.length>.05 else V((1,0,0)); up=u; w=d.cross(u); W.append([bm.verts.new(c+(u*math.cos(x*math.tau/n)+w*math.sin(x*math.tau/n))*r) for x in range(n)])
    for u,v in (zip(W,W[1:]+W[:1]) if loop else zip(W,W[1:])):
        for i in range(n): bm.faces.new((u[i],u[(i+1)%n],v[(i+1)%n],v[i]))
    return add(bm,mat)
def sheet(q,mat): bm=bmesh.new(); bm.faces.new([bm.verts.new(v) for v in q]); return add(bm,mat,False)
def engine(y0,y1,z,x0=0): # straight six with two cams, three twin carburettors on the car's left, headers on its right. z: bottom of the sump
    X=lambda x:x+x0; n=6; Y=lambda i:y0+.32+(y1-y0-.5)*i/(n-1)
    box((X(-.3),y0+.25,z),(X(.3),y1-.1,z+.36),'alu',.05); box((X(-.37),y0+.1,z+.34),(X(.37),y1,z+.95),'iron',.03); box((X(-.43),y0+.06,z+.95),(X(.43),y1,z+1.32),'alu',.025)
    for i in range(5): box((X(-.40),Y(i)+.13,z+.42),(X(.40),Y(i)+.2,z+.9),'iron',.012) # casting ribs
    for sx in(-1,1):
        c=X(sx*.25); lathe((c,y0+.04,z+1.36),(c,y1-.02,z+1.36),[(0,.1),(0,.165),(.02,.185),(.98,.185),(1,.165),(1,.1)],'cover',18)
        for i in range(7): y=y0+.1+(y1-y0-.2)*i/6; rod((c+sx*.165,y,z+1.3),(c+sx*.165,y,z+1.46),.022,'bright',6)
        for k in(-.05,0,.05): box((c+k-.008,y0+.3,z+1.535),(c+k+.008,y1-.3,z+1.56),'alu',.004) # ribs on the covers
    box((X(-.07),y0+.12,z+1.3),(X(.07),y1-.1,z+1.42),'alu',.01)
    lathe((X(.25),y0+.5,z+1.5),(X(.25),y0+.5,z+1.62),[(0,.08),(.4,.08),(.5,.1),(1,.1)],'bright',14) # oil cap
    dx,dy=X(-.5),y1-.35; lathe((dx,dy,z+.95),(dx,dy,z+1.5),[(0,.09),(.5,.09),(.52,.14),(.8,.14),(1,.09)],'cover',14)
    for i in range(n):
        pipe([(dx+.06*math.cos(i),dy+.06*math.sin(i),z+1.5),(dx+.1,dy-.05*i,z+1.68),(X(-.07),(Y(i)+dy)/2,z+1.66),(X(0),Y(i),z+1.6),(X(0),Y(i),z+1.4)],.017,'red',5,4)
        pipe([(X(-.4),Y(i),z+1.12),(X(-.66),Y(i),z+1.1),(X(-.84),Y(i)+.04,z+.85),(X(-.9),Y(i)*.45+(y0+1.9)*.55,z+.45),(X(-.78),y0+2.1+.05*(i%3),z+.2),(X(-.72),y1+.1,z+.05)],.055,'pipe',8,4) # headers
        box((X(-.47),Y(i)-.1,z+1.03),(X(-.42),Y(i)+.1,z+1.22),'steel',.01)
    for i in range(3):
        a=(Y(2*i)+Y(2*i+1))/2; w=(Y(1)-Y(0))/2
        for s in(-1,1): rod((X(.42),a+s*w,z+1.12),(X(.66),a+s*w,z+1.16),.075,'alu',12); lathe((X(.93),a+s*w,z+1.2),(X(1.3),a+s*w,z+1.26),[(0,.075),(.55,.082),(.85,.11),(1,.145),(1,.125),(.8,.08),(.1,.06)],'bright',16,False); sheet([(X(.97),a+s*w+q,z+1.2+p) for q,p in((-.06,-.06),(.06,-.06),(.06,.06),(-.06,.06))],'core')
        box((X(.64),a-w-.1,z+1.06),(X(.95),a+w+.1,z+1.3),'steel',.02); box((X(.7),a-.1,z+1.3),(X(.9),a+.1,z+1.4),'alu',.02); lathe((X(.8),a,z+1.4),(X(.8),a,z+1.46),[(0,.05),(1,.05)],'brass',10); box((X(.68),a-.11,z+.93),(X(.92),a+.11,z+1.07),'alu',.03)
    pipe([(X(.98),Y(0)-.1,z+1.38),(X(.94),Y(2),z+1.42),(X(.94),Y(4),z+1.42),(X(.9),Y(5)+.2,z+1.3),(X(1.0),y1+.2,z+1)],.028,'steel',7,5)
    # nose: pulleys, belt, fan, alternator, water pump
    f=y0+.02; box((X(-.34),f-.04,z+.4),(X(.34),f+.12,z+1.34),'alu',.04)
    for x,h,r in((0,.42,.2),(0,1.0,.15),(.55,.72,.1)): lathe((X(x),f-.16,z+h),(X(x),f-.05,z+h),[(0,r*.4),(0,r),(.3,r),(.5,r*.86),(.7,r),(1,r)],'steel',18)
    pipe([(X(-.2),f-.1,z+.42),(X(0),f-.1,z+.23),(X(.2),f-.1,z+.36),(X(.64),f-.1,z+.68),(X(.62),f-.1,z+.8),(X(.1),f-.1,z+1.12),(X(-.13),f-.1,z+1.08)],.022,'rubber',5,6,True)
    lathe((X(.55),f-.02,z+.72),(X(.55),f+.4,z+.72),[(0,.1),(.05,.17),(.9,.17),(1,.1)],'alu',14)
    lathe((X(0),f-.26,z+1),(X(0),f-.16,z+1),[(0,.05),(.1,.09),(1,.09)],'bright',12)
    for i in range(6):
        q=i*math.tau/6; c,s=math.cos(q),math.sin(q); A=lambda r,w,y:(X(c*r-s*w),f+y,z+1+s*r+c*w); sheet([A(.08,-.05,-.18),A(.08,.05,-.24),A(.46,.1,-.25),A(.46,-.09,-.17)],'steel')
    lathe((X(0),y1-.02,z+.6),(X(0),y1+.45,z+.45),[(0,.42),(.3,.4),(1,.26)],'alu',18)
def bay_skyline():
    f,b=-6.95,-3.68
    box((-2.8,b,.42),(2.8,b+.03,2.8),'body',0); box((-2.6,b-.05,1.55),(2.6,b,1.62),'body',.015) # firewall and its rib
    for sx in(-1,1):
        X=lambda x:sx*x
        for y0,y1 in((f,-6.1),(-4.12,b)):
            a=sorted((X(1.42),X(1.45))); box((a[0],y0,.5),(a[1],y1,2.02),'body',0); a=sorted((X(1.42),X(2.82))); box((a[0],y0,2.0),(a[1],y1,2.03),'body',0)
        a=sorted((X(1.2),X(2.75))); box((a[0],f-.02,.75),(a[1],f+.02,2.02),'body',0)
        lathe((X(1.74),-4.78,2.2),(X(1.74),-4.78,2.27),[(0,.3),(.6,.28),(1,.16)],'steel',20)
        for q in range(3): c=q*2.09; rod((X(1.74)+.2*math.cos(c),-4.78+.2*math.sin(c),2.22),(X(1.74)+.2*math.cos(c),-4.78+.2*math.sin(c),2.32),.028,'bright',6)
        pipe([(X(1.74),-4.78,2.3),(X(1.6),-4.4,2.34),(X(1.0),-3.75,2.4)],.045,'steel',10,4)
    rod((-1.74,-4.78,2.31),(1.74,-4.78,2.31),.055,'steel',12)
    # radiator between the lamps
    box((-1.2,f-.1,.8),(1.2,f+.08,.95),'body',.02); box((-1.05,f-.06,.95),(1.05,f+.06,2.1),'core',.01); box((-1.08,f-.08,2.08),(1.08,f+.1,2.3),'cover',.04); lathe((.4,f,2.28),(.4,f,2.38),[(0,.09),(.5,.09),(.55,.12),(1,.12)],'brass',14)
    for i in range(23): x=-1.0+i*.0909; box((x-.008,f+.06,.97),(x+.008,f+.075,2.06),'steel',0)
    engine(-6.35,-4.0,.74)
    pipe([(-.7,f+.1,2.16),(-.6,-6.62,2.2),(-.25,-6.45,2.12),(-.1,-6.2,2.05)],.075,'rubber',10,5); pipe([(.8,f+.08,1.05),(.72,-6.6,1.0),(.5,-6.4,1.1),(.3,-6.3,1.25)],.075,'rubber',10,5)
    # brakes on the driver's side, right-hand drive
    lathe((-1.75,b,2.2),(-1.75,b-.34,2.2),[(0,.27),(.3,.33),(.5,.33),(1,.12)],'cover',22); rod((-1.75,b-.3,2.2),(-1.75,b-.68,2.2),.075,'alu')
    for y in(-.42,-.6): lathe((-1.75,b+y,2.26),(-1.75,b+y,2.46),[(0,.05),(.1,.08),(.8,.08),(.81,.09),(1,.09)],'white',12)
    pipe([(-1.75,b-.66,2.2),(-1.5,b-.6,1.9),(-1.4,b-.08,1.5),(0,b-.07,1.45),(1.3,b-.07,1.5)],.016,'steel',5,5)
    # battery, catch can, washer bottle, coil, loom
    box((1.55,-6.85,2.03),(2.15,-6.25,2.38),'cover',.025); box((1.55,-6.85,2.36),(2.15,-6.25,2.41),'rubber',.015)
    for x,m in((1.68,'red'),(2.02,'blue')): rod((x,-6.4,2.4),(x,-6.4,2.46),.04,'brass',8); pipe([(x,-6.4,2.46),(x-.1,-6.2,2.45),(1.36,-6.0,2.0),(1.38,-5,1.5)],.028,m if m=='red' else 'rubber',6,5)
    lathe((-1.85,-6.55,2.03),(-1.85,-6.55,2.4),[(0,.2),(.92,.2),(.95,.08),(1,.08)],'alu',18); pipe([(-1.7,-6.55,2.3),(-1.3,-6.3,2.35),(-.7,-6.1,2.35),(-.27,-5.9,2.25)],.045,'rubber',8,5)
    box((1.6,-4.1,2.03),(2.0,-3.76,2.36),'white',.05); lathe((1.8,-3.93,2.36),(1.8,-3.93,2.42),[(0,.09),(1,.09)],'blue',12)
    rod((.9,b-.12,2.15),(.9,b-.12,2.5),.075,'steel'); pipe([(.9,b-.12,2.5),(.6,b-.2,2.55),(-.2,-3.9,2.42),(-.5,-4.35,2.26)],.02,'red',6,5)
    pipe([(2.3,b-.05,2.45),(1.2,b-.06,2.55),(-.4,b-.06,2.52),(-2.3,b-.05,2.45)],.04,'rubber',7,5); pipe([(1.41,-6.0,1.95),(1.40,-5.1,1.98),(1.41,-4.2,1.95),(1.3,b-.06,2.4)],.03,'rubber',6,5); box((-.5,b-.1,1.95),(.05,b,2.3),'cover',.02)
def boot_skyline():
    box((-1.5,3.28,.5),(1.5,3.32,2.3),'body',0) # bulkhead behind the seat
    box((-2.3,5.35,.78),(2.3,7.42,.82),'cloth',.01)
    box((-1.0,5.7,.84),(1.0,6.8,1.5),'cover',.05); box((-1.03,5.67,1.44),(1.03,6.83,1.5),'steel',.01) # race fuel cell
    for x in(-.62,.62): box((x-.05,5.64,.84),(x+.05,6.86,1.53),'steel',.012); rod((x,5.62,.86),(x,5.62,1.0),.04,'bright',6)
    lathe((0,6.25,1.5),(0,6.25,1.62),[(0,.24),(.35,.24),(.4,.19),(.8,.19),(1,.15)],'alu',22); box((-.03,6.12,1.62),(.03,6.38,1.67),'red',.008)
    for q in range(8): c=q*.785; rod((.215*math.cos(c),6.25+.215*math.sin(c),1.54),(.215*math.cos(c),6.25+.215*math.sin(c),1.56),.018,'bright',6)
    pipe([(.4,6.0,1.5),(.5,5.9,1.66),(.9,5.6,1.6),(1.3,5.4,1.2),(1.35,4.6,.9),(1.3,3.4,.8)],.035,'steel',7,6); pipe([(-.4,6.0,1.5),(-.5,5.85,1.62),(-.9,5.5,1.5),(-1.3,5.3,1.1),(-1.3,3.4,.8)],.03,'rubber',7,6)
    for y in(5.75,6.15): rod((1.5,y,.98),(1.5,y+.32,.98),.09,'steel',14); box((1.42,y+.1,.82),(1.58,y+.18,1.0),'cover',.01)
    box((-2.15,5.75,.83),(-1.4,6.9,1.25),'cloth',.13); pipe([(-1.95,6.0,1.22),(-1.85,6.1,1.42),(-1.8,6.33,1.46),(-1.85,6.56,1.42),(-1.95,6.66,1.22)],.03,'rubber',6,4) # tool bag
    box((1.35,6.75,.83),(2.15,7.05,1.05),'red',.03); rod((1.45,6.9,1.05),(2.05,6.9,1.12),.05,'steel',10) # jack
    rod((-1.2,7.15,.88),(.4,7.15,.88),.035,'steel',10)
def bake(out,pre,build):
    global now
    keep=[o for o in bpy.data.objects if o.type=='MESH' and o.name.split('_')[0] not in('Bonnet','Boot','WindowBack')]
    for n,f in build: now=n; f()
    O=[]
    for n,_ in build:
        L=[o for k,o in SET if k==n]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=n; O.append(o)
        bpy.ops.object.modifier_add(type='EDGE_SPLIT'); o.modifiers[-1].split_angle=.7; bpy.ops.object.modifier_apply(modifier=o.modifiers[-1].name)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active=O[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
    S.render.engine='CYCLES'; S.cycles.samples=64
    try: pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'
    except Exception as e: print('CPU',e)
    S.world=S.world or bpy.data.worlds.new('w'); S.world.light_settings.distance=.9; R={}
    used={m for o in O for m in o.data.materials}
    for m in used: m.use_nodes=True
    for kind in('AO','C','R','M'):
        im=bpy.data.images.new(kind,1024,1024,float_buffer=True); im.colorspace_settings.name='Non-Color'
        for m in used:
            t=m.node_tree; t.nodes.clear(); i=t.nodes.new('ShaderNodeTexImage'); i.image=im; t.nodes.active=i
            e=t.nodes.new('ShaderNodeEmission'); u=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],u.inputs[0]); c,r,me,di=MAT[m.name.split('.')[0]]
            ge=t.nodes.new('ShaderNodeTexCoord'); no=t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=5; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.7; t.links.new(ge.outputs['Object'],no.inputs['Vector'])
            mx=t.nodes.new('ShaderNodeMapRange'); mx.inputs['From Min'].default_value=.35; mx.inputs['From Max'].default_value=.72; t.links.new(no.outputs[0],mx.inputs['Value'])
            mi=t.nodes.new('ShaderNodeMix'); mi.data_type='RGBA'; t.links.new(mx.outputs[0],mi.inputs['Factor']); d=(.045,.036,.027)
            A,Bc=dict(C=(c,[a*(1-di*.75)+b*di*.75 for a,b in zip(c,d)]),R=((r,)*3,(min(1,r+di*.45),)*3),M=((me,)*3,(me*(1-di*.6),)*3),AO=(c,c))[kind]
            mi.inputs[6].default_value=(*A,1); mi.inputs[7].default_value=(*Bc,1); t.links.new(mi.outputs[2],e.inputs[0])
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active=O[0]
        bpy.ops.object.bake(type='AO' if kind=='AO' else 'EMIT',margin=6); a=np.empty(1024*1024*4,np.float32); im.pixels.foreach_get(a); R[kind]=a.reshape(1024,1024,4)[::-1,:,:3]
    srgb=lambda x:np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055)
    ao=.25+.75*np.clip(R['AO'],0,1)**.9
    def W(n,a):
        im=bpy.data.images.new(n,1024,1024); q=np.ones((1024,1024,4),np.float32); q[...,:3]=np.clip(a,0,1)[::-1]; im.pixels.foreach_set(q.ravel()); im.filepath_raw=out+f'up/{pre}_Bay_{n}.png'; im.file_format='PNG'; im.save()
    W('C',srgb(R['C'])*ao); W('R',R['R']); W('M',R['M'])
    Z={}
    for o in O: s=soup(o); print(o.name,tris(s)); Z|={o.name+k:a for k,a in zip('PNU',s)}
    np.savez(out+'bay.npz',**Z); bpy.ops.wm.save_as_mainfile(filepath=out+'bay.blend')
if __name__=='__main__': bake(H+'/../art/skyline/','sky',[('Bay',bay_skyline),('Tub',boot_skyline)])
