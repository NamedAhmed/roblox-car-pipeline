import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from real_kit import *
load('45cb0',length=4.285,turn=0,drop=[])
info()
def split_wheel():
    """tyre lettering is in the texture: drain its colour, and give the tyre and rim their own finish by radius"""
    m=bpy.data.materials['wheel']; t=m.node_tree; N=t.nodes; p=next(x for x in N if x.type=='BSDF_PRINCIPLED'); l=p.inputs['Base Color'].links
    src=l[0].from_socket if l else None
    ty=m.copy(); ty.name='tyre'; t=ty.node_tree; N=t.nodes; p=next(x for x in N if x.type=='BSDF_PRINCIPLED')
    if p.inputs['Base Color'].links:
        s=p.inputs['Base Color'].links[0].from_socket; h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.08; h.inputs['Value'].default_value=.55; t.links.new(s,h.inputs['Color']); t.links.new(h.outputs[0],p.inputs['Base Color'])
    tweak(['tyre'],Roughness=.85,Metallic=0)
    tweak(['wheel'],Roughness=.24,Metallic=1)
    for o in meshes():
        if o.data.materials[0].name!='wheel': continue
        lo,hi=box([o]); c=(lo+hi)/2; R=(hi.z-lo.z)/2; o.data.materials.append(ty); n=0
        for f in o.data.polygons:
            q=o.matrix_world@f.center
            if math.hypot(q.y-c.y,q.z-c.z)>R*.71: f.material_index=1; n+=1
        print('> wheel R',round(R,3),'tyre faces',n,len(o.data.polygons))
split_wheel()
paint(['Car_body'],(.24,.003,.005),flake=0,metal=0,rough=.3)
plastic(['Black_Parts'],(.014,.014,.015),.32)
glass(['Glasswindow'])
chrome(['Chrome_Parts'])
plastic(['Pure_Black'],(.012,.012,.013),.7)
finish('rx7')
