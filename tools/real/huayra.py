import sys; sys.path.insert(0,'tools'); from real_kit import *
load('94591',length=4.605,turn=0)
RED=(.30,.006,.010)
def base(m):
    """the atlas picture feeding the colour of material m"""
    p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); n=p.inputs['Base Color'].links[0].from_node
    while n.type!='TEX_IMAGE': n=[k for k in n.inputs if k.links][0].links[0].from_node
    return p,n
def body(name,c=RED,metal=.55):
    """atlas used only as a mask: silver -> clean red paint, black -> carbon twill, red -> lamp"""
    m=bpy.data.materials[name]; t=m.node_tree; N=t.nodes; L=t.links; p,img=base(m)
    for k in('Base Color','Roughness','Metallic','Alpha'):
        for l in list(p.inputs[k].links): L.remove(l)
    def math_(op,a,b):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,x in enumerate((a,b)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    def mix(f,a,b):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'; L.new(f,n.inputs[0])
        for i,x in((6,a),(7,b)):
            if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
            else: L.new(x,n.inputs[i])
        return n.outputs[2]
    s=N.new('ShaderNodeSeparateColor'); L.new(img.outputs['Color'],s.inputs[0]); r,g=s.outputs[0],s.outputs[1]
    pm=math_('GREATER_THAN',g,.47); red=math_('GREATER_THAN',math_('SUBTRACT',r,g),.12)
    geo=N.new('ShaderNodeNewGeometry'); ck=N.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value=170; ck.inputs[1].default_value=(.003,.003,.0035,1); ck.inputs[2].default_value=(.013,.013,.0145,1); L.new(geo.outputs['Position'],ck.inputs[0])
    L.new(mix(red,mix(pm,ck.outputs[0],c),(.6,.01,.008)),p.inputs['Base Color'])
    L.new(math_('MULTIPLY',pm,metal),p.inputs['Metallic']); p.inputs['Roughness'].default_value=.32
    _k={'Coat Weight':1,'Coat Roughness':.025,'Alpha':1,'Emission Color':(1,.02,.01,1)}
    for k,v in _k.items(): p.inputs[k].default_value=v
    L.new(math_('MULTIPLY',red,.8),p.inputs['Emission Strength'])
body('back',(.6,.6,.62),1)  # exhaust tips stay bare metal
for n in('mainbody','main_body1','backlight','backmirrorbody'): body(n)
# window atlas: grey = pane (see-through), black = gloss surround
m=bpy.data.materials['window']; p,img=base(m); im=img.image; t0=m.node_tree
uv=None; glass(['window']); t=m.node_tree; N=t.nodes; L=t.links
o=next(x for x in N if x.type=='OUTPUT_MATERIAL'); g=o.inputs[0].links[0].from_socket
i=N.new('ShaderNodeTexImage'); i.image=im; gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.08; L.new(i.outputs[0],gt.inputs[0])
b=N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.01,.01,.011,1); b.inputs['Roughness'].default_value=.2; b.inputs['Coat Weight'].default_value=1
x=N.new('ShaderNodeMixShader'); L.new(gt.outputs[0],x.inputs[0]); L.new(b.outputs[0],x.inputs[1]); L.new(g,x.inputs[2]); L.new(x.outputs[0],o.inputs[0])
chrome(['huayra','pagani'],rough=.12)
finish('huayra')
