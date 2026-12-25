"""Real cars: load a licensed model, stand it on the road at its true size, repaint it, take pictures.
Use from tools/real/<name>.py:
    import sys; sys.path.insert(0,'tools'); from real_kit import *
    load('94591',length=4.605,turn=0)     # turn in degrees so the nose faces -Y
    info()                                 # prints every material: triangles, colour, textures
    paint(['Body'],(r,g,b),flake=.3)       # car paint with clear coat. also glass, chrome, metal, rubber, plastic, leather, lamp, light
    hide(['Plane.003'])                    # objects by exact name
    finish('huayra')
"""
import bpy,sys,os,math,json,subprocess
from mathutils import Vector as V, Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
S=None
def meshes(): return [o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('road_') and not o.hide_render]
def box(L=None):
    lo=V((1e9,)*3); hi=-lo
    for o in L or meshes():
        for c in o.bound_box:
            p=o.matrix_world@V(c); lo=V(map(min,lo,p)); hi=V(map(max,hi,p))
    return lo,hi
def load(uid,length,turn=0,drop=()):
    """drop: exact names of stray objects (ground planes, stands) removed before measuring"""
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/art/src/{uid}.glb'); S=bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        m=o.matrix_world.copy(); o.parent=None; o.matrix_world=m
    for o in [o for o in bpy.data.objects if o.type!='MESH' or o.name in drop]: bpy.data.objects.remove(o)
    fit(length,turn)
def fit(length,turn=0):
    R=Matrix.Rotation(math.radians(turn),4,'Z')
    for o in meshes(): o.matrix_world=R@o.matrix_world
    bpy.context.view_layer.update(); lo,hi=box(); k=length/(hi.y-lo.y); c=(lo+hi)/2; M=Matrix.Scale(k,4)@Matrix.Translation(-V((c.x,c.y,lo.z)))
    for o in meshes(): o.matrix_world=M@o.matrix_world
    bpy.context.view_layer.update(); lo,hi=box(); print('> size W L H',[round(x,3) for x in hi-lo])
def info():
    by={}
    for o in meshes():
        o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:
            m=o.material_slots[t.material_index].material if o.material_slots else None; q=by.setdefault(m.name if m else '-',[0,set()]); q[0]+=1; q[1].add(o.name)
    for k,(n,obs) in sorted(by.items(),key=lambda i:-i[1][0]):
        m=bpy.data.materials.get(k); p=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if m else None
        tx=[x.image.name for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image] if m else []
        c=[round(x,2) for x in p.inputs['Base Color'].default_value[:3]] if p else None
        print('> MAT',repr(k),n,'col',c,'rough',round(p.inputs['Roughness'].default_value,2) if p else None,'metal',round(p.inputs['Metallic'].default_value,2) if p else None,'tex',tx[:3],'objs',sorted(obs)[:4],len(obs))
def _new(m):
    m=bpy.data.materials[m]; m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); p=t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(p.outputs[0],o.inputs[0]); return m,t,p
def _set(p,**k):
    for a,b in k.items(): p.inputs[a.replace('_',' ')].default_value=b
def paint(names,c,flake=.3,rough=.32,metal=.55):
    """clear-coated car paint. solid colours: flake=0, metal=0"""
    for n in names:
        m,t,p=_new(n); _set(p,Base_Color=(*c,1),Metallic=metal,Roughness=rough,Coat_Weight=1,Coat_Roughness=.025)
        if flake:
            N=t.nodes; g=N.new('ShaderNodeTexCoord'); v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1500; nm=N.new('ShaderNodeNormalMap'); nm.space='OBJECT'; nm.inputs['Strength'].default_value=flake*.35
            t.links.new(g.outputs['Object'],v.inputs['Vector']); t.links.new(v.outputs['Color'],nm.inputs['Color']); t.links.new(nm.outputs[0],p.inputs['Normal'])
def pbr(names,c,rough=.5,metal=0,**k):
    for n in names: m,t,p=_new(n); _set(p,Base_Color=(*c,1),Roughness=rough,Metallic=metal,**k)
def chrome(names,c=(.86,.87,.88),rough=.06): pbr(names,c,rough,1)
def metal(names,c=(.45,.46,.48),rough=.28): pbr(names,c,rough,1)
def rubber(names,c=(.018,.018,.019)): pbr(names,c,.82)
def plastic(names,c=(.022,.022,.024),rough=.48): pbr(names,c,rough)
def leather(names,c=(.05,.045,.04)): pbr(names,c,.55)
def light(names,c=(1,.95,.86),e=4): pbr(names,c,.3,Emission_Color=(*c,1),Emission_Strength=e)
def glass(names,tint=(.05,.06,.06),clear=.72):
    """thin window glass: see-through mixed with a mirror layer, safe for one-sided panes"""
    for n in names:
        m,t,p=_new(n); N=t.nodes; o=next(x for x in N if x.type=='OUTPUT_MATERIAL'); N.remove(p); a=N.new('ShaderNodeBsdfTransparent'); q=clear+(1-clear)*.2; a.inputs[0].default_value=(*[min(1,q+x) for x in tint],1); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.01; f=N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.22; x=N.new('ShaderNodeMixShader'); t.links.new(f.outputs['Fresnel'],x.inputs[0]); t.links.new(a.outputs[0],x.inputs[1]); t.links.new(g.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0])
def lamp(names,c=(1,1,1)):
    """clear or coloured lamp cover, e.g. (.8,.02,.01) for a tail lamp"""
    for n in names: m,t,p=_new(n); _set(p,Base_Color=(*c,1),Roughness=.03,Transmission_Weight=.95,IOR=1.25)
def tweak(names,**k):
    """keep the textures, change numbers only: tweak(['Tyre'],Roughness=.8)"""
    for n in names:
        p=next(x for x in bpy.data.materials[n].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        for a,b in k.items():
            i=p.inputs[a.replace('_',' ')]
            for l in list(i.links): bpy.data.materials[n].node_tree.links.remove(l)
            i.default_value=b
def hide(names):
    for n in names: bpy.data.objects[n].hide_render=True
def smooth(angle=35,names=None):
    for o in meshes():
        if names is None or o.name in names:
            bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
def assign(objs,mat):
    """give whole objects a new material called mat (made if missing), then style it with paint, metal, ..."""
    m=bpy.data.materials.get(mat) or bpy.data.materials.new(mat); m.use_nodes=True
    for n in objs: d=bpy.data.objects[n].data; d.materials.clear(); d.materials.append(m)
def stage(sun=20,strength=.85):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; t=w.node_tree; e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(ROOT+'/art/ground/qwantani_late_afternoon_puresky.hdr'); m=t.nodes.new('ShaderNodeMapping'); g=t.nodes.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value[2]=math.radians(sun); b=t.nodes['Background']; b.inputs[1].default_value=strength
    t.links.new(g.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],b.inputs[0])
    d=bpy.data.meshes.new('road_'); d.from_pydata([(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('road_',d); S.collection.objects.link(o); q=bpy.data.materials.new('road_'); d.materials.append(q); m,t,p=_new('road_'); N=t.nodes; g=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=140; a.inputs['Detail'].default_value=6; c=N.new('ShaderNodeTexNoise'); c.inputs['Scale'].default_value=.6; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.035,.035,.037,1); r.color_ramp.elements[1].color=(.13,.128,.122,1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.75; h=N.new('ShaderNodeBump'); h.inputs['Strength'].default_value=.35; h.inputs['Distance'].default_value=.004; k=N.new('ShaderNodeMapRange'); k.inputs['To Min'].default_value=.55; k.inputs['To Max'].default_value=.85
    for x in(a,c): t.links.new(g.outputs['Object'],x.inputs['Vector'])
    t.links.new(a.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Base Color']); t.links.new(a.outputs[0],h.inputs['Height']); t.links.new(h.outputs[0],p.inputs['Normal']); t.links.new(c.outputs[0],k.inputs[0]); t.links.new(k.outputs[0],p.inputs['Roughness'])
def finish(name,sun=20,extra=None):
    """extra: more shots {name:(camera xyz, target xyz, lens)}, metres"""
    out=f'{ROOT}/art/real/{name}'; os.makedirs(out,exist_ok=True); lo,hi=box(); T=0
    for o in meshes(): o.data.calc_loop_triangles(); T+=len(o.data.loop_triangles)
    print('>',name,'objects',len(meshes()),'tris',T,'mats',len({s.material.name for o in meshes() for s in o.material_slots if s.material}),'size W L H',[round(x,2) for x in hi-lo]); stage(sun)
    fast=os.environ.get('FAST'); S.render.engine='CYCLES'; S.cycles.samples=16 if fast else 96; S.cycles.use_denoising=True; S.cycles.max_bounces=10; S.cycles.transparent_max_bounces=24; S.render.threads_mode='FIXED'; S.render.threads=8
    if not os.environ.get('CPU'):
        try:
            p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='HIP'; p.get_devices()
            for d in p.devices: d.use=d.type=='HIP'
            if any(d.use for d in p.devices): S.cycles.device='GPU'
        except Exception as e: print('> cpu',e)
    S.render.resolution_x,S.render.resolution_y=(720,405) if fast else (1600,900); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_start=.02; cam.data.clip_end=900; f=max((hi.y-lo.y)/4.6,(hi.z-lo.z)/1.5); z=(hi.z-lo.z)*.46
    P={'front34':((4.3*f,-6.4*f,1.25*f),(0,-.1,z),52),'rear34':((-4.2*f,6.4*f,1.5*f),(0,.1,z),52),'side':((12*f,0,.95*f),(0,0,z),82),'close':((1.9*f,-3.6*f,.95*f),(.3*f,-1.2*f,z),50)}; P.update(extra or {})
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{out}/{name}.blend')
    only=os.environ.get('ONLY'); F=[]
    for n,(e,t,q) in P.items():
        if only and n not in only.split(','): continue
        cam.location=e; cam.rotation_euler=(V(t)-V(e)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=q; S.render.filepath=f'{out}/{n}.png'; bpy.ops.render.render(write_still=True); F.append(S.render.filepath)
    if not only:
        subprocess.run(['ffmpeg','-v','error','-y',*[x for p in F[:4] for x in('-i',p)],'-filter_complex','[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack,scale=1440:-1',out+'/sheet.jpg'],check=True); print('> sheet',out+'/sheet.jpg')
