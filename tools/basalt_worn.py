# Worn metal look for art/basalt/basalt.blend, and night pictures. blender -b --python tools/basalt_worn.py -- art/basalt
# Edge wear and grime come from geometry, so the same nodes can be baked into one texture set later.
import bpy,sys,math,mathutils
V=mathutils.Vector; out=sys.argv[sys.argv.index('--')+1]; bpy.ops.wm.open_mainfile(filepath=out+'/basalt.blend'); S=bpy.context.scene; C=S.collection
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
worn('plate',(.030,.032,.036),(.42,.40,.37),.36,1,1); worn('metal',(.10,.085,.07),(.45,.40,.34),.34,.9,1); worn('dark',(.012,.012,.014),(.16,.15,.14),.5,.5,1)
S.render.engine='CYCLES'; S.cycles.samples=72; S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y=1100,620; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.10,.15,.20,1); W.node_tree.nodes['Background'].inputs[1].default_value=.35
g=bpy.data.materials.new('road'); g.use_nodes=True; N,L=g.node_tree.nodes,g.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.018,.019,.021,1); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.9; t.inputs['Detail'].default_value=6; o=N.new('ShaderNodeNewGeometry'); L.new(o.outputs['Position'],t.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value,r.inputs[2].default_value,r.inputs[3].default_value,r.inputs[4].default_value=.45,.6,.09,.5; L.new(t.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
d=bpy.data.meshes.new('g'); d.from_pydata([(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[],[(0,1,2,3)]); d.materials.append(g); C.objects.link(bpy.data.objects.new('road',d))
def area(at,sx,sy,e,c):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=sx,sy; l.energy=e; l.color=c; q=bpy.data.objects.new('a',l); q.location=at; q.rotation_euler=(V((0,0,.5))-V(at)).to_track_quat('-Z','Y').to_euler(); C.objects.link(q)
cool,warm=(.62,.80,1),(1,.72,.46)
area((0,0,5.5),1.6,7,300,cool); area((6.5,-4,2.4),4.5,1.4,330,cool); area((-6,3,2.6),4,1.2,420,warm); area((3.5,7,3),4,1.2,300,warm); area((-3.5,-7,2.2),3,1,160,warm)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); C.objects.link(cam); S.camera=cam
for n,e,t,z in(('w_front34',(4.6,-6.6,1.5),(0,-.10,.52),60),('w_rear34',(4.4,6.6,1.9),(0,.15,.54),60),('w_side',(12,0,1.0),(0,-.05,.56),78),('w_close',(3.1,-3.6,1.05),(.75,-1.1,.55),62)):
    cam.location=e; cam.rotation_euler=(V(t)-V(e)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=z; S.render.filepath=f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
print('> worn done')
