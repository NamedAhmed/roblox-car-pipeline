# Cars made with car_kit.py -> meshes and texture sheets in the shape the game wants.  sh tools/bl.sh tools/kit_out.py -- <car> [...]
# Writes art/<car>/<car>.glb, parts.json (same form as car_build.py) and art/skyline/up/<car>_<sheet>_C|R|M.png. Bakes before anything is joined or scaled, so stains stay put.
import bpy,sys,os,re,json,math,bmesh,numpy as np
from mathutils import Vector as V
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); S=3.57; UP=R+'/art/skyline/up/'
sys.path.insert(0,R+'/tools'); from kit_light import before,lighten,clay,same,tris
FLAT=os.environ.get('FLAT') # the car gets its surfaces from kit_skin.py: only the lamps need a sheet, so bake small and once
PAINT=dict(mirage='paint',glasswing='paint_body',vigil='lacquer') # clean mirror paint, coloured in game. Everything else keeps its baked sheet
LAMP=re.compile('lamp|line|ember|tail|redline|red$|stained'); GLASS=re.compile('^(glass|canopy)')
RULES=[(r'^Door(Low|Flash)?\d*([LR])$','DoorF%s'),(r'^DoorRear([LR])$','DoorR%s'),(r'^(SideBlade|SideGuard|DoorLowFrame)\d*([LR])$','DoorF%s'),(r'^HandleRear([LR])$','DoorR%s'),(r'^Handle([LR])$','DoorF%s'),(r'^Mirror(Arm|Glass)?([LR])$','Mirror%s'),
 (r'^Bonnet(Spine|Vent\d|F|B)?([LR])?$','Bonnet'),(r'^(Scoop|ScoopMouth|ScoopDark|ScoopLip)$','Bonnet'),(r'^Boot$','Boot'),(r'^(Nose|NosePlate|NoseLip|Cheek[LR]|Chin[LR]?|Grille\d|BumperF[LR]?|RamPlate\d[LR]|Flap\d|FlapPlate\d|ChinGuard)$','BumperF'),(r'^(BumperR|TailBlade|TailLip|TailLow)$','BumperR'),
 (r'^(?:WingF|FlareF)([LR])$','PlateF%s'),(r'^(?:Haunch|FlareR|HaunchStay\d)([LR])$','PlateR%s'),(r'^(?:Sill|RockSlider|SliderStay\d)([LR])$','PlateSill%s'),(r'^Splitter$','PlateNose'),(r'^(Diffuser|DiffuserFin\d[LR]|Fin\d[LR])$','PlateTail'),(r'^Roof$','PlateRoof')]
SKIP=dict(brasswick={'Bonnet','PlateNose'},pudding={'PlateRoof','BumperF'},fathom=set(),sandskip={'PlateRoof'},farside={'BumperF'},glasswing=set())
def part(n,o,m,x):
    w=re.match(r'^Wheel_?([FMR]).*?([LR])$',o)
    if w: return ('Mid'+w[2] if w[1]=='M' else 'Wheel_'+w[1]+w[2]),''
    side='L' if x>0 else 'R'
    if re.match(r'^(SteerWheel|Paddle)',o): return 'Steer','' # turns with the wheel
    if n=='glasswing' and re.match(r'^(Column|Cowl|Dash|DashBlade|Dial|Drive|Fascia|Floor|Instruments|KneeRoll|Pedal|Seat[LR]|Selector|Shelf|Tunnel|Vents|Firewall|Parcel[LR])$',o): return 'Inside',''
    if GLASS.match(m) and not o.startswith(('Mirror','Bottles','Eye')):
        if o.startswith('Windscreen'): return 'Glass','Windscreen'
        if o.startswith('RearGlass'): return 'Glass','WindowBack'
        if o in('Bonnet','Roof','Boot'): return 'Glass',dict(Roof='PlateRoof').get(o,o) # a pane set in a panel goes with it
        q=re.match(r'^SideGlass([FR])[LR]$',o); return 'Glass','' if n in('fathom','farside') else 'Window'+(q[1] if q else 'F')+side
    if LAMP.search(m) and not o.startswith(('Dial','SideDial','Fire')):
        if m=='stained' and 'Glass' in o: return 'Head',''
        if o.startswith('Tail') or m in('tail','redline','red'): return 'Tail','Tail'+side
        return 'Head',('Head'+side if o.startswith(('Lamp','Marker')) else '')
    role='Paint' if PAINT.get(n)==m else 'Trim'
    for rx,p in RULES:
        q=re.match(rx,o)
        if q:
            p=p%q[q.lastindex] if '%s' in p else p
            return role,('' if p in SKIP.get(n,()) else p)
    return role,''
def act(L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
def points(o,far=.17): # big flat panels need points inside them, or they cannot dent
    keep=o.copy(); keep.data=o.data.copy(); bpy.context.scene.collection.objects.link(keep); b=bmesh.new(); b.from_mesh(o.data)
    for _ in range(3):
        E=[e for e in b.edges if e.calc_length()>far]
        if not E or len(b.faces)>2600: break
        bmesh.ops.subdivide_edges(b,edges=E,cuts=1,use_grid_fill=True); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4])
    b.to_mesh(o.data); b.free(); act([o]); q=o.modifiers.new('n','DATA_TRANSFER'); q.object=keep; q.use_loop_data=True; q.data_types_loops={'CUSTOM_NORMAL'}; q.loop_mapping='POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(keep)
def run(n):
    bpy.ops.wm.open_mainfile(filepath=f'{R}/art/{n}/{n}.blend'); s=bpy.context.scene
    if n=='basalt':
        k=open(R+'/tools/car_kit.py',encoding='utf8').read(); G=dict(bpy=bpy); i=k.index('def worn('); exec(k[i:k.index('\ndef area(',i)],G); [G['worn'](*a) for a in(('plate',(.030,.032,.036),(.42,.40,.37),.36,1,1),('metal',(.10,.085,.07),(.45,.40,.34),.34,.9,1),('dark',(.012,.012,.014),(.16,.15,.14),.5,.5,1))]
    old,box,was=before(n); dg=bpy.context.evaluated_depsgraph_get(); I=[]
    for o in list(bpy.data.objects):
        if o.type not in('MESH','CURVE') or o.hide_render: continue
        e=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); e.transform(o.matrix_world)
        if o.matrix_world.determinant()<0: e.flip_normals()
        if not e.polygons: continue
        name=re.sub(r'\.\d+$','',o.name); m=next((x.name for x in e.materials if x),'-').split('.')[0]; xs=[v.co.x for v in e.vertices]; role,pt=part(n,name,m,(min(xs)+max(xs))/2); I.append((name,e,role,pt))
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name!='cmp']; out=[]
    for name,e,role,pt in I:
        while e.uv_layers: e.uv_layers.remove(e.uv_layers[0])
        e.uv_layers.new(name='UV'); o=bpy.data.objects.new('p_'+name,e); s.collection.objects.link(o)
        out.append((o,role,pt,'' if role in('Paint','Glass') else 'wheel' if role[:3] in('Whe','Mid') else 'body'))
    one=tris([q[0] for q in out]); cut,out=lighten(out); two=tris([q[0] for q in out]); x,y=same(old,clay(n+'_after',box)); bpy.data.objects.remove(bpy.data.objects['cmp'])
    [points(o) for o,_,pt,_ in out if pt.startswith(('Door','Bonnet','Boot','Bumper','Plate'))]
    print(f'> LIGHT {n}: {was} as modelled, {one} cheaper bevels, {two} hidden faces and small parts ({cut} faces cut), {tris([q[0] for q in out])} with dent points. Pictures: {x:.2f}% of pixels changed, {y:.2f}% average',flush=True)
    G={}; [G.setdefault(q[1:],[]).append(q[0]) for q in out]; out=[]
    for (ro,pt,at),L in G.items(): # join by panel before baking: far fewer bakes. 17,000 triangles at most in one mesh
        B=[[]]; c=0
        for o in sorted(L,key=lambda o:o.data.vertices[0].co.y):
            o.data.calc_loop_triangles(); t=len(o.data.loop_triangles)
            if c+t>17000 and B[-1]: B.append([]); c=0
            B[-1].append(o); c+=t
        for i,b in enumerate(B):
            act(b)
            if len(b)>1: bpy.ops.object.join()
            b[0].name=f"{n}_{ro}_{pt or 'x'}_{i}"; out.append((b[0],ro,pt,at))
    print('> joined',n,len(out),flush=True); s.render.engine='CYCLES'
    try: pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(x,'use',True) for x in pr.devices]; s.cycles.device='GPU'
    except Exception as x: print('> processor',x)
    for o,ro,*_ in out: o.hide_render=ro=='Glass'
    s.world=s.world or bpy.data.worlds.new('w'); s.world.light_settings.distance=.3; plug={}
    for m in {m for o,*_ in out for m in o.data.materials if m}:
        N,L=m.node_tree.nodes,m.node_tree.links; plug[m]=(next(x for x in N if x.type=='BSDF_PRINCIPLED'),N.new('ShaderNodeEmission'),N.new('ShaderNodeTexImage'),next(x for x in N if x.type=='OUTPUT_MATERIAL'))
    os.makedirs(UP,exist_ok=True)
    for at in('body',) if FLAT else('body','wheel'):
        L=[o for o,_,_,a in out if a==at]; act(L); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.0012,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); K={}; z=1024 if FLAT else 2048
        for kind in('C','R','M') if FLAT else('C','R','M','AO'):
            im=bpy.data.images.new(f'{at}_{kind}',z,z,float_buffer=False)
            if kind!='C': im.colorspace_settings.name='Non-Color'
            for m,(b,e,t,u) in plug.items():
                T=m.node_tree.links; t.image=im; m.node_tree.nodes.active=t; [T.remove(l) for l in list(e.inputs[0].links)]
                if kind in 'CRM':
                    i=b.inputs[dict(C='Base Color',R='Roughness',M='Metallic')[kind]]
                    if i.links: T.new(i.links[0].from_socket,e.inputs[0])
                    else: v=i.default_value; e.inputs[0].default_value=tuple(v) if kind=='C' else (v,v,v,1)
                T.new((b if kind in('AO','N') else e).outputs[0],u.inputs[0])
            s.cycles.samples=12 if kind=='AO' else 4; act(L); bpy.ops.object.bake(type=dict(AO='AO',N='NORMAL').get(kind,'EMIT'),margin=4,use_clear=True); print('>  ',at,kind,flush=True); a=np.empty(z*z*4,np.float32); im.pixels.foreach_get(a); K[kind]=a.reshape(z,z,4)[...,:3]
        if not FLAT: K['C']=K['C']*(.5+.5*K['AO'].mean(-1,keepdims=True))
        for kind in('C','R','M'):
            im=bpy.data.images.new('w',z,z); im.colorspace_settings.name='sRGB' if kind=='C' else 'Non-Color'; im.pixels.foreach_set(np.dstack([np.clip(K[kind],0,1),np.ones((z,z,1),np.float32)]).ravel().astype(np.float32)); im.filepath_raw=UP+f'{n}_{at}_{kind}.png'; im.file_format='PNG'; im.save()
    W={}
    for o,ro,*_ in out:
        if ro.startswith('Wheel_'): q=W.setdefault(ro[6:],[[9e9]*3,[-9e9]*3]); [(q[0].__setitem__(i,min(q[0][i],v.co[i])),q[1].__setitem__(i,max(q[1][i],v.co[i]))) for v in o.data.vertices for i in range(3)]
    mid=lambda k,i:(W[k][0][i]+W[k][1][i])/2
    parts={}; done=[]; T4=__import__('mathutils').Matrix
    for o,ro,pt,at in out:
            o.data.name=o.name; o.data.materials.clear(); o.data.transform(T4.Scale(S,4)); P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); lo=P.min(0).tolist(); hi=P.max(0).tolist(); c3=V([(a+b)/2 for a,b in zip(lo,hi)]); o.data.transform(T4.Translation(-c3)); o.location=c3; o.data.calc_loop_triangles()
            parts[o.name]=dict(c=[round(x,4) for x in c3],s=[round(b-a,4) for a,b in zip(lo,hi)],role=ro,part=pt,atlas=at,t=len(o.data.loop_triangles)); done.append(o)
    J=dict(front=-mid('FL',1)*S,rear=-mid('RL',1)*S,r=(W['FL'][1][2]-W['FL'][0][2])/2*S,rr=(W['RL'][1][2]-W['RL'][0][2])/2*S,track=[2*mid('FL',0),2*mid('RL',0)],base=mid('RL',1)-mid('FL',1),steer=None,screen=None,parts=parts); json.dump(J,open(f'{R}/art/{n}/parts.json','w'),indent=0)
    act(done); bpy.ops.export_scene.gltf(filepath=f'{R}/art/{n}/{n}.glb',export_format='GLB',use_selection=True,export_apply=True,export_materials='NONE',export_animations=False,export_yup=True)
    print('>',n,sum(p['t'] for p in parts.values()),'tris',len(parts),'meshes biggest',max(p['t'] for p in parts.values()),'base %.2f r %.3f/%.3f track %.2f %.2f'%(J['base'],J['r']/S,J['rr']/S,*J['track']),sorted({p['part'] for p in parts.values()}),{p['role'] for p in parts.values()})
for n in sys.argv[sys.argv.index('--')+1:]: run(n)
