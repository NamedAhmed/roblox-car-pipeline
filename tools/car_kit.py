# Shared kit for cars modelled from scratch. In tools/cars/<name>.py:  import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from car_kit import *
# Metres, front -Y, left +X, road z 0. One object per damage panel. End every car script with finish('<name>').
# loft(name, rows, material, mode pair|mid, bevel, thickness)  tube  lathe(name,(x,y,z),[(radius,x out)],sides,material)  hexpipe  wheel(name,centre,radius,width,rim)  obj(name,verts,faces,material,bevel,thick,smooth)
# mat(name,colour,rough,metal,glow) adds to M via M['name']=mat(...).  worn(name,base,bare,rough,wear,grime) turns a plain material into used metal or paint.
# finish(name,night=True,shots=None): prints size and triangles, saves art/<name>/<name>.blend, renders art/<name>/sheet.png (front34, rear34, side, front). FAST=1 in the environment gives a quick low quality pass.
import bpy,sys,math,mathutils,os,subprocess
V=mathutils.Vector; pi=math.pi; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
def mat(n,c,r,m=0,e=0):
    q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    return q
M=dict(plate=mat('plate',(.30,.30,.31),.42),dark=mat('dark',(.035,.035,.04),.6),glass=mat('glass',(.01,.012,.015),.06),metal=mat('metal',(.22,.22,.23),.3,.8),tyre=mat('tyre',(.02,.02,.02),.75),lamp=mat('lamp',(1,.93,.8),.3,0,5))
def obj(n,v,f,m,bev=0,thick=0,smooth=False):
    d=bpy.data.meshes.new(n); d.from_pydata([tuple(p) for p in v],[],f); d.materials.append(M[m]); o=bpy.data.objects.new(n,d); C.objects.link(o)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-4); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    if thick: q=o.modifiers.new('s','SOLIDIFY'); q.thickness=thick; q.offset=0; q.use_even_offset=True
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=2; q.limit_method='ANGLE'; q.angle_limit=.3; q.harden_normals=True
    if bev or smooth: [setattr(p,'use_smooth',True) for p in d.polygons]
    return o
flip=lambda p:(-p[0],p[1],p[2])
def loft(n,rows,m='plate',mode='pair',bev=.007,thick=.026,ends=False): # rows of points. pair: left and right copies. mid: both halves in one object, row 0 on the centre line
    w=len(rows[0]); F=[(i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j) for i in range(len(rows)-1) for j in range(w-1)]; P=[p for r in rows for p in r]
    if ends: F+=[tuple(i*w for i in range(len(rows))),tuple(i*w+w-1 for i in range(len(rows)))]
    if mode=='mid': k=len(P); return obj(n,P+[flip(p) for p in P],F+[tuple(i+k for i in f[::-1]) for f in F],m,bev,thick)
    a=obj(n+'L',P,F,m,bev,thick); return a,obj(n+'R',[flip(p) for p in P],[f[::-1] for f in F],m,bev,thick)
def tube(n,a,b,r,m='metal',k=12,both=True):
    a,b=V(a),V(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); P=[e+(u*math.cos(i*2*pi/k)+w*math.sin(i*2*pi/k))*r for e in(a,b) for i in range(k)]
    F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k)),tuple(range(k,2*k))]
    obj(n+'L',P,F,m,.004)
    if both: obj(n+'R',[flip(p) for p in P],F,m,.004)
def lathe(n,at,prof,k,m,bev=0,turn=0): # prof: (radius, x out)
    P=[(at[0]+x,at[1]+r*math.cos(turn+i*2*pi/k),at[2]+r*math.sin(turn+i*2*pi/k)) for r,x in prof for i in range(k)]; F=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(prof)-1) for i in range(k)]
    obj(n+'L',P,F,m,bev,0,True); obj(n+'R',[flip(p) for p in P],F,m,bev,0,True)
FW,RW=(.86,-1.50,.395),(.86,1.45,.475)
def core(n,secs,m='dark'): # secs: y, half width low, half width high, z low, z high
    loft(n,[[(0,y,z0),(a,y,z0),(b,y,z1),(0,y,z1)] for y,a,b,z0,z1 in secs],m,'mid',.004,0)
    
def hexpipe(n,x,z,rings,m,bev=.006,k=6):
    P=[(x+r*math.cos(i*2*pi/k),y,z+r*math.sin(i*2*pi/k)) for r,y in rings for i in range(k)]; F=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(rings)-1) for i in range(k)]
    obj(n+'L',P,F,m,bev); obj(n+'R',[flip(p) for p in P],F,m,bev)
def wheel(n,c,R,W,rim):
    h=W/2; lathe(n+'Tyre',c,[(rim,-h*.80),(R*.90,-h),(R*.975,-h*.86),(R*.985,0),(R*.975,h*.86),(R*.90,h),(rim+.01,h*.86),(rim,h*.72)],64,'tyre')
    k=30; P=[];F=[]
    for i in range(k):
        for s in(-1,1):
            a=(i+.25*s)*2*pi/k; b=len(P)
            for r in(R*.97,R*1.0):
                for x,t in((s*h*.12,-.30),(s*h*.90,.05),(s*h*.90,.62),(s*h*.12,.27)): q=a+t*2*pi/k; P.append((c[0]+x,c[1]+r*math.cos(q),c[2]+r*math.sin(q)))
            F+=[tuple(b+j for j in f) for f in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    obj(n+'TreadL',P,F,'tyre'); obj(n+'TreadR',[flip(p) for p in P],F,'tyre')
    lathe(n+'Rim',c,[(rim+.012,h*.80),(rim+.012,h*.88),(rim-.018,h*.86),(rim-.03,h*.3),(rim-.03,-h*.7)],64,'metal'); lathe(n+'Dish',c,[(.03,h*.22),(rim-.03,h*.22)],48,'dark'); lathe(n+'Disc',c,[(.05,h*.10),(rim*.74,h*.10),(rim*.74,h*.02),(.05,h*.02)],48,'metal'); lathe(n+'Hub',c,[(.0,h*.66),(.045,h*.66),(.07,h*.52),(.075,h*.1)],6,'plate',.004)
    P=[];F=[]
    for i in range(6):
        for d in(-1,1):
            b=len(P); a=i*pi/3
            for r,t,x in((.075,.10,h*.62),(rim*.62,.12,h*.74),(rim-.012,.20,h*.84),(rim-.012,.46,h*.70),(rim*.62,.34,h*.50)): q=a+d*t if d>0 else a-t; P.append((c[0]+x,c[1]+r*math.cos(q),c[2]+r*math.sin(q)))
            F.append(tuple(range(b,b+5)))
    obj(n+'PlateL',P,F,'plate',.003,.012); obj(n+'PlateR',[flip(p) for p in P],F,'plate',.003,.012)
def worn(name,base,bare,rough,wear,grime):
    m=bpy.data.materials[name]; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; ob=N.new('ShaderNodeNewGeometry').outputs['Position']
    def noise(sc,det=8,stretch=None):
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=det; t.inputs['Roughness'].default_value=.65
        if stretch: q=N.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=stretch; L.new(ob,q.inputs[0]); L.new(q.outputs[0],t.inputs['Vector'])
        else: L.new(ob,t.inputs['Vector'])
        return t.outputs[0]
    def ramp(x,a,c,lo=0,hi=1): r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value,r.inputs[2].default_value,r.inputs[3].default_value,r.inputs[4].default_value=a,c,lo,hi; L.new(x,r.inputs[0]); return r.outputs[0]
    def op(k,x,y):
        q=N.new('ShaderNodeMath'); q.operation=k; q.use_clamp=True
        for i,e in enumerate((x,y)):
            if isinstance(e,(int,float)): q.inputs[i].default_value=e
            else: L.new(e,q.inputs[i])
        return q.outputs[0]
    def mix(f,x,y):
        q=N.new('ShaderNodeMix'); q.data_type='RGBA'; L.new(f,q.inputs[0])
        for i,e in((6,x),(7,y)):
            if isinstance(e,tuple): q.inputs[i].default_value=(*e,1)
            else: L.new(e,q.inputs[i])
        return q.outputs[2]
    bv=N.new('ShaderNodeBevel'); bv.samples=6; bv.inputs[0].default_value=.012; g=N.new('ShaderNodeNewGeometry'); d=N.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(bv.outputs[0],d.inputs[0]); L.new(g.outputs['Normal'],d.inputs[1])
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=6; ao.inputs['Distance'].default_value=.16
    edge=op('MULTIPLY',ramp(d.outputs['Value'],.995,.90),ramp(noise(16),.42,.60)); chips=ramp(noise(34,10),.67,.71); scr=op('MULTIPLY',ramp(noise(9,4,(1.5,.35,26)),.66,.70),ramp(noise(3),.48,.62))
    bareM=op('MULTIPLY',op('MAXIMUM',op('MAXIMUM',edge,op('MULTIPLY',chips,.75)),op('MULTIPLY',scr,.6)),wear)
    dirt=op('MULTIPLY',op('MAXIMUM',ramp(ao.outputs['AO'],.80,.30),op('MULTIPLY',ramp(noise(4,9,(3,3,.6)),.50,.72),.55)),grime)
    sep=N.new('ShaderNodeSeparateXYZ'); L.new(ob,sep.inputs[0]); low=op('MULTIPLY',ramp(sep.outputs[2],.50,.08),ramp(noise(7),.35,.62)); dirt=op('MAXIMUM',dirt,op('MULTIPLY',low,.8*grime))
    tone=mix(ramp(noise(2.2),.35,.68),base,tuple(v*1.9 for v in base)); col=mix(dirt,mix(bareM,tone,bare),(.030,.021,.014)); L.new(col,b.inputs['Base Color'])
    L.new(op('SUBTRACT',.88,op('MULTIPLY',dirt,.8)),b.inputs['Metallic'])
    ro=op('ADD',ramp(noise(11),.3,.7,rough-.10,rough+.14),op('MULTIPLY',dirt,.4)); L.new(op('SUBTRACT',ro,op('MULTIPLY',bareM,.12)),b.inputs['Roughness'])
    h=op('SUBTRACT',op('MULTIPLY',noise(48),.35),op('MULTIPLY',bareM,.5)); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.35; u.inputs['Distance'].default_value=.004; L.new(h,u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
def area(at,sx,sy,e,c):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=sx,sy; l.energy=e; l.color=c; q=bpy.data.objects.new('a',l); q.location=at; q.rotation_euler=(V((0,0,.5))-V(at)).to_track_quat('-Z','Y').to_euler(); C.objects.link(q)
def finish(name,night=True,shots=None):
    out=ROOT+'/art/'+name; os.makedirs(out,exist_ok=True); dg=bpy.context.evaluated_depsgraph_get(); T=0; lo=V((9,9,9)); hi=-lo
    for o in C.objects:
        m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); T+=len(m.loop_triangles)
        for v in m.vertices: p=o.matrix_world@v.co; lo=V(map(min,lo,p)); hi=V(map(max,hi,p))
    print('>',name,'parts',len(C.objects),'tris',T,'size',[round(x,2) for x in hi-lo],'low',round(lo.z,3)); bpy.ops.wm.save_as_mainfile(filepath=out+'/'+name+'.blend')
    fast=os.environ.get('FAST'); S.render.engine='CYCLES'; S.cycles.samples=12 if fast else 64; S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y=(700,395) if fast else (1100,620); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; bg.inputs[0].default_value=(.10,.15,.20,1) if night else (.62,.72,.85,1); bg.inputs[1].default_value=.35 if night else .8
    g=mat('road_',(.018,.019,.021) if night else (.16,.155,.15),.3 if night else .7); d=bpy.data.meshes.new('g'); d.from_pydata([(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[],[(0,1,2,3)]); d.materials.append(g); C.objects.link(bpy.data.objects.new('road_',d))
    a,b=((.62,.80,1),(1,.72,.46)) if night else ((1,1,1),(1,.93,.82)); k=1 if night else 1.3
    area((0,0,5.5),1.6,7,300*k,a); area((6.5,-4,2.4),4.5,1.4,330*k,a); area((-6,3,2.6),4,1.2,420*k,b); area((3.5,7,3),4,1.2,300*k,b); area((-3.5,-7,2.2),3,1,160*k,b)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); C.objects.link(cam); S.camera=cam; f=max((hi.y-lo.y)/4.86,(hi.z-lo.z)/1.45,.6); z=(hi.z+lo.z)/2; P=[]
    for n,e,q in shots or (('front34',(4.6,-6.6,1.6),56),('rear34',(4.4,6.6,2.0),56),('side',(12,0,1.0),74),('front',(0,-9.5,1.1),74)):
        cam.location=(e[0]*f,e[1]*f,z+e[2]*f*.65); cam.rotation_euler=(V((0,(lo.y+hi.y)/2,z))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=q; cam.data.clip_end=300; S.render.filepath=f'{out}/{n}.png'; P.append(S.render.filepath); bpy.ops.render.render(write_still=True)
    subprocess.run(['ffmpeg','-v','error','-y',*[x for p in P for x in('-i',p)],'-filter_complex','[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack',out+'/sheet.png'],check=True); print('> sheet',out+'/sheet.png')
