# blender -b --python tools/split_car.py -- asti   cuts a car into parts from the settings block below. One more car = one more block here and one in split_bring.py.
import sys,os; H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); sys.path.insert(0,H)
from split import *
LR=lambda x:'L' if x>0 else 'R'
# glb: meshes named role__look. turn: the file faces the other way. carve: panels cut out of the main shell, each a list of planes (point, direction to the inside).
# doors: name -> from, to along the car. part(role, look, middle, low, high) -> part of a loose piece. shell: smallest triangle count of the main shell.
def asti(role,look,c,l,h):
    x,y,z=abs(c[0]),c[1],c[2]; s=LR(c[0]); long=h[1]-l[1]
    if role in('Head',): return 'Head'+s
    if role in('Tail','Turn','Rev'): return 'Tail'+s
    if role=='Glass': return 'Windscreen' if y<-.8 and x<1 else 'WindowBack' if x<1 else 'WindowF'+s if y<.5 else 'WindowR'+s if y<3 else 'DoorR'+s
    if role.startswith('Wheel') or 'Interior' in look: return ''
    if h[0]-l[0]>4 and long>6: return ''
    if y>4.2 and l[2]>2.05: return 'Boot' if x<1.9 or z>4 else ''
    if role=='Paint' and y>5.5: return 'BumperR'
    if y<-6.4 and h[2]<2: return 'BumperF'
    if x<2 and -6.3<y<-3 and l[2]>2.6 and h[0]-l[0]<3: return 'Bonnet'
    if x>1.9 and z>1.9 and long<4: return 'DoorF'+s if -2.65<y<1 else 'DoorR'+s if 1<=y<4.2 else ''
    return ''
CARS=dict(asti=dict(glb=H+'/../../DrivingLab2/art/cars/asti.glb',turn=True,out=H+'/../art/asti/',part=asti,shell=2000,card=1.95,doors=dict(F=(-2.58,1.06),R=(1.07,4.37)),sill=(1.0,3.05),
    carve=dict(Bonnet=[((0,-6.62,0),(0,1,0)),((0,-2.95,0),(0,-1,0)),((2.4,0,0),(-1,0,0)),((-2.4,0,0),(1,0,0)),((0,0,2.45),(0,0,1))],
        Boot=[((0,4.45,0),(0,1,0)),((0,0,2.08),(0,0,1)),((2.2,0,3.3),(-1.35,0,-.42)),((-2.2,0,3.3),(1.35,0,-.42)),((0,0,4.62),(0,0,-1))],
        BumperF=[((0,-5.3,0),(0,-1,0)),((0,0,1.98),(0,0,-1))]),
    under=[((-2.4,-6.4,1.7),(2.4,-2.95,1.75)),((-1.1,-5.9,1.7),(1.1,-3.6,2.25))]))
def main(n):
    C=CARS[n]; os.makedirs(C['out'],exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=C['glb']); G={}; at={}
    def put(k,s):
        if s is not None and len(s[0]): G[k]=join(G.get(k),s)
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        s=soup(o); role,look=o.name.split('__',1); f=np.array([-1,-1,1.]) if C['turn'] else 1; s=(s[0]*f,s[1]*f,s[2]); key=role[:4]+look; p=s[0].reshape(-1,3); at[key]=((p.min(0)+p.max(0))/2).tolist()
        g=isles(s); lo,hi=boxes(s,g)
        for i,t in enumerate(np.unique(g,return_index=True)[1]):
            q=pick(s,g==i); a,b=lo[t],hi[t]
            if role=='Paint' and len(q[0])>C['shell']:
                for part,planes in C['carve'].items():
                    inn=q; out=None
                    for pt,d in planes:
                        if inn is None: break
                        inn,x=cut(inn,pt,d); out=join(out,x)
                    print(part,0 if inn is None else tris(inn)); q=out; put((part,role,key),inn)
                    if part!='BumperF' and inn is not None: put((part,role,key),back(inn,.05))
                main_shell=q; put(('',role,key),q); continue
            if 'Interior' in look and len(q[0])>900: # the cards on the doors go with the doors
                m=q[0].mean(1); left=np.ones(len(m),bool)
                for d,(y0,y1) in C['doors'].items():
                    for sx in(1,-1): w=(m[:,0]*sx>C['card'])&(m[:,1]>y0)&(m[:,1]<y1)&(m[:,2]<3.3)&(m[:,2]>1.2)&((abs(q[1][:,0,0])>.3)|(m[:,2]>1.6))&(q[0][...,1].max(1)<y1+.3)&(q[0][...,1].min(1)>y0-.3); put(('Door'+d+LR(sx),'Trim',key),pick(q,w)); left&=~w
                q=pick(q,left)
            put((C['part'](role,look,(a+b)/2,a,b),role,key),q)
    paint=next(k[2] for k in G if k[1]=='Paint'); z0,z1=C['sill']
    for d,(y0,y1) in C['doors'].items():
        for sx in(1,-1):
            mid=np.array([sx*2.4,(y0+y1)/2,2.]); flat=lambda x:lambda p:np.stack([np.where(p[:,0]*sx>x,sx*x,p[:,0]),p[:,1],p[:,2]],1)
            D=G[('Door'+d+LR(sx),'Paint',paint)]; r=rim(D,lambda a,b:np.minimum(a[:,2],b[:,2])<z1); put(('Door'+d+LR(sx),'Paint',paint),fold(r,flat(2.35),lambda q:q-mid))
            zs=np.linspace(z0,z1,5); edge=lambda y:[(sx*np.interp(z,(z0,2.2,z1),(2.5,2.78,2.5)),y,z) for z in zs] # pillars and sill
            for y in(y0-.03,y1+.03):
                e=np.array([[p,q] for p,q in zip(edge(y),edge(y)[1:])]); put(('','Paint',paint),fold(e,flat(1.95),mid))
            put(('','Paint',paint),fold(np.array([[(sx*2.55,y0,z0),(sx*2.55,y1,z0)]]),flat(1.95),mid))
    for lo,hi in C['under']:
        a,b=np.array(lo),np.array(hi); v=[a+(b-a)*[i&1,i>>1&1,i>>2] for i in range(8)]; T=[v[i] for q in((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)) for i in(q[0],q[1],q[2],q[0],q[2],q[3])]; put(('','Under','filler'),faces(T))
    save(G,at,C['out'],n)
main(sys.argv[sys.argv.index('--')+1])
