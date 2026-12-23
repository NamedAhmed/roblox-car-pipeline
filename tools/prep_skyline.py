# sh tools/bl.sh tools/prep_skyline.py   raw model in, Roblox-ready GLB + textures + parts.json out (art/skyline/)
import bpy,bmesh,json,os,math,numpy as np,mathutils
from mathutils.bvhtree import BVHTree
V=mathutils.Vector; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/art/'; O=R+'skyline/'; os.makedirs(O+'tex',exist_ok=True)
S=3.57; K=.01624*S               # file units -> studs. Wheelbase 158.25 units = 2.57 m
CX,YF,YR,GZ=1.15,-88.3,69.95,-5.2 # middle, axles, ground, in file units
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R+'src/b00cb.glb')
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
src=[o for o in bpy.data.objects if o.type=='MESH']; G={}
for o in src:
    while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    o.data.uv_layers[0].name='UV'; G.setdefault(o.material_slots[0].material.name,[]).append(o)
    M=mathutils.Matrix.Scale(K,4)@mathutils.Matrix.Translation((-CX,0,-GZ))@o.matrix_world; o.parent=None; o.data.transform(M); o.matrix_world=mathutils.Matrix.Identity(4)
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
for m in bpy.data.materials: m.use_backface_culling=False
for n,L in G.items():
    act(L[0]); [o.select_set(True) for o in L]
    if len(L)>1: bpy.ops.object.join()
    G[n]=bpy.context.view_layer.objects.active; G[n].name=n
P={} # final parts
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def isles(o): # face index -> loose part number, and each part's box
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces) if False else None
    vm={}
    for v in bm.verts: vm.setdefault((round(v.co.x,4),round(v.co.y,4),round(v.co.z,4)),[]).append(v.index)
    par=list(range(len(bm.verts)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for l in vm.values():
        for b in l[1:]: par[f(b)]=f(l[0])
    for e in bm.edges: par[f(e.verts[0].index)]=f(e.verts[1].index)
    F={}
    for q in bm.faces: F.setdefault(f(q.verts[0].index),[]).append(q.index)
    out=[]
    for l in F.values():
        c=np.array([v.co[:] for i in l for v in (bm.faces.ensure_lookup_table() or bm.faces[i]).verts]); out.append((l,c.min(0),c.max(0)))
    bm.free(); return out
def take(o,faces,name): # move faces into their own object
    if not faces: return None
    act(o); d=o.data; bpy.context.tool_settings.mesh_select_mode=(False,False,True)
    s=np.zeros(len(d.polygons),bool); s[faces]=True; vs=np.zeros(len(d.vertices),bool); vs[[v for i in faces for v in d.polygons[i].vertices]]=True
    d.vertices.foreach_set('select',vs); d.edges.foreach_set('select',np.zeros(len(d.edges),bool)); d.polygons.foreach_set('select',s); d.update()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    n=[x for x in bpy.context.selected_objects if x is not o][0]; n.name=name; return n
def thin(o,n):
    t=tris(o)
    if t>n:
        act(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=n/t; d.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
    return o
def halves(o,axis,at,names):
    c=np.empty(len(o.data.polygons)*3); o.data.polygons.foreach_get('center',c); c=c.reshape(-1,3)[:,axis]
    at=float(np.median(c)) if at is None else at
    b=take(o,np.nonzero(c>at)[0].tolist(),names[1]); o.name=names[0]; return o,b
AF,AR=YF*K,YR*K; RAD=18.35*K
# glass first, while the full detail frame is there: rays from the cabin find the edge of every opening
bm=bmesh.new(); [bm.from_mesh(G[n].data) for n in('Body','Body_Inside','Doors')]; T=BVHTree.FromBMesh(bm); bm.free()
U=lambda x,y,z: V(((x-CX)*K,y*K,(z-GZ)*K))
def curve(eye,dirs,lo,hi): # for each heading: the hit just below and just above the gap
    A,B=[],[]
    for d in dirs:
        prev=None; g=None; a=b=None
        for k in range(241):
            e=lo+(hi-lo)*k/240; r=V((d[0]*math.cos(e),d[1]*math.cos(e),math.sin(e))); h=T.ray_cast(eye,r,9)
            if h[0] is None and g is None and prev is not None: a=prev; g=True
            if h[0] is not None and g and k>8: b=h[0]; break
            prev=h[0]
        if a is not None and b is not None: A.append(a); B.append(b)
    return A,B
def pane(name,A,B,out,push):
    n=8; W=len(A); vs=[]; fs=[]
    for i in range(W):
        for j in range(n+1):
            t=-.03+1.06*j/n; p=A[i].lerp(B[i],t); p=p+out*(push*4*max(0,t)*(1-min(1,t))) if 0<t<1 else p
            vs.append(p-out*.02)
    for i in range(W-1):
        for j in range(n): a=i*(n+1)+j; fs.append((a,a+1,a+n+2,a+n+1))
    m=bpy.data.meshes.new(name); m.from_pydata([v[:] for v in vs],[],fs); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); m.uv_layers.new(name='UV')
    for f in m.polygons: f.use_smooth=True
    print('GLASS',name,W,'columns',[round(x,2) for x in o.dimensions]); return o
def fan(ax,wide,n): return [(math.sin(a),math.cos(a)*ax) for a in np.linspace(-wide,wide,n)]
# windscreen: the top edge comes from rays swept down from the roof, the bottom edge is the measured base of the screen (rays there run on over the bonnet)
eye=U(CX,-2,52); A,B=[],[]
for u in np.linspace(-1,1,41):
    b=None; q=V((1.5*u,eye.y,eye.z))
    for k in range(400):
        e=1.2-1.4*k/400; h=T.ray_cast(q,V((0,-math.cos(e),math.sin(e))),9)[0]
        if h is None and b is not None: break
        b=h or b
    A.append(V((2.32*u,-2.86-.36*(1-u*u)+.12*u**8,2.97))); B.append(V((2.0*u,b.y+.1*u**6,b.z-.05*u**6)))
print('SCREEN top',[tuple(round(q,2) for q in b) for b in B[::8]]); P['Glass__front']=pane('Glass__front',A,B,V((0,-.75,.65)).normalized(),.03)
A,B=curve(U(CX,30,54),fan(1,.75,33),-.5,1.2); P['Glass__rear']=pane('Glass__rear',A,B,V((0,.75,.65)).normalized(),.03)
for sx,nm in((-1,'Glass__right'),(1,'Glass__left')): # straight sideways rays, one column per slice of the car's length
    A,B=[],[]
    for y in np.linspace(-44,78,62):
        a=b=None; prev=None
        for z in np.linspace(38,70,220):
            h=T.ray_cast(U(CX,y,z),V((sx,0,0)),6)[0]
            if h is None and a is None and prev is not None: a=prev
            if h is not None and a is not None: b=h; break
            prev=h
        if a is not None and b is not None and (b-a).length>.12: A.append(a); B.append(b)
    P[nm]=pane(nm,A,B,V((sx,0,0)),.05)
# wheels: one per corner, and check each axle is truly straight, or they wobble when they roll
w=G['Wheels']; I=isles(w); hub={}
corner={'FR':[], 'FL':[], 'RR':[], 'RL':[]}
for f,lo,hi in I:
    c=(lo+hi)/2; corner[('F' if c[1]<(AF+AR)/2 else 'R')+('R' if c[0]<0 else 'L')]+=f
base=w
off=0
C=np.empty(len(w.data.polygons)*3); w.data.polygons.foreach_get('center',C)
for id in('FR','FL','RR'):
    lo=np.empty(len(base.data.polygons)*3); base.data.polygons.foreach_get('center',lo); lo=lo.reshape(-1,3); y0=(AF+AR)/2
    P['Wheel_'+id+'__Wheels']=take(base,np.nonzero(((lo[:,1]<y0)==(id[0]=='F'))&((lo[:,0]<0)==(id[1]=='R')))[0].tolist(),'Wheel_'+id)
P['Wheel_RL__Wheels']=base
for id in corner:
    o=P['Wheel_'+id+'__Wheels']; p=np.array([v.co[:] for v in o.data.vertices]); lo,hi=p.min(0),p.max(0); q=p-(lo+hi)/2
    e,v=np.linalg.eigh(np.cov(q.T)); a=v[:,0]; a=a*np.sign(a[0]); print('WHEEL',id,'lo',lo.round(2),'hi',hi.round(2),'axle',a.round(4),'round',round(hi[1]-lo[1],3),round(hi[2]-lo[2],3),'tris',tris(o)); assert abs(a[0])>.9995
    thin(o,11000)
# lamps out of the trim part, so they can light up
o=G['Parts']; tex=bpy.data.images.load(R+'skyline/raw/Parts_C.png'); px=np.empty(tex.size[0]*tex.size[1]*4,np.float32); tex.pixels.foreach_get(px); px=px.reshape(tex.size[1],tex.size[0],4); uv=np.empty(len(o.data.loops)*2); o.data.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
tail,head=[],[]
for q in o.data.polygons:
    y=q.center.y/K
    if y>122 or y<-118:
        a=uv[list(q.loop_indices)].mean(0)%1; c=px[int(a[1]*1023),int(a[0]*1023)]
        if y>122 and c[0]>.25 and c[1]<.12 and c[2]<.12 and 23<q.center.z/K+GZ<40: tail.append(q.index)
        elif y<-118 and c[:3].min()>.6 and 22<q.center.z/K+GZ<36 and abs(q.center.x/K)>20 and q.normal.y<-.6: head.append(q.index)
t2=len(tail); print('LAMPS tail',t2,'head',len(head))
T1=take(o,tail+head,'Lamps'); a,b=halves(T1,1,0,('Head','Tail')); P['Head__Parts'],P['Tail__Parts']=a,b
thin(o,30000); a,b=halves(o,1,0,('Trim1','Trim2')); P['Trim1__Parts'],P['Trim2__Parts']=a,b
a,b=halves(G['Body'],1,0,('Paint1','Paint2')); P['Paint1__Body'],P['Paint2__Body']=a,b
o=G['Bumper']; tex=bpy.data.images.load(R+'skyline/raw/Bumper_C.png'); w_,h_=tex.size; px=np.empty(w_*h_*4,np.float32); tex.pixels.foreach_get(px); px=px.reshape(h_,w_,4); uv=np.empty(len(o.data.loops)*2); o.data.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
ch=[]
for q in o.data.polygons:
    a=uv[list(q.loop_indices)].mean(0)%1; c=px[int(a[1]*(h_-1)),int(a[0]*(w_-1))]
    if c[0]-c[1]<.3: ch.append(q.index)
P['Chrome__Bumper']=take(o,ch,'Chrome'); P['Paint3__Bumper']=o; print('CHROME',len(ch),'of',len(o.data.polygons)+len(ch))
q=G['Body_Inside']; c=V((0,.9,2.4)); q.data.transform(mathutils.Matrix.Translation(c)@mathutils.Matrix.Diagonal((.982,.994,.98,1))@mathutils.Matrix.Translation(-c)) # keep the headlining clear of the roof skin
a,b=halves(thin(G['Dash'],38000),0,None,('Dash1','Dash2')); P['In1__Dash'],P['In2__Dash']=a,b
a,b=halves(thin(G['Interior_Parts'],38000),1,None,('IP1','IP2')); P['In3__Interior_Parts'],P['In4__Interior_Parts']=a,b
for n,k,t in(('Doors','In5',19000),('Rear_Seat','In6',12000),('Seats','In7',19000),('Floor_Fire','In8',14000),('Steering_Wheels','Steer',12000),('Roll_Cage','In9',4100),('Body_Inside','In10',19000),('material','In11',9000),('Coilover','Under',6000)): P[k+'__'+n]=thin(G[n],t)
if tris(P['In10__Body_Inside'])>19500: thin(P['In10__Body_Inside'],19000)
# contact shadows: bake how hidden every spot is, straight into the colour maps
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.world=sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance=1.1
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; sc.cycles.device='GPU'
except Exception as e: print('CPU bake',e)
for g in P.values():
    if g.name.startswith('Glass'): g.hide_render=True
mats={}
for k,o in P.items(): mats.setdefault(k.split('__')[1],[]).append(o)
for n,L in mats.items():
    if L[0].name.startswith('Glass'): continue
    m=bpy.data.materials.new('bake_'+n); m.use_nodes=True; im=bpy.data.images.new('ao_'+n,1024,1024); t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t
    for o in L: o.data.materials.clear(); o.data.materials.append(m)
    act(L[0]); [o.select_set(True) for o in L]; bpy.ops.object.bake(type='AO',margin=12)
    im.filepath_raw=O+f'tex/ao_{n}.png'; im.file_format='PNG'; im.save()
J={}
for k,o in P.items():
    act(o); tr=o.modifiers.new('t','TRIANGULATE'); tr.keep_custom_normals=True; bpy.ops.object.modifier_apply(modifier='t')
    used=sorted({v for f in o.data.polygons for v in f.vertices}); p=np.array([o.data.vertices[i].co[:] for i in used]); lo,hi=p.min(0),p.max(0); c=(lo+hi)/2; o.data.transform(mathutils.Matrix.Translation((-c).tolist())); o.location=c.tolist(); o.name=k; o.data.name=k
    J[k]=dict(c=c.round(4).tolist(),s=(hi-lo).round(4).tolist(),t=tris(o)); assert J[k]['t']<20000,(k,J[k])
json.dump(dict(parts=J,front=-AF,rear=-AR,r=RAD),open(O+'parts.json','w'),indent=0)
bpy.ops.wm.save_as_mainfile(filepath=O+'skyline.blend')
for k,o in P.items(): o.data.materials.clear()
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=O+'skyline.glb',export_format='GLB',use_selection=True,export_apply=True,export_materials='NONE',export_animations=False,export_yup=True,export_tangents=False)
print('DONE',sum(v['t'] for v in J.values()),'tris in',len(J),'parts',{k:v['t'] for k,v in J.items()})
