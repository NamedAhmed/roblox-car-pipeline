"""sh tools/bl.sh tools/yard_mesh.py   bare trees, lawn patches, slab driveway -> art/yard/*.glb, and the woods picture for far trees and the sky"""
import bpy,bmesh,numpy as np,math,json,os,sys
from mathutils import Vector as V
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); O=H+'/art/yard/'; U=H+'/art/skyline/up/yard_'; M=3.57; J={}
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context.scene.collection
def mat(n,alpha=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(U+n+'_C.png'); t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9
    if alpha: t.links.new(i.outputs[1],b.inputs['Alpha'])
    return m
BARK,TWIG,PLAIN=mat('bark'),mat('twig',True),None
def make(n,vs,fs,uv,m=None,smooth=True,nor=None):
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array(uv,np.float32).ravel())
    if m: me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[smooth]*len(fs))
    if nor is not None: me.normals_split_custom_set_from_vertices(nor)
    me.update(); o=bpy.data.objects.new(n,me); C.objects.link(o); return o
def tube(B,pts,rad,sides,tile=5):
    vs,fs,uv=B; base=len(vs); d0=None; run=0
    for i,p in enumerate(pts):
        d=((pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)])).normalized(); a=d.cross(V((.3,.9,.1))).normalized(); b=d.cross(a)
        for k in range(sides): t=k/sides*2*math.pi; vs.append(p+(a*math.cos(t)+b*math.sin(t))*rad[i])
    for i in range(len(pts)-1):
        L=(pts[i+1]-pts[i]).length; w=max(1,round(rad[0]*6.28/tile*1.5))
        for k in range(sides):
            q=(k+1)%sides; f=(base+i*sides+k,base+i*sides+q,base+(i+1)*sides+q,base+(i+1)*sides+k); fs.append(f); u0,u1=k/sides*w,(k+1)/sides*w; uv+=[(u0,run/tile),(u1,run/tile),(u1,(run+L)/tile),(u0,(run+L)/tile)]
        run+=L
def path(rng,p,d,L,n,wob,lift):
    o=[p.copy()]
    for i in range(n): d=(d+V(rng.normal(0,wob,3))+V((0,0,lift))).normalized(); p=p+d*(L/n); o.append(p.copy())
    return o,d
def tree(n,seed,h,r,low=.35,prim=15,sub=5):
    rng=np.random.default_rng(seed); B=([],[],[]); T=([],[],[]); h*=M; r*=M
    def card(p,d,s):
        x=d.cross(V(rng.normal(0,1,3))).normalized(); q=int(rng.integers(4)); u0,v0=q%2*.5,q//2*.5; b=len(T[0]); s2=s*.5
        T[0].extend([p-x*s2,p+x*s2,p+x*s2+d*s,p-x*s2+d*s]); T[1].append((b,b+1,b+2,b+3)); T[2].extend([(u0+.005,v0+.005),(u0+.495,v0+.005),(u0+.495,v0+.495),(u0+.005,v0+.495)])
    tr,_=path(rng,V((0,0,-1.2)),V((rng.normal(0,.03),rng.normal(0,.03),1)).normalized(),h,13,.035,.05); N=len(tr)-1
    tube(B,tr,[r*(1.35 if i==0 else (1-i/N)**.8*.94+.06) for i in range(N+1)],8)
    ang=rng.random()*6.28
    for k in range(prim):
        t=low+(1-low)*((k+.5)/prim)**.9; ang+=2.4+rng.normal(0,.35); i=min(N-1,int(t*N)); p=tr[i].lerp(tr[i+1],t*N-i); e=rng.uniform(.5,1.0)+.25*t; d=V((math.cos(ang)*math.cos(e),math.sin(ang)*math.cos(e),math.sin(e)))
        L=(1-t)*h*.36*rng.uniform(.7,1.25)+1.9*M*.8; br=r*(1-t)**.8*.42+.035; pts,dd=path(rng,p,d,L,5,.11,.09); tube(B,pts,[br*(1-.85*j/5) for j in range(6)],5)
        card(pts[-1]-dd*.6,dd,rng.uniform(1.9,2.6)*M)
        for s in range(sub):
            u=.3+.68*(s+rng.random()*.8)/sub; j=min(4,int(u*5)); q=pts[j].lerp(pts[j+1],u*5-j); f=(pts[j+1]-pts[j]).normalized(); sd=(f+f.cross(V(rng.normal(0,1,3))).normalized()*rng.uniform(.6,1.1)+V((0,0,.2))).normalized(); l2=L*rng.uniform(.22,.42)*(1.1-u*.4)+.5*M
            p2,d2=path(rng,q,sd,l2,3,.13,.08); tube(B,p2,[br*.42*(1-.8*a/3)+.012 for a in range(4)],3); card(p2[1],(p2[2]-p2[1]).normalized(),rng.uniform(1.5,2.3)*M); card(p2[-1]-d2*.3,d2,rng.uniform(1.4,2.2)*M)
    a=make(n+'_bark',*B,BARK); b=make(n+'_twig',*T,TWIG,False)
    return a,b
TREES=[('t1',11,23,.21,.34,15,5),('t2',12,26,.27,.38,17,5),('t3',13,19,.15,.34,13,4),('t4',14,24,.18,.4,14,5),('t5',15,15,.10,.26,12,4),('t6',16,28,.33,.38,18,5)]
K={}
for t in TREES: K[t[0]]=tree(*t)
for t in range(2): # understorey: a clump of thin stems
    rng=np.random.default_rng(40+t); B=([],[],[]); T=([],[],[])
    for s in range(9):
        p=V((rng.normal(0,2.2),rng.normal(0,2.2),-.3)); pts,d=path(rng,p,V((rng.normal(0,.35),rng.normal(0,.35),1)).normalized(),rng.uniform(1.6,3.6)*M,4,.1,.05); tube(B,pts,[.09*(1-.8*j/4)+.012 for j in range(5)],3)
        for j in(1,2,3,4):
            q=int(rng.integers(4)); x=V((rng.normal(),rng.normal(),0)).normalized(); s1=rng.uniform(1.2,2)*M; u0,v0=q%2*.5,q//2*.5; b=len(T[0]); e=(d+V(rng.normal(0,.5,3))).normalized(); T[0].extend([pts[j]-x*s1/2,pts[j]+x*s1/2,pts[j]+x*s1/2+e*s1,pts[j]-x*s1/2+e*s1]); T[1].append((b,b+1,b+2,b+3)); T[2].extend([(u0+.005,v0+.005),(u0+.495,v0+.005),(u0+.495,v0+.495),(u0+.005,v0+.495)])
    K[f'b{t+1}']=(make(f'b{t+1}_bark',*B,BARK),make(f'b{t+1}_twig',*T,TWIG,False))
def note(o):
    a=np.array([v.co for v in o.data.vertices]); lo,hi=a.min(0),a.max(0); J[o.name]=dict(c=((lo+hi)/2).round(4).tolist(),s=(hi-lo).round(4).tolist(),tris=sum(len(p.vertices)-2 for p in o.data.polygons))
def export(name,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True); note(o)
    bpy.ops.export_scene.gltf(filepath=O+name+'.glb',use_selection=True,export_materials='NONE',export_yup=True,export_apply=False)
export('trees',[o for p in K.values() for o in p])
# lawn patch: 10 studs square, every blade one bent leaf of 2 triangles, normals up so it shades like turf and not like spikes
G=[]
for t in range(2):
    rng=np.random.default_rng(70+t); vs,fs,uv,nr=[],[],[],[]; n=5600
    for i in range(n):
        x,y=rng.uniform(-5,5,2); a=rng.random()*6.28; h=rng.uniform(.12,.25)*(1.25 if rng.random()<.06 else 1); w=rng.uniform(.009,.016); dx,dy=math.cos(a),math.sin(a); l=rng.uniform(.02,.16); c=int(rng.choice(6,p=[.24,.22,.2,.12,.18,.04])); u=(c+.5)/8; b=len(vs); la=a+rng.uniform(.6,2.5); lx,ly=math.cos(la)*l,math.sin(la)*l
        vs+=[V((x-dx*w,y-dy*w,-.02)),V((x+dx*w,y+dy*w,-.02)),V((x+lx,y+ly,h))]; fs.append((b,b+1,b+2)); uv+=[(u,.04),(u,.04),(u,.97)]; nr+=[(lx*.8,ly*.8,1)]*3
    for i in range(3): # a few dead leaves
        x,y=rng.uniform(-4.5,4.5,2); a=rng.random()*6.28; s=rng.uniform(.14,.22); c=6+i%2; b=len(vs); X,Y=V((math.cos(a),math.sin(a),.25))*s,V((-math.sin(a),math.cos(a),.1))*s*.55; p=V((x,y,.24)); vs+=[p-X,p-Y+V((0,0,.06)),p+X,p+Y+V((0,0,.08))]; fs.append((b,b+1,b+2,b+3)); uv+=[((c+.5)/8,.9)]*4; nr+=[(0,0,1)]*4
    nr=[tuple(V(q).normalized()) for q in nr]; G.append(make(f'lawn{t+1}',vs,fs,uv,None,True,nr))
export('lawn',G)
# driveway. authored so Roblox X = -x and Z = y
P=[(0,336),(0,372),(0,410),(-10,448),(-38,484),(-82,506),(-132,512)]; W=11; pts=[]
for i in range(len(P)-1):
    a,b,c,d=[np.array(P[min(max(j,0),len(P)-1)],float) for j in(i-1,i,i+1,i+2)]
    for k in range(40): t=k/40; pts.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
pts.append(np.array(P[-1],float)); pts=np.array(pts); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
def at(q): p=np.array([np.interp(q,s,pts[:,0]),np.interp(q,s,pts[:,1])]); e=np.array([np.interp(q+.5,s,pts[:,0]),np.interp(q+.5,s,pts[:,1])])-np.array([np.interp(q-.5,s,pts[:,0]),np.interp(q-.5,s,pts[:,1])]); e/=np.linalg.norm(e); return p,np.array([e[1],-e[0]])
vs,fs,uv=[],[],[]; q=0; slab=16.; n=0; TOP,GAP,LOW=.10,.045,.02; rng=np.random.default_rng(5); solids=[]
while q<s[-1]-6:
    e=min(q+slab,s[-1]); 
    for side in(0,1):
        lo,hi=(-W,0) if side==0 else (0,W); ou=rng.uniform(0,9,2); rows=[]
        for k,(z,dz) in enumerate([(q+GAP,-1)]+[(q+GAP+.03,0)]+[(q+(e-q)*j/4,0) for j in(1,2,3)]+[(e-GAP-.03,0),(e-GAP,-1)]):
            p,r=at(z); row=[]
            for off,dn in((lo+GAP,-1),(lo+GAP+.03,0),(hi-GAP-.03,0),(hi-GAP,-1)):
                w=p+r*off; h=LOW if (dz or dn) else TOP; row.append(len(vs)); vs.append(V((-w[0],w[1],h))); 
            rows.append(row)
        for a,b in zip(rows,rows[1:]):
            for j in range(3): f=(a[j],b[j],b[j+1],a[j+1]); fs.append(f); uv+=[((vs[i].x+ou[0])/7,(vs[i].y+ou[1])/13) for i in f]
    p,r=at((q+e)/2); solids.append([float(p[0]),float(p[1]),float(math.atan2(r[1],r[0])),float(e-q)]); q=e
D=make('driveway',vs,fs,uv,None,False); bm=bmesh.new(); bm.from_mesh(D.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); up=sum(f.normal.z for f in bm.faces)
if up<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
bm.to_mesh(D.data); bm.free(); export('driveway',[D]); J['solids']=solids; J['path']=pts[::4].round(2).tolist(); json.dump(J,open(O+'parts.json','w'))
for k,v in J.items():
    if isinstance(v,dict): print(k,v['s'],v['tris'])
if '--quick' in sys.argv: sys.exit()
# woods picture: 2 to 1, wraps left to right
bpy.data.objects.remove(D)
for o in G: bpy.data.objects.remove(o)
rng=np.random.default_rng(3); WID=60*M
for p in K.values():
    for o in p: o.hide_render=True
for i in range(95):
    k=str(rng.choice(['t1','t2','t3','t4','t5','t6','b1','b2'],p=[.2,.17,.15,.18,.1,.06,.07,.07])); x=rng.uniform(-.5,.5)*WID; y=rng.uniform(0,1)**1.0*45*M; z=rng.random()*6.28; g=rng.uniform(.75,1.1)
    for wrap in(-1,0,1):
        for o in K[k]:
            c=bpy.data.objects.new('w',o.data); C.objects.link(c); c.location=(x+wrap*WID,y,0); c.rotation_euler=(0,0,z); c.scale=(g,)*3
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=24; S.cycles.use_denoising=False; S.cycles.transparent_max_bounces=48
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; S.cycles.device='GPU'
except Exception as e: print('cpu',e)
S.render.film_transparent=True; S.render.resolution_x,S.render.resolution_y=4096,2048; S.view_settings.view_transform='Standard'; S.render.image_settings.color_mode='RGBA'
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.72,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); C.objects.link(sun); sun.data.energy=2.6; sun.data.color=(1,.95,.86); sun.rotation_euler=(math.radians(48),0,math.radians(38))
# depth haze, so far trunks go paler
S.view_layers[0].use_pass_mist=True; S.world.mist_settings.start=20; S.world.mist_settings.depth=60*M
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); C.objects.link(cam); cam.data.type='ORTHO'; cam.data.ortho_scale=WID; cam.location=(0,-20,15*M-1); cam.rotation_euler=(math.pi/2,0,0); cam.data.clip_end=2000; S.camera=cam
S.render.filepath=O+'woods.png'; bpy.ops.render.render(write_still=True)
