import bpy,sys,os,re,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for n in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=f'{R}/art/{n}/{n}.blend'); d=collections.OrderedDict()
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE'):
            k=re.sub(r'\d+(?=[LR]?$)|\.\d+$','#',o.name); m=','.join(s.material.name for s in o.material_slots if s.material); d.setdefault((k,m),[0])[0]+=1
    print('>',n,'|',' '.join(f'{k}[{m}]'+(f'x{c[0]}' if c[0]>1 else '') for (k,m),c in d.items()))
    print('> mats',n,[(m.name,m.users,[round(x,2) for x in m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]],'linked' if m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links else '') for m in bpy.data.materials if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes and m.users])
