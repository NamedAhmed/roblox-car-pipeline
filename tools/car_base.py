# Shared by the car_*.py Blender scripts: load a raw car, turn it front to -Y, middle at x 0, road at z 0, in metres; and take test pictures.
import bpy,sys,os,math,json,numpy as np,mathutils
V=mathutils.Vector; M4=mathutils.Matrix; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; return o
def load(uid,mat): # mat: file units to our frame. Returns {name: object}, transforms applied
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/art/src/{uid}.glb'); new=[o for o in bpy.data.objects if o not in old]; R={}
    for o in [o for o in new if o.type=='MESH']:
        if o.data.users>1: o.data=o.data.copy()
        m=mat@o.matrix_world; o.parent=None; o.matrix_world=M4.Identity(4); o.data.transform(m)
        if m.determinant()<0: o.data.flip_normals()
        while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[-1])
        if o.data.uv_layers: o.data.uv_layers[0].name='UV'
        R[o.name]=o
    for o in new:
        if o.type!='MESH': bpy.data.objects.remove(o)
    return R
def frame(front,mid,ground,scale): # front: axis name the car faces in the file; mid: (across, along) to put at 0; result faces -Y
    a={'-Y':0,'+X':-90,'+Y':180,'-X':90}[front]
    return M4.Scale(scale,4)@M4.Rotation(math.radians(a),4,'Z')@M4.Translation((-mid[0],-mid[1],-ground))
def box(o): p=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',p); p=p.reshape(-1,3); return p.min(0),p.max(0)
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def views(shots,out,size=(960,600),sun=3): # shots: {name: (eye, look, lens)}
    s=bpy.context.scene; s.render.engine='BLENDER_EEVEE'; s.render.resolution_x,s.render.resolution_y=size; s.render.image_settings.file_format='JPEG'
    w=s.world or bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.83,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
    s.view_settings.view_transform='Standard'
    if 'vs' not in bpy.data.objects: l=bpy.data.objects.new('vs',bpy.data.lights.new('vs','SUN')); l.data.energy=sun; l.rotation_euler=(.7,.35,.6); s.collection.objects.link(l); l.data.use_shadow=True
    c=bpy.data.objects.get('vc') or bpy.data.objects.new('vc',bpy.data.cameras.new('vc'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    s.camera=c; c.data.clip_start=.02; F=[]
    for n,(e,l,lens) in shots.items():
        e,l=V(e),V(l); c.location=e; c.rotation_euler=(l-e).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; f=f'{out}{n}.jpg'; s.render.filepath=f; bpy.ops.render.render(write_still=True); F.append(f)
    return F
def sheet(F,out,across=3): # join pictures with Blender's own image reader (it has no PIL)
    A=[]
    for f in F: i=bpy.data.images.load(f); a=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(a); A.append(a.reshape(i.size[1],i.size[0],4)); bpy.data.images.remove(i); os.remove(f)
    h,w=A[0].shape[:2]; r=(len(A)+across-1)//across; o=np.ones((r*h,across*w,4),np.float32)
    for n,a in enumerate(A): y=(r-1-n//across)*h; x=n%across*w; o[y:y+h,x:x+w]=a
    i=bpy.data.images.new('sheet',across*w,r*h); i.pixels.foreach_set(o.ravel()); i.filepath_raw=out; i.file_format='JPEG'; i.save(); print('SHEET',out)
def isles(o): # loose pieces, joined where points touch: [(face numbers, low corner, high corner)]
    d=o.data; n=len(d.vertices); p=np.empty(n*3); d.vertices.foreach_get('co',p); p=p.reshape(-1,3); _,same=np.unique((p*5000).round().astype(np.int64),axis=0,return_inverse=True); par=np.arange(same.max()+1); same=same.ravel()
    e=np.empty(len(d.edges)*2,int); d.edges.foreach_get('vertices',e); e=same[e.reshape(-1,2)]
    while True: # spread the lowest number along edges until nothing changes
        q=par.copy(); m=np.minimum(par[e[:,0]],par[e[:,1]]); np.minimum.at(q,e[:,0],m); np.minimum.at(q,e[:,1],m); q=q[q]
        if (q==par).all(): break
        par=q
    f=par[same[np.array([d.loops[q.loop_start].vertex_index for q in d.polygons])]]; v=par[same]; out=[]
    for k in np.unique(f): a=p[v==k]; out.append((np.nonzero(f==k)[0],a.min(0),a.max(0)))
    return sorted(out,key=lambda i:-len(i[0]))
