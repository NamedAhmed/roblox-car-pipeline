# The Blender half of car_make.py. Metres, front is -Y, the car's left is +X, the road is z 0. Turned into studs only when written out.
import re,shutil
from car_base import *
from car_set import CARS,ENGINES,LOOKS
S=3.57
def objs(R,rx): return [o for n,o in R.items() if re.search(rx,n)]
def copy(o,name): c=o.copy(); c.data=o.data.copy(); c.name=name; bpy.context.scene.collection.objects.link(c); return c
def faces(o,keep,name): # a new object with only these faces, normals and texture spots kept
    import bmesh
    n=np.empty(len(o.data.loops)*3,np.float32); o.data.corner_normals.foreach_get('vector',n); own=np.zeros(len(o.data.polygons),bool); own[keep]=True; own=np.repeat(own,[p.loop_total for p in o.data.polygons]) # normals are written again below: they are stored relative to neighbours that go away
    c=copy(o,name); k=np.ones(len(c.data.polygons),bool); k[keep]=False; bm=bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.nonzero(k)[0].tolist()],context='FACES'); bm.to_mesh(c.data); bm.free(); c.data.normals_split_custom_set(n.reshape(-1,3)[own].tolist()) if own.any() else None; return c
def mats(o,look): # one of LOOKS on the whole object, or a new colour for it
    o.data.materials.clear(); o.data.materials.append(material(look))
def material(look):
    n='look_'+str(look); m=bpy.data.materials.get(n)
    if m: return m
    q=dict(LOOKS[look] if isinstance(look,str) else look); m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']
    b.inputs['Roughness'].default_value=q['rough']; b.inputs['Metallic'].default_value=q.get('metal',0)
    c=(*[(v/255)**2.2 for v in q['rgb']],1); co=N.new('ShaderNodeTexCoord').outputs['Object']; b.inputs['Base Color'].default_value=c
    if q.get('stain'): # uneven wear: a second colour in soft patches
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=q.get('patch',6); t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.68; L.new(co,t.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value,r.inputs[2].default_value=q.get('from',.45),q.get('to',.75); L.new(t.outputs[0],r.inputs[0])
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=c; x.inputs[7].default_value=(*[(v/255)**2.2 for v in q['stain']],1); L.new(r.outputs[0],x.inputs[0]); L.new(x.outputs[2],b.inputs['Base Color'])
    if q.get('grain'): # weave, hide or cast grain as bumps
        kind,size,deep=q['grain']; t=N.new('ShaderNodeTexVoronoi' if kind=='hide' else 'ShaderNodeTexNoise' if kind=='cast' else 'ShaderNodeTexWave'); L.new(co,t.inputs['Vector']); t.inputs['Scale'].default_value=size; f=t.outputs[0]
        if kind=='weave':
            u=N.new('ShaderNodeTexWave'); u.bands_direction='Z'; L.new(co,u.inputs['Vector']); u.inputs['Scale'].default_value=size; a=N.new('ShaderNodeMath'); L.new(f,a.inputs[0]); L.new(u.outputs[0],a.inputs[1]); f=a.outputs[0]
        p=N.new('ShaderNodeBump'); p.inputs['Distance'].default_value=deep; p.inputs['Strength'].default_value=.6; L.new(f,p.inputs['Height']); L.new(p.outputs[0],b.inputs['Normal'])
    return m
def curves(o,keep): # the normals of the fine mesh on the light one
    act(o); q=o.modifiers.new('n','DATA_TRANSFER'); q.object=keep; q.use_loop_data=True; q.data_types_loops={'CUSTOM_NORMAL'}; q.loop_mapping='NEAREST_POLYNOR'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(keep)
def thin(o,n):
    t=tris(o)
    if t<=n: return
    act(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=n/t; d.use_collapse_triangulate=True
    keep=copy(o,'keep'); keep.modifiers.clear(); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); d.ratio=n/tris(o); bpy.ops.object.modifier_apply(modifier='d')
    curves(o,keep) # the fine car's curves on the light mesh
def join(L,name):
    act(L[0]); [o.select_set(True) for o in L]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name; return o
def disc(at,face,r,i): # one of the eight pictures in art/dials.png
    m=bpy.data.meshes.new('dial'); n=20; f=V(face).normalized(); u=V((0,0,1)).cross(f).normalized(); w=f.cross(u); P=[(math.cos(a*2*math.pi/n),math.sin(a*2*math.pi/n)) for a in range(n)]
    m.from_pydata([(V(at)+u*x*r+w*y*r)[:] for x,y in P],[],[tuple(range(n))]); l=m.uv_layers.new(name='UV'); [setattr(l.data[k],'uv',((i%4+.5+x*.485)/4,1-(i//4+.5-y*.485)/2)) for k,(x,y) in enumerate(P)]
    o=bpy.data.objects.new(f'dial{i}',m); bpy.context.scene.collection.objects.link(o); q=bpy.data.materials.get('dials')
    if not q:
        q=bpy.data.materials.new('dials'); q.use_nodes=True; t=q.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(ROOT+'/art/dials.png'); b=q.node_tree.nodes['Principled BSDF']; q.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.35
    m.materials.append(q); return o
def cut(o,name,x0,out):
    import bmesh
    raw=copy(o,'raw'); bm=bmesh.new(); bm.from_mesh(o.data); Y=[p[0] for p in out]; Z=[p[1] for p in out]
    near=lambda f:abs(f.calc_center_median().x)>x0 and min(Y)-.2<f.calc_center_median().y<max(Y)+.2 and min(Z)-.2<f.calc_center_median().z<max(Z)+.2
    for a,b in zip(out,out[1:]+out[:1]):
        F=[f for f in bm.faces if near(f)]; bmesh.ops.bisect_plane(bm,geom=F+list({e for f in F for e in f.edges})+list({v for f in F for v in f.verts}),plane_co=(0,*a),plane_no=(0,b[1]-a[1],a[0]-b[0]),dist=1e-5)
    def within(f):
        c=f.calc_center_median(); s=False
        if abs(c.x)<=x0: return False
        for (y1,z1),(y2,z2) in zip(out,out[1:]+out[:1]):
            if (z1>c.z)!=(z2>c.z) and c.y<(y2-y1)*(c.z-z1)/(z2-z1)+y1: s=not s
        return s
    bm.faces.ensure_lookup_table(); m=np.array([within(f) for f in bm.faces]); bm.to_mesh(o.data); bm.free(); curves(o,raw); n=faces(o,np.nonzero(m)[0],name); k=faces(o,np.nonzero(~m)[0],'rest'); old=o.data; o.data=k.data; bpy.data.objects.remove(k); return n
def tub(name,lo,hi,gap,lk): # sheet metal round a hole, seen from inside. gap: sides left open, like '+Z -Y'
    X=[(a,b,c) for a in(lo[0],hi[0]) for b in(lo[1],hi[1]) for c in(lo[2],hi[2])]; Q={'-X':(0,2,3,1),'+X':(4,5,7,6),'-Y':(0,1,5,4),'+Y':(2,6,7,3),'-Z':(0,4,6,2),'+Z':(1,3,7,5)}
    m=bpy.data.meshes.new(name); m.from_pydata(X,[],[q for k,q in Q.items() if k not in gap.split()]); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); mid=(V(lo)+V(hi))/2
    for f in m.polygons:
        if f.normal.dot(mid-f.center)<0: f.flip()
    mats(o,lk); return o
def bars(name,L,lk): # round tubes along lists of points: ([points], radius)
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_resolution=2; c.use_fill_caps=True; c.bevel_depth=1
    for pts,r in L:
        s=c.splines.new('POLY'); s.points.add(len(pts)-1)
        for q,p in zip(s.points,pts): q.co=(*p,1); q.radius=r
    o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); act(o); bpy.ops.object.convert(target='MESH'); o=bpy.context.view_layer.objects.active; o.name=name
    for f in o.data.polygons: f.use_smooth=True
    mats(o,lk); return o
def look(n,C):
    clear(); R=load(C['uid'],frame(*C['frame'])); d=ROOT+f'/art/{n}/'; os.makedirs(d,exist_ok=True)
    with open(d+'raw.txt','w',encoding='utf8') as f:
        for k in sorted(R): lo,hi=box(R[k]); f.write(f"{k} | {','.join(s.material.name for s in R[k].material_slots if s.material)} | {tris(R[k])} | {((lo+hi)/2).round(2)} | {(hi-lo).round(2)}\n")
    F=views({'a':((3.2,-4.2,1.5),(0,-.6,.6),45),'b':((-3.4,4,1.7),(0,.4,.6),45),'c':((0,.4,1.15),(0,-1,.8),20),'d':((.1,-.4,1.2),(0,1.4,.8),20),'e':((4.5,0,.9),(0,0,.7),50),'f':((0,.01,7),(0,0,0),45)},d+'_'); sheet(F,d+'raw.jpg'); print('> look at',d+'raw.jpg',d+'raw.txt')
def build(n,C):
    clear(); d=ROOT+f'/art/{n}/'; os.makedirs(d+'bake',exist_ok=True); R=load(C['uid'],frame(*C['frame']))
    for o in objs(R,C.get('drop','^$')): R.pop(o.name); bpy.data.objects.remove(o)
    for o in R.values(): # mesh or raw material name -> look
        for s in o.material_slots:
            for k,L in C.get('recolour',{}).items():
                if s.material and (re.search(k,o.name) or re.search(k,s.material.name)): s.material=material(L); break
    for rx in C.get('loose',[]): # these meshes hold several parts in one: take them to pieces
        for o in objs(R,rx):
            R.pop(o.name)
            for i,(f,lo,hi) in enumerate(isles(o)): c=faces(o,f,f'{o.name}#{i}'); R[c.name]=c
            bpy.data.objects.remove(o)
    if C.get('mirror'): # one side is better (or shut): copy it over the other
        rx,side=C['mirror']; s=1 if side=='L' else -1
        for o in objs(R,rx):
            lo,hi=box(o); x=(lo+hi)[0]/2
            if abs(x)<.05: continue
            if x*s<0: R.pop(o.name); bpy.data.objects.remove(o); continue
            c=copy(o,o.name+'~'); c.data.transform(M4.Diagonal((-1,1,1,1))); c.data.flip_normals(); R[c.name]=c
    for rx,name,x0,out in C.get('cuts',[]): # a panel that is one with the body: slice along its outline (y, z) on both sides
        for o in objs(R,rx): R[name]=cut(o,name,x0,out)
    if C.get('dials'):
        rx,F,tilt,*lim=C['dials']; lim=lim[0] if lim else (0,9); at=[]
        for o in objs(R,rx):
            for f,lo,hi in isles(o): at.append(((lo+hi)/2,max(hi[0]-lo[0],hi[2]-lo[2])/2))
        at=[q for q in at if lim[0]<q[1]<lim[1]]; at.sort(key=lambda a:-a[0][0])
        for (p,r),i in zip(at,F): 
            if i is not None: o=disc(p-np.array([0,.004,0]),(0,math.cos(tilt),math.sin(tilt)),r*1.04,i); R[o.name+str(len(R))]=o; o.name=o.name+'_dial'
        print('> dials',[(p.round(3).tolist(),round(r,3)) for p,r in at])
    for x,y,z,r,i in C.get('dial_at',[]): o=disc((x,y,z),(0,1,0),r,i); o.name=f'at{len(R)}_dial'; R[o.name]=o
    for name,(lo,hi,gap,lk) in C.get('tubs',{}).items(): R[name]=tub(name,lo,hi,gap,lk)
    for name,(L,lk) in C.get('bars',{}).items(): R[name]=bars(name,L,lk)
    if C.get('engine'):
        e=C['engine']; E=ENGINES[e['kind']]; Q=load(E['uid'],frame('-Y',(0,0),0,E['scale'])); L=[]
        for k,o in Q.items():
            lo,hi=box(o); c=(lo+hi)/2; s=hi-lo
            if re.search(E['keep'],k) and not re.search(E['drop'],k) and all(a<=v<=b for v,(a,b) in zip(c,E['inside'])): L.append(o)
            else: bpy.data.objects.remove(o)
        o=join(L,'engine_'); lo,hi=box(o); c=(lo+hi)/2; o.data.transform(M4.Translation(e['at'])@M4.Rotation(math.radians(e.get('turn',0)),4,'Z')@M4.Diagonal((*(np.array(e['size'])/(hi-lo)),1))@M4.Translation((-c).tolist())); R['engine_']=o
    # sort: first rule that fits. % in a part name becomes L or R, and a mesh on both sides is cut in two
    P={}; none=[]
    def put(o,part,role,atlas): P.setdefault((part,role,atlas),[]).append(o)
    corner=objs(R,C['wheel']); 
    for o in objs(R,C.get('wheels',C['wheel'])): R.pop(o.name)
    if C.get('steer'):
        w=objs(R,C['steer']); p=np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in w]); c=(p.min(0)+p.max(0))/2; e,v=np.linalg.eigh(np.cov((p-c).T)); a=v[:,0]*(1 if v[1,0]>0 else -1)
        steer=(c,a); print('> steering wheel',c.round(3),'axle',a.round(3))
    for k,o in R.items():
        lo,hi=box(o); c=(lo+hi)/2; mt=','.join(s.material.name for s in o.material_slots if s.material); hit=None
        if C.get('steer') and re.search(C['steer'],k): put(o,'','Steer','dash'); continue
        for r in C['rules']:
            if re.search(r[0],k+'|'+mt) and (len(r)<5 or all(a<=v<=b for v,(a,b) in zip(c,r[4]))): hit=r; break
        if not hit: none.append((k,mt)); continue
        _,part,role,atlas=hit[:4]
        if part is None: continue
        if '%' in part and lo[0]<-.02 and hi[0]>.02:
            x=np.empty(len(o.data.polygons)*3); o.data.polygons.foreach_get('center',x); x=x[::3]
            for s,m in(('L',x>0),('R',x<=0)): put(faces(o,np.nonzero(m)[0],k+s),part.replace('%',s),role,atlas)
        else: put(o,part.replace('%','L' if c[0]>0 else 'R'),role,atlas)
    if none: print('> NO RULE FOR',none)
    # wheels: the best corner, laid truly straight, on all four hubs
    [o.data.uv_layers.new(name='UV') for o in corner if not o.data.uv_layers]; w=join([copy(o,'w') for o in corner],'w'); lo,hi=box(w); s0=1 if lo[0]+hi[0]>0 else -1; 
    if C.get('tyre'): p=np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in corner if re.search(C['tyre'],o.name)])
    else: p=np.array([v.co[:] for v in w.data.vertices])
    lo,hi=p.min(0),p.max(0); c=(lo+hi)/2; e,v=np.linalg.eigh(np.cov((p-c).T)); a=V(v[:,int(np.argmax(np.abs(v[0])))]); a=a*(1 if a.x>0 else -1); a=V((1,0,0)) if np.ptp((p-c)[:,0])<=np.ptp((p-c)@np.array(a))+1e-4 else a; w.data.transform(a.rotation_difference(V((1,0,0))).to_matrix().to_4x4()@M4.Translation((-c).tolist()))
    p=np.array([v.co[:] for v in w.data.vertices]); r=np.sqrt(p[:,1]**2+p[:,2]**2).max(); print('> wheel radius',round(float(r),4),'axle was off by',round(math.degrees(a.angle(V((1,0,0)))),3),'deg'); ax=C['axles']
    thin(w,C.get('wheel_tris',7000)); 
    if C.get('wheel_scale'): q=C['wheel_scale']; w.data.transform(M4.Diagonal((q[1],q[0],q[0],1))); r*=q[0]
    W={}
    for id in('FL','FR','RL','RR'):
        o=copy(w,'Wheel_'+id); sx=1 if id[1]=='L' else -1; y=ax['front'] if id[0]=='F' else ax['rear']
        if sx!=s0: o.data.transform(M4.Rotation(math.pi,4,'Z'))
        o.data.transform(M4.Translation((sx*ax['track'],y,ax.get('up',r)))); W[id]=o
    bpy.data.objects.remove(w)
    # thin by size: small things get few triangles, and one factor for all reaches the wished total
    cap={}; dense=C.get('dense',{})
    for (pt,ro,at),L in P.items():
        for o in L: lo,hi=box(o); s=float(np.linalg.norm(hi-lo)); m=next((v for k,v in dense.items() if re.search(k,o.name)),1); cap[o]=(120+4200*s)*(3.5 if ro=='Paint' else 1.6 if ro in('Chrome','Steer','Inside') else 1)*m*(.45 if ro=='Glass' else 1)
    want=C.get('tris',125000)-4*C.get('wheel_tris',7000); lo_,hi_=.02,6.
    for _ in range(40): f=(lo_+hi_)/2; t=sum(min(tris(o),f*c) for o,c in cap.items()); lo_,hi_=(f,hi_) if t<want else (lo_,f)
    for o,c in cap.items(): thin(o,int(max(f*c,24)))
    if C.get('smooth'):
        for o in cap: act(o); bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(C['smooth']))
    print('> thinning factor',round(f,2))
    J={}; out=[]
    for (pt,ro,at),L in sorted(P.items()): # join, and cut anything over the limit along its longest side
        [o.data.uv_layers.new(name='UV') for o in L if not o.data.uv_layers]
        todo=[join(L,f'{pt}_{ro}_{at}')]
        while todo:
            o=todo.pop(); t=tris(o)
            if t<19500: out.append((o,pt,ro,at)); continue
            x=np.empty(len(o.data.polygons)*3); o.data.polygons.foreach_get('center',x); x=x.reshape(-1,3); k=int(np.argmax(np.ptp(x,axis=0))); m=x[:,k]>np.median(x[:,k]); todo+=[faces(o,np.nonzero(m)[0],o.name+'a'),faces(o,np.nonzero(~m)[0],o.name+'b')]; bpy.data.objects.remove(o)
    for id,o in W.items(): out.append((o,'','Wheel_'+id,'wheel'))
    # new texture sheets, one per atlas. The four wheels share one
    sheets={}
    for q in out:
        if q[3]: sheets.setdefault(q[3],[]).append(q[0])
        for l in q[0].data.uv_layers: l.name='UV'
    for at,L in sheets.items():
        if at=='wheel': L=[W['FL']]
        for o in L: b=o.data.uv_layers.new(name='Bake'); o.data.uv_layers.active=b; o.data.uv_layers['UV'].active_render=True
        act(L[0]); [o.select_set(True) for o in L]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0015,area_weight=.3); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.003,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    q=np.empty(len(W['FL'].data.loops)*2); W['FL'].data.uv_layers['Bake'].data.foreach_get('uv',q)
    for id in('FR','RL','RR'): b=W[id].data.uv_layers.new(name='Bake'); b.data.foreach_set('uv',q); W[id].data.uv_layers.active=b
    bake(n,C,out,sheets,W)
    for o,*_ in out:
        if 'Bake' in o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers['UV'])
    parts={}; car=d+n
    for i,(o,pt,ro,at) in enumerate(out):
        act(o); t=o.modifiers.new('t','TRIANGULATE'); t.keep_custom_normals=True; bpy.ops.object.modifier_apply(modifier='t'); o.data.transform(M4.Scale(S,4)); lo,hi=box(o); c=(lo+hi)/2; o.data.transform(M4.Translation((-c).tolist())); o.location=c.tolist(); k=f'm{i:02d}_{pt}_{ro}_{at}'; o.name=k; o.data.name=k
        parts[k]=dict(c=c.round(4).tolist(),s=(hi-lo).round(4).tolist(),t=tris(o),part=pt,role=ro,atlas=at)
    J=dict(parts=parts,front=-ax['front']*S,rear=-ax['rear']*S,r=float(r)*S,steer=[(steer[0]*S).tolist(),steer[1].tolist()] if C.get('steer') else None)
    g=[(o,k) for (o,*_),k in zip(out,parts) if parts[k]['part']=='Windscreen' and parts[k]['role']=='Glass']
    if g: q=np.empty(len(g[0][0].data.polygons)*3); g[0][0].data.polygons.foreach_get('normal',q); q=q.reshape(-1,3); q*=np.sign(-q[:,1:2]); J['screen']=(q.mean(0)/np.linalg.norm(q.mean(0))).tolist()
    json.dump(J,open(d+'parts.json','w'),indent=0)
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=car+'.blend')
    for o,*_ in out: o.data.materials.clear()
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o,*_ in out]; bpy.ops.export_scene.gltf(filepath=car+'.glb',export_format='GLB',use_selection=True,export_apply=True,export_materials='NONE',export_animations=False,export_yup=True,export_tangents=False)
    by={}
    for v in parts.values(): by[v['role'][:5]]=by.get(v['role'][:5],0)+v['t']
    print('>',sum(v['t'] for v in parts.values()),'triangles in',len(parts),'meshes',by,'biggest',max(v['t'] for v in parts.values())); print('> parts',sorted({v['part'] for v in parts.values()}))
def bake(n,C,out,sheets,W): # colour, roughness, metal, bumps and contact shade of every sheet
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=8; s.world=s.world or bpy.data.worlds.new('w'); s.world.light_settings.distance=.35
    try: pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(x,'use',True) for x in pr.devices]; s.cycles.device='GPU'
    except Exception as e: print('> baking on the processor',e)
    for o,pt,ro,at in out:
        if ro=='Glass': o.hide_render=True
    M={m for o,*_ in out for m in o.data.materials if m}; plug={}
    for o,*_ in out:
        if not o.data.materials: o.data.materials.append(material('plastic')); M.add(o.data.materials[0])
    for m in M:
        m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=next((x for x in N if x.type=='BSDF_PRINCIPLED'),None) or N.new('ShaderNodeBsdfPrincipled'); e=N.new('ShaderNodeEmission'); t=N.new('ShaderNodeTexImage'); u=next((x for x in N if x.type=='OUTPUT_MATERIAL'),None) or N.new('ShaderNodeOutputMaterial'); plug[m]=(b,e,t,u)
        for x in N:
            if x.type=='UVMAP': x.uv_map='UV'
    for at,L in sheets.items():
        if at=='wheel': L=[W['FL']]; [setattr(W[i],'hide_render',True) for i in('FR','RL','RR')]
        size=C.get('sizes',{}).get(at,1024)
        for kind in('C','R','M','N','AO'):
            im=bpy.data.images.new(f'{at}_{kind}',size,size,alpha=True,float_buffer=False); im.generated_color=(0,0,0,0) if kind=='C' else (.5,.5,1,1) if kind=='N' else (1,1,1,1)
            if kind!='C': im.colorspace_settings.name='Non-Color'
            for m,(b,e,t,u) in plug.items():
                K=m.node_tree.links; t.image=im; m.node_tree.nodes.active=t
                for l in list(e.inputs[0].links): K.remove(l)
                if kind in 'CRM':
                    i=b.inputs[dict(C='Base Color',R='Roughness',M='Metallic')[kind]]
                    if i.links: K.new(i.links[0].from_socket,e.inputs[0])
                    else: v=i.default_value; e.inputs[0].default_value=tuple(v) if kind=='C' else (v,v,v,1)
                K.new((e if kind in 'CRM' else b).outputs[0],u.inputs[0])
            act(L[0]); [o.select_set(True) for o in L]; s.cycles.samples=64 if kind=='AO' else 4
            bpy.ops.object.bake(type={'N':'NORMAL','AO':'AO'}.get(kind,'EMIT'),margin=6,use_clear=False); im.filepath_raw=f'{ROOT}/art/{n}/bake/{at}_{kind}.png'; im.file_format='PNG'; im.save()
        print('> baked',at,len(L),'meshes')
def pics(n,C): # the built car with its own sheets, shut and open
    d=ROOT+f'/art/{n}/'; bpy.ops.wm.open_mainfile(filepath=d+n+'.blend'); J=json.load(open(d+'parts.json')); from car_out import moving; mv=moving(n); s=bpy.context.scene
    paint=[(v/255)**2.2 for v in C['paint']]
    def m(name,rgb,rough,metal,alpha=1):
        q=bpy.data.materials.new(name); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Alpha'].default_value=alpha; return q
    flat=dict(Paint=m('P',paint,.25,.5),Chrome=m('Ch',(.6,.6,.62),.08,1),Glass=m('G',(.02,.03,.03),.05,0,.3)); T={}
    for k,v in J['parts'].items():
        o=bpy.data.objects[k]; o.hide_render=False; a=v['atlas']
        if v['role'] in flat and not a: q=flat[v['role']]
        else:
            if a not in T:
                q=m('T'+a,(1,1,1),.5,0); N,L=q.node_tree.nodes,q.node_tree.links; b=N['Principled BSDF']; T[a]=q
                for kind,sock in(('C','Base Color'),('R','Roughness'),('M','Metallic'),('N',None)):
                    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{ROOT}/art/skyline/up/{n}_{a}_{kind}.png') if os.path.exists(f'{ROOT}/art/skyline/up/{n}_{a}_{kind}.png') else bpy.data.images.load(f'{d}bake/{a}_{kind}.png')
                    if kind!='C': t.image.colorspace_settings.name='Non-Color'
                    if sock: L.new(t.outputs[0],b.inputs[sock])
                    else: z=N.new('ShaderNodeNormalMap'); L.new(t.outputs[0],z.inputs[1]); L.new(z.outputs[0],b.inputs['Normal'])
                if v['role']=='Paint': x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*paint,1); t=next(i for i in N if i.type=='TEX_IMAGE'); L.new(t.outputs[1],x.inputs[0]); L.new(t.outputs[0],x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color'])
            q=T[a]
        o.data.materials.clear(); o.data.materials.append(q)
    k=S; e=C.get('eye') ; sh={'a':((3.2,-4.4,1.4),(0,-.3,.6),45),'b':((-3.4,4.2,1.7),(0,.3,.6),45),'c':((e[0],e[1],e[2]),(e[0]*.7,e[1]-1,e[2]-.28),20),'d':((0,-.5,1.15),(0,1.4,.75),20)}
    F=views({a:([x*k for x in q],[x*k for x in l],z) for a,(q,l,z) in sh.items()},d+'_')
    for name,h in mv.items(): # open it all
        if name.startswith(('Window','Wiper')): continue
        X=M4.Translation(h['pivot'])@M4.Rotation(math.radians(h.get('open',0)),4,V(h['axis']))@M4.Translation(-V(h['pivot']))
        for j,v in J['parts'].items():
            if v['part']==name or mv.get(v['part'],{}).get('on')==name: o=bpy.data.objects[j]; o.matrix_world=X@o.matrix_world
    sh={'e':((3.4,-4.2,2.2),(0,-.4,.6),40),'f':((3.2,3.8,2),(0,.6,.6),40),'g':((0,-3.4,2.3),(0,-1.2,.6),45),'h':((2.6,.5,1.3),(.2,-.2,.6),32),'i':((0,4,1.9),(0,1.4,.6),40)}
    F+=views({a:([x*k for x in q],[x*k for x in l],z) for a,(q,l,z) in sh.items()},d+'_'); sheet(F,d+'built.jpg'); print('> look at',d+'built.jpg')
def run(n,step): dict(look=look,build=build,pics=pics)[step](n,CARS[n])
