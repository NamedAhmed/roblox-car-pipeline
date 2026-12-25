# Fewer triangles, same look. Used by kit_out.py on every car. The steps and their reasons are in CAR-MAKING.md, "Making it light".
# before(): pictures and triangle count of the car as modelled, then cheaper bevels.  lighten(): hidden faces and tiny round parts.  same(): how different the pictures are.
import bpy,bmesh,math,os,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
def act(L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
def tris(L): [o.data.calc_loop_triangles() for o in L]; return sum(len(o.data.loop_triangles) for o in L)
def pin(m): # keep the normals as plain directions on the mesh. The usual kind is stored relative to neighbours, and goes wrong when a neighbour is deleted
    N=np.empty(len(m.loops)*3,np.float32); m.corner_normals.foreach_get('vector',N); q=m.attributes.get('custom_normal')
    if q: m.attributes.remove(q)
    m.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',N); m.update()
def without(o,keep):
    m=o.data
    if keep.all(): return
    b=bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.faces[i] for i in np.nonzero(~keep)[0].tolist()],context='FACES'); b.to_mesh(m); b.free(); m.update()
def tree(L): # from the drawn triangles, not the faces: a twisted four-sided face has its middle off the surface
    P=[];F=[]
    for o in L: k=len(P); o.data.calc_loop_triangles(); P+=[v.co.copy() for v in o.data.vertices]; F+=[tuple(i+k for i in t.vertices) for t in o.data.loop_triangles]
    return BVHTree.FromPolygons(P,F,all_triangles=True) if F else None
g=math.pi*(3-5**.5); DIRS=[]
for i in range(40):
    z=1-2*(i+.5)/40; r=(1-z*z)**.5
    if z>-.75: DIRS.append(V((math.cos(g*i)*r,math.sin(g*i)*r,z))) # nobody looks straight up from under the road
def seen(o,t): # which faces can be reached from outside, past what can never come off
    m=o.data; X=m.vertices; K=np.zeros(len(m.polygons),bool); m.calc_loop_triangles()
    if not t: K[:]=True; return K
    for f in m.loop_triangles:
        if K[f.polygon_index]: continue
        A=[X[i].co for i in f.vertices]; c=(A[0]+A[1]+A[2])/3; n=(A[1]-A[0]).cross(A[2]-A[0])
        if n.length<1e-12: continue
        n.normalize(); pts=[c]+([c.lerp(q,.8) for q in A] if f.area>2e-4 else [])
        K[f.polygon_index]=any(abs(n.dot(d))>.05 and t.ray_cast(q+n*(3e-4 if n.dot(d)>0 else -3e-4),d)[0] is None for q in pts for d in DIRS)
    return K
def lighten(out): # out: (object, role, part, sheet). Panels only hide themselves, the fixed body hides the fixed body, a wheel hides its own inside
    [pin(q[0].data) for q in out]
    wheel=lambda ro:ro[:3] in('Whe','Mid'); T=tree([o for o,ro,pt,_ in out if not pt and ro!='Glass' and not wheel(ro)]); W={}; cut=0
    for o,ro,*_ in out:
        if wheel(ro): W.setdefault(ro,[]).append(o)
    W={k:tree(L) for k,L in W.items()}
    for o,ro,pt,_ in out:
        if ro=='Glass': continue
        k=seen(o,W[ro] if wheel(ro) else tree([o]) if pt else T); cut+=int((~k).sum()); without(o,k); m=o.data; n=tris([o])
        if pt or not n: continue
        P=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',P); size=float(np.ptp(P.reshape(-1,3),0).max()); want=max(60,int(900*size**.8)) # 5 cm: 80 triangles, 30 cm: 340
        if size<.35 and n>want*1.25:
            keep=o.copy(); keep.data=m.copy(); bpy.context.scene.collection.objects.link(keep); act([o]); d=o.modifiers.new('d','DECIMATE'); d.ratio=max(want/n,.4); bpy.ops.object.modifier_apply(modifier='d')
            q=o.modifiers.new('n','DATA_TRANSFER'); q.object=keep; q.use_loop_data=True; q.data_types_loops={'CUSTOM_NORMAL'}; q.loop_mapping='NEAREST_POLYNOR'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(keep)
    return cut,[q for q in out if len(q[0].data.polygons)]
def clay(name,box): # four shiny grey pictures, for comparing shapes and reflections only
    s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; h=s.display.shading; h.light='MATCAP'; h.studio_light='metal_carpaint.exr'; h.color_type='SINGLE'; h.show_cavity=False; s.display.render_aa='16'; s.render.resolution_x,s.render.resolution_y=900,500; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    cam=bpy.data.objects.get('cmp')
    if not cam: cam=bpy.data.objects.new('cmp',bpy.data.cameras.new('cmp')); s.collection.objects.link(cam)
    s.camera=cam; lo,hi=box; L=(hi-lo).y; c=(lo+hi)/2; A=[]; os.makedirs(R+'/art/_cmp',exist_ok=True)
    for i,(e,z) in enumerate((((.95,-1.35,.35),58),((.9,1.35,.42),58),((2.3,0,.1),74),((.55,-.75,.2),50))):
        cam.location=c+V(e)*L; cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=z; f=f'{R}/art/_cmp/{name}_{i}.png'; s.render.filepath=f; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(f); a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); A.append(a.reshape(im.size[1],im.size[0],4)[...,:3])
    return A
def same(A,B): # of the car's own pixels: percent that changed clearly (over 8%), and the average change in percent
    d=[np.abs(a-b).max(-1) for a,b in zip(A,B)]; m=[np.abs(a-a[-1,0]).max(-1)>.02 for a in A]; n=max(1,sum(int(k.sum()) for k in m)); return 100*sum(int((x>.08)[k].sum()) for x,k in zip(d,m))/n,100*sum(float(x[k].sum()) for x,k in zip(d,m))/n
def before(n):
    for o in bpy.data.objects: o.hide_render=o.hide_render or o.name.startswith('road_')
    show=[o for o in bpy.data.objects if o.type in('MESH','CURVE') and not o.hide_render]; P=[o.matrix_world@V(c) for o in show for c in o.bound_box]; box=(V([min(p[i] for p in P) for i in range(3)]),V([max(p[i] for p in P) for i in range(3)])); old=clay(n+'_before',box); dg=bpy.context.evaluated_depsgraph_get(); was=0
    for o in show: e=o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); was+=len(e.loop_triangles)
    for o in show:
        for q in o.modifiers:
            if q.type=='BEVEL': q.segments=1; q.harden_normals=True # one step with smoothed normals catches the light like two
        if o.type=='CURVE': o.data.bevel_resolution=min(o.data.bevel_resolution,1)
    bpy.context.view_layer.update(); return old,box,was
