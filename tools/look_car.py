# blender -b --python tools/look_car.py -- in.glb outprefix   prints size and parts, renders outside and wheel area
import bpy,sys,math,mathutils
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
M=[o for o in bpy.data.objects if o.type=='MESH']; T=0
P=[o.matrix_world@mathutils.Vector(c) for o in M for c in o.bound_box]; lo=mathutils.Vector([min(p[i] for p in P) for i in range(3)]); hi=mathutils.Vector([max(p[i] for p in P) for i in range(3)])
for o in M: o.data.calc_loop_triangles(); T+=len(o.data.loop_triangles)
print('INFO',a[0],'tris',T,'objects',len(M),'size',[round(x,3) for x in hi-lo],'lo',[round(x,2) for x in lo])
by={}
for o in M:
    for i,s in enumerate(o.material_slots):
        n=sum(1 for t in o.data.loop_triangles if t.material_index==i); m=s.material; tx=[x.image.name+str(tuple(x.image.size)) for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image] if m and m.use_nodes else []
        q=by.setdefault(m.name if m else '-',[0,set()]); q[0]+=n; q[1]|=set(tx)
for k,v in sorted(by.items(),key=lambda i:-i[1][0]): print('MAT',k,v[0],sorted(v[1])[:3],len(v[1]))
c=(lo+hi)/2; L=max(hi-lo); s=bpy.context.scene; s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version<(5,0,0) else 'BLENDER_EEVEE'
s.render.resolution_x,s.render.resolution_y=960,540; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.87,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=3; l.rotation_euler=(.8,.3,.6); s.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.clip_start=L*.002
V=mathutils.Vector; ax=0 if (hi-lo).x>(hi-lo).y else 1; f=V((1,0,0)) if ax==0 else V((0,1,0)); r=V((0,1,0)) if ax==0 else V((1,0,0)); u=V((0,0,1)); H=(hi-lo).z
def shot(n,e,t,lens): cam.location=e; cam.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; s.render.filepath=a[1]+n+'.png'; bpy.ops.render.render(write_still=True)
shot('A',c+f*L*.85+r*L*.6+u*H*.5,c,40); shot('B',c-f*L*.85-r*L*.6+u*H*.5,c,40)
for n,k in(('C',1),('D',-1)): shot(n,c+u*H*.25-f*L*.10*k,c+f*L*.3*k+u*H*.02,18)
