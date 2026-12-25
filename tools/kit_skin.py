# sh tools/bl.sh tools/kit_skin.py -- <car> [...]    gives a finished body real surfaces instead of one stretched picture.
# In: art/<car>/<car>.blend says what every spot is made of, art/<car>/base.glb is the shape. Out: art/<car>/<car>.glb and parts.json, split by surface, with shade and dirt as vertex colour.
# Surfaces are in tools/surfaces.py. Colours below are linear, as they should look in daylight. A new car needs no row: name its materials surface_anything (leather_tan, steel_brushed).
import bpy,sys,os,re,json,math,shutil,numpy as np
from mathutils import Vector as V, noise, Matrix
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); S=3.57; sys.path.insert(0,R+'/tools')
from kit_light import pin,without
SURF='paint scuff peel plate satin steel iron rust brass cast rubber plastic leather fabric carpet wood solar carbon'.split(); ALSO=dict(worn='iron',chrome='steel')
T=('rubber',(.020,.020,.021)); GREY=.8 # brightness of a scan once it is grey, see surfaces.py
# material: (surface, colour, 'P' when it is the paint a player changes). wear: how much bare metal on the edges. dirt: how much and what colour
CARS=dict(
 basalt=dict(plate=('plate',(.090,.094,.102),'P'),metal=('steel',(.20,.18,.155)),dark=('satin',(.035,.035,.038)),tyre=T,wear=.5,bare=(.36,.35,.33),dirt=.55),
 mirage=dict(paint=('paint',(.42,.075,.008),'P'),dark=('plastic',(.022,.022,.024)),metal=('satin',(.27,.26,.25)),tyre=T,wear=0,dirt=.15),
 cinder=dict(paint=('peel',(.115,.020,.015),'P'),door=('peel',(.24,.29,.23)),metal=('iron',(.135,.120,.105)),dark=('plastic',(.030,.027,.024)),tyre=T,wear=.55,bare=(.24,.12,.06),dirt=.5),
 vigil=dict(lacquer=('paint',(.022,.012,.045),'P'),violet=('paint',(.055,.012,.105)),iron=('cast',(.12,.11,.105)),steel=('satin',(.29,.28,.27)),tyre=T,wear=0,dirt=.3),
 sandskip=dict(teal=('scuff',(.045,.21,.21),'P'),cream=('scuff',(.38,.32,.22)),metal=('iron',(.22,.215,.21)),tyre=('rubber',(.040,.036,.032)),red=('scuff',(.6,.03,.02)),wear=.5,bare=(.40,.38,.35),dirt=.55,tan=(.80,.62,.42)),
 farside=dict(ceramic=('paint',(.58,.57,.54),'P'),metal=('satin',(.13,.14,.16)),dark=('satin',(.030,.040,.075)),orange=('scuff',(.80,.17,.02)),solar=('solar',(1,1,1)),wear=.2,bare=(.45,.44,.42),dirt=.35),
 brasswick=dict(paint=('scuff',(.24,.014,.017),'P'),brass=('brass',(.44,.26,.075)),copper=('brass',(.66,.26,.12)),iron=('cast',(.11,.11,.118)),tyre=T,wear=.4,bare=(.62,.45,.22),dirt=.5),
 fathom=dict(paint=('scuff',(.62,.34,.035),'P'),iron=('cast',(.085,.09,.095)),steel=('steel',(.42,.42,.41)),tyre=T,wear=.4,bare=(.20,.11,.06),dirt=.3),
 pudding=dict(cream=('paint',(.72,.60,.43),'P'),mint=('paint',(.12,.45,.34)),coral=('leather',(.66,.10,.055)),tyre=T,dark=('plastic',(.03,.03,.03)),metal=('steel',(.6,.6,.58)),wear=0,dirt=.12))
srgb=lambda v:12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
def recipe(P,m,obj):
    s,c,p=recipe_(P,m[4:] if m.startswith('kit_') else m,obj); return s,((GREY,)*3 if s in('rust','solar') else c),p
def recipe_(P,m,obj):
    if re.search('Tyre|Tread',obj): return (*P.get('tyre',T)[:2],False)
    if re.match('Solar|Cells',obj) and 'solar' in P: m='solar'
    if m in P: q=P[m]; return q[0],q[1],len(q)>2
    s=m.split('_')[0]; s=ALSO.get(s,s); b=bpy.data.materials.get(m)
    if '_' in m and s in SURF and b: c=next(x for x in b.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value; return s,tuple(c[:3]),m=='paint_body'
    return 'plastic',(.03,.03,.032),False
def rays(n):
    g=math.pi*(3-5**.5); return [V((math.cos(g*i)*math.sqrt((i+.5)/n),math.sin(g*i)*math.sqrt((i+.5)/n),math.sqrt(1-(i+.5)/n))) for i in range(n)]
RAY=rays(28)
def shade(tree,co,no,far=.55): # share of the sky a spot sees, near things count more
    q=no.to_track_quat('Z','Y'); o=co+no*.004; s=0
    for d in RAY:
        h=tree.ray_cast(o,q@d,far)[3]; s+=1 if h is None else (h/far)**.6
    return s/len(RAY)
def run(n):
    A=f'{R}/art/{n}/'; P=CARS.get(n,dict(wear=0,dirt=.15))
    if not os.path.exists(A+'base.glb'): shutil.copy(A+n+'.glb',A+'base.glb'); shutil.copy(A+'parts.json',A+'base.json')
    J=json.load(open(A+'base.json')); bpy.ops.wm.open_mainfile(filepath=A+n+'.blend'); dg=bpy.context.evaluated_depsgraph_get(); X=[];F=[];M=[]
    for o in bpy.data.objects: # what is where
        if o.type not in('MESH','CURVE') or o.name.startswith(('road_','cmp')): continue
        e=o.evaluated_get(dg).to_mesh()
        if not e: continue
        e.calc_loop_triangles(); k=len(X); X+=[o.matrix_world@v.co for v in e.vertices]; nm=re.sub(r'\.\d+$','',o.name); mt=[re.sub(r'\.\d+$','',s.name) if s else '-' for s in e.materials] or ['-']
        for t in e.loop_triangles: F.append(tuple(i+k for i in t.vertices)); M.append((mt[min(t.material_index,len(mt)-1)],nm))
    own=BVHTree.FromPolygons(X,F,all_triangles=True); rec={k:recipe(P,*k) for k in set(M)}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=A+'base.glb'); L=[o for o in bpy.data.objects if o.type=='MESH']
    for o in L: o.data.transform(Matrix.Scale(1/S,4)@o.matrix_world); o.matrix_world=Matrix(); pin(o.data)
    def tree(L):
        v=[];f=[]
        for o in L: k=len(v); v+=[q.co for q in o.data.vertices]; f+=[tuple(i+k for i in p.vertices) for p in o.data.polygons]
        return BVHTree.FromPolygons(v,f)
    role={o:J['parts'][o.name] for o in L}; rolling=lambda o:role[o]['role'][:3] in('Whe','Mid')
    still=[o for o in L if role[o]['role']!='Glass' and not rolling(o)]; body=tree(still); parts={}; out=[]; tan=P.get('tan',(.62,.52,.42)); high=max(v.co.z for o in still for v in o.data.vertices); cnt={}
    for o in L:
        m=o.data; r=role[o]
        if r['role'] in('Glass','Head','Tail'): out.append((o,r,None,None)); continue
        roll=rolling(o); t=tree([o]) if roll else body; pin_=m.attributes['custom_normal'].data; memo={}; key=[]; bareok=P.get('wear',0)>0
        c=m.color_attributes.new('Shade','FLOAT_COLOR','CORNER'); m.color_attributes.active_color=c
        for f in m.polygons:
            _,_,i,_=own.find_nearest(f.center); s,col,isp=rec[M[i]]
            if bareok and s in('scuff','peel','plate') and f.area>0:
                e=max((m.vertices[a].co-m.vertices[b].co).length for a,b in f.edge_keys); dev=sum(f.normal.dot(V(pin_[l].vector)) for l in f.loop_indices)/f.loop_total
                if 2*f.area/e<.016 and dev<.975 and noise.noise(f.center*5)+.6*noise.noise(f.center*21)>.28-.55*P['wear']: s,col,isp=*(('rust',(GREY,)*3) if s=='peel' else ('steel',P['bare'])),False
            key.append((s,isp)); 
            for l in f.loop_indices:
                v=m.vertices[m.loops[l].vertex_index].co; no=V(pin_[l].vector); k=tuple(round(x,3) for x in(*v,*no))
                if k not in memo:
                    a=shade(t,v,no.normalized() if no.length>.1 else f.normal,.12 if roll else .55); a=min(1,a*1.12); z=v.z/high; g=0
                    if not roll: g=max(0,1-z*2.1)*(.45+.55*noise.noise(v*3.1)+.3*noise.noise(v*11))
                    g=min(1,max(0,g+(1-a)*.55))*P.get('dirt',0); u=.32+.68*a; memo[k]=[u*(1-g+g*q) for q in tan]
                c.data[l].color=(*[memo[k][j]*col[j] for j in range(3)],1)
        for s,isp in sorted(set(key)): # one mesh per surface and panel
            keep=np.array([k==(s,isp) for k in key]); q=o.copy(); q.data=m.copy(); bpy.context.scene.collection.objects.link(q); without(q,keep); d=q.data.color_attributes['Shade'].data; C=np.empty(len(d)*4,np.float32); d.foreach_get('color',C); C=C.reshape(-1,4)
            top=np.maximum(C[:,:3].max(0),1e-4); full=None
            if isp: top=np.array(next(v[1] for v in rec.values() if v[2])) # the paint itself: shade only, so any colour works
            C[:,:3]=np.clip(C[:,:3]/top,0,1); C[:,:3]=np.where(C[:,:3]<=.0031308,12.92*C[:,:3],1.055*C[:,:3]**(1/2.4)-.055) if VC=='srgb' else C[:,:3]; d.foreach_set('color',C.ravel()); rr=r['role'] if roll or r['role'] in('Steer','Inside') else 'Paint' if isp else 'Trim'
            i=cnt[(rr,r['part'],s)]=cnt.get((rr,r['part'],s),-1)+1; q.name=q.data.name=f"{n}_{rr}_{r['part'] or 'x'}_{s}{i}"; out.append((q,dict(r,role=rr),s,[round(255*srgb(min(1,x/GREY))) for x in top]))
        bpy.data.objects.remove(o)
    done=[]
    for o,r,s,col in out:
        m=o.data
        for a in list(m.uv_layers) if s else (): m.uv_layers.remove(a)
        if 'custom_normal' in m.attributes: N=[tuple(x.vector) for x in m.attributes['custom_normal'].data]; m.attributes.remove(m.attributes['custom_normal']); m.normals_split_custom_set(N)
        m.materials.clear(); m.transform(Matrix.Scale(S,4)); W=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',W); W=W.reshape(-1,3); lo,hi=W.min(0),W.max(0); c=(lo+hi)/2; m.transform(Matrix.Translation(-V(c.tolist()))); o.location=c.tolist(); m.calc_loop_triangles()
        parts[o.name]=dict(c=[round(float(x),4) for x in c],s=[round(float(b-a),4) for a,b in zip(lo,hi)],role=r['role'],part=r['part'],atlas='' if s else r['atlas'],surf=s,col=col,t=len(m.loop_triangles)); done.append(o)
    J['parts']=parts; J['skin']=1; json.dump(J,open(A+'parts.json','w'),indent=0); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in done]
    bpy.ops.export_scene.gltf(filepath=A+n+'.glb',export_format='GLB',use_selection=True,export_apply=True,export_materials='NONE',export_animations=False,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True)
    paint=next((p['col'] for p in parts.values() if p['role']=='Paint'),None); print('>',n,sum(p['t'] for p in parts.values()),'tris',len(parts),'meshes','paint',paint,'surfaces',sorted({p['surf'] for p in parts.values() if p['surf']}),flush=True)
VC=os.environ.get('VC','srgb')
for n in sys.argv[sys.argv.index('--')+1:]: run(n)
