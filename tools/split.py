"""Shared by split_*.py (runs inside Blender): cuts a finished car into parts that can open, without touching its normals or texture coordinates.
A 'soup' is (P,N,U): for every triangle its three corners, normals and texture spots. Blender axes: front is -Y, the car's left is +X."""
import bpy,json,math,mathutils,numpy as np
V=mathutils.Vector
def soup(o):
    d=o.data; d.calc_loop_triangles(); n=len(d.loop_triangles); T=np.empty(n*3,int); d.loop_triangles.foreach_get('loops',T)
    vi=np.empty(len(d.loops),int); d.loops.foreach_get('vertex_index',vi); co=np.empty(len(d.vertices)*3); d.vertices.foreach_get('co',co)
    no=np.empty(len(d.loops)*3); d.corner_normals.foreach_get('vector',no); uv=np.zeros(len(d.loops)*2)
    if d.uv_layers: d.uv_layers[0].data.foreach_get('uv',uv)
    M=np.array(o.matrix_world); P=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; N=no.reshape(-1,3)@np.linalg.inv(M[:3,:3])
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    return P[vi[T]].reshape(n,3,3),N[T].reshape(n,3,3),uv.reshape(-1,2)[T].reshape(n,3,2)
def pick(s,m): return tuple(a[m] for a in s)
def join(*L): L=[s for s in L if s is not None and len(s[0])]; return tuple(np.concatenate([s[i] for s in L]) for i in range(3)) if L else None
def ids(P,nd=4): _,i=np.unique(np.round(P.reshape(-1,3),nd),axis=0,return_inverse=True); return i.reshape(-1,3)
def isles(s,wall=None): # loose piece number of every triangle. wall: corner mask, an edge with both ends in it does not connect
    I=ids(s[0]); par=list(range(I.max()+1 if wall is None else len(I)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    if wall is None:
        for a,b,c in I.tolist(): x=f(a); par[f(b)]=x; par[f(c)]=x
        r=[f(a) for a in I[:,0].tolist()]
    else:
        E={}
        for t,(q,w) in enumerate(zip(I.tolist(),wall.tolist())):
            for k in range(3):
                j=(k+1)%3
                if w[k] and w[j]: continue
                e=(min(q[k],q[j]),max(q[k],q[j])); 
                if e in E: par[f(t)]=f(E[e])
                else: E[e]=t
        r=[f(t) for t in range(len(I))]
    return np.unique(r,return_inverse=True)[1]
def boxes(s,g): # lowest and highest corner of the piece each triangle is in
    n=g.max()+1; lo=np.full((n,3),1e9); hi=-lo; q=np.repeat(g,3); p=s[0].reshape(-1,3); np.minimum.at(lo,q,p); np.maximum.at(hi,q,p); return lo[g],hi[g]
def cut(s,p,n): # slice by a plane: (side the normal points to, other side)
    p,n=np.array(p,float),np.array(n,float); D=(s[0]-p)@n; A,B=[],[]
    for t in range(len(D)):
        d=D[t]; 
        if (d>=0).all() or (d<=0).all(): (A if d.sum()>0 else B).append([a[t] for a in s]); continue
        for side,out in((1,A),(-1,B)):
            poly=[]
            for i in range(3):
                j=(i+1)%3; c=[a[t][i] for a in s]
                if d[i]*side>=0: poly.append(c)
                if d[i]*d[j]<0: k=d[i]/(d[i]-d[j]); poly.append([a[t][i]*(1-k)+a[t][j]*k for a in s])
            for i in range(1,len(poly)-1): out.append([np.array([poly[0][m],poly[i][m],poly[i+1][m]]) for m in range(3)])
    mk=lambda L: tuple(np.array([x[m] for x in L]) for m in range(3)) if L else None
    return mk(A),mk(B)
def faces(P,flip=False): # flat shaded soup from bare triangles
    P=np.asarray(P,float).reshape(-1,3,3); P=P[:,::-1] if flip else P
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); l=np.linalg.norm(n,axis=1); k=l>1e-9; P,n=P[k],n[k]/l[k][:,None]
    return P,np.repeat(n[:,None],3,1),np.zeros((len(P),3,2))
def rim(s,where): # open edges of a shell, as corner pairs in the triangle's own order. where(a,b)->mask picks which
    I=ids(s[0]); a=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); p=np.concatenate([s[0][:,[0,1]],s[0][:,[1,2]],s[0][:,[2,0]]])
    k=np.sort(a,1); _,i,c=np.unique(k,axis=0,return_index=True,return_counts=True); p=p[i[c==1]]; return p[where(p[:,0],p[:,1])]
def fold(edges,move,face,steps=1): # sheet metal folded off open edges. move(points)->new points, face: a point the metal should look at
    L=[]; a,b=edges[:,0],edges[:,1]
    a2,b2=move(a),move(b); T=np.concatenate([np.stack([a,b,b2],1),np.stack([a,b2,a2],1)]); f=faces(T); c=f[0].mean(1); d=(((np.array(face)-c) if not callable(face) else face(c))*f[1][:,0]).sum(1)<0
    P,N,U=f; P=P.copy(); N=N.copy(); P[d]=P[d][:,::-1]; N[d]*=-1; return P,N,U
def back(s,t): # the inside face of a panel: the same skin, a little further in, turned around
    P,N,U=s; return (P-N*t)[:,::-1],-N[:,::-1],U[:,::-1]
def tris(s): return len(s[0])
def mesh(name,s,mat=None):
    P,N,U=s; I=ids(P); f=np.unique(np.sort(I,1),axis=0,return_index=True)[1]; twin=np.ones(len(I),bool); twin[f]=False # two faces on the same three points: give the second its own
    I=np.where(twin[:,None],I.max()+1+np.arange(I.size).reshape(I.shape),I); _,I=np.unique(I,return_inverse=True); I=I.reshape(-1,3); vs=np.zeros((I.max()+1,3)); vs[I.ravel()]=P.reshape(-1,3)
    ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,2]!=I[:,0]); k=np.nonzero(ok)[0]
    d=bpy.data.meshes.new(name); d.vertices.add(len(vs)); d.vertices.foreach_set('co',vs.ravel()); d.loops.add(len(k)*3); d.loops.foreach_set('vertex_index',I[k].ravel()); d.polygons.add(len(k)); d.polygons.foreach_set('loop_start',np.arange(len(k))*3); d.polygons.foreach_set('use_smooth',np.ones(len(k),bool))
    uv=d.uv_layers.new(name='UV'); uv.data.foreach_set('uv',U[k].ravel()); d.update(calc_edges=True); d.normals_split_custom_set(N[k].reshape(-1,3).tolist())
    o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o)
    if mat: d.materials.append(mat)
    return o
def halve(s): # over Roblox's limit: two equal halves along the longest side
    c=s[0].mean(1); a=np.ptp(c,0).argmax(); m=c[:,a]>np.median(c[:,a]); return [pick(s,~m),pick(s,m)]
def save(G,src,out,name,extra=None):
    """G: {(part, role, look): soup}. src: {look: middle of the mesh in the old body whose surface it wears}. Writes <name>_parts.glb/.json/.blend"""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    J={}; L=[]
    for (part,role,look),s in G.items():
        if s is None or not len(s[0]): continue
        for i,h in enumerate([s] if tris(s)<19900 else halve(s) if tris(s)<39000 else [q for x in halve(s) for q in halve(x)]):
            n=f'{part or "Body"}_{role}_{look}{i or ""}'.replace('__','_'); p=h[0].reshape(-1,3); lo,hi=p.min(0),p.max(0); c=(lo+hi)/2
            o=mesh(n,(h[0]-c,h[1],h[2])); o.location=c.tolist(); L.append(o); assert tris(h)<20000,(n,tris(h))
            J[n]=dict(part=part,role=role,look=look,at=src.get(look),c=c.round(4).tolist(),s=(hi-lo).round(4).tolist(),t=tris(h))
    json.dump(dict(parts=J,**(extra or {})),open(out+name+'_parts.json','w'),indent=0)
    bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=out+name+'_parts.blend')
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]
    bpy.ops.export_scene.gltf(filepath=out+name+'_parts.glb',export_format='GLB',use_selection=True,export_apply=True,export_materials='NONE',export_animations=False,export_yup=True,export_tangents=False)
    print('DONE',sum(v['t'] for v in J.values()),'triangles in',len(J),'meshes')
