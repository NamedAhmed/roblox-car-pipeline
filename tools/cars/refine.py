from looks import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def xyz(p): return p[:,[0,2,1]]*[1,-1,1]/3.57
def game(p): return (np.asarray(p)[:,[0,2,1]]*[1,1,-1]*3.57).astype('f4')

def groups(a,f,field='POSITION'):
    v=np.unique(a[field].round(4 if field=='POSITION' else 6),axis=0,return_inverse=True)[1].ravel()
    i=v[f].ravel(); j=v[f[:,[1,2,0]]].ravel()
    g=coo_matrix((np.ones(len(i)),(i,j)),shape=(v.max()+1,)*2)
    label=connected_components(g,directed=False)[1][v[f[:,0]]]
    order=label.argsort()
    return np.split(order,np.flatnonzero(np.diff(label[order]))+1)

def inspect(n,expr):
    m=Model(n)
    for k,(a,f) in m.geo.items():
        if '_x_' not in k or 'Wheel' in k:continue
        p=xyz(a['POSITION'])
        for i,ix in enumerate(groups(a,f)):
            q=p[f[ix]].reshape(-1,3)
            (x,y,z),(X,Y,Z)=q.min(0),q.max(0)
            if eval(expr): print(k[len(n)+1:],i,len(ix),*np.round([[x,y,z],[X,Y,Z]],3))


# Only fixed trim may occlude other fixed trim. Require substantial cover
# at the corners and interior in every direction before removing a triangle.
@njit
def cover(q,score,res):
    zb=np.full((res,res),-1.e6)
    for a,b,c in q:
        x1,y1=b[0]-a[0],b[1]-a[1]
        x2,y2=c[0]-a[0],c[1]-a[1]
        det=x1*y2-x2*y1
        if abs(det)<1.e-7: continue
        for y in range(int(min(a[1],b[1],c[1])),1+int(max(a[1],b[1],c[1]))):
            for x in range(int(min(a[0],b[0],c[0])),1+int(max(a[0],b[0],c[0]))):
                r=((x-a[0])*y2-(y-a[1])*x2)/det
                s=((y-a[1])*x1-(x-a[0])*y1)/det
                t=1-r-s
                if min(r,s,t)<0: continue
                zb[y,x]=max(zb[y,x],a[2]*t+b[2]*r+c[2]*s)
    for i in range(len(q)):
        if score[i]<=0:continue
        for j in range(7):
            gap=1.e5
            for k in range(3):
                if j<3:v=q[i,j,k]
                elif j<6:v=.5*(q[i,j-3,k]+q[i,(j-2)%3,k])
                else:v=(q[i,0,k]+q[i,1,k]+q[i,2,k])/3
                if k==0:x=round(v)
                elif k==1:y=round(v)
                else:gap=zb[y,x]-v
            score[i]=min(score[i],gap)

def savings(m):
    keys=[k for k in m.geo if '_Trim_x_' in k]
    t=np.vstack([xyz(a['POSITION'])[f] for k in keys for a,f in [m.geo[k]]])
    score=np.full(len(t),1.e6)
    for i in range(64):
        h=(i+.5)/32-1
        r=np.sqrt(1-h*h)
        eye=np.array([r*np.cos(i*2.4),r*np.sin(i*2.4),h])
        right=np.cross([0,0,1],eye);right/=np.linalg.norm(right)
        q=t@np.stack([right,np.cross(right,eye),eye],1)
        q-=q.min((0,1))
        q[:,:,:2]*=1276/q[:,:,:2].max()
        cover(q+1,score,1280)
    return keys,score

def trim(m,keys,score,count):
    start=0
    for k in keys:
        a,f=m.geo[k]
        q=score[start:start+len(f)]
        start+=len(f)
        mask=q>.012
        print(k,'buried',mask.sum())
        m.geo[k]=a,f[~mask]

def compact(m):
    for k,(a,f) in m.geo.items():
        if 'Wheel' in k or '_Mid' in k: continue
        ids,inv=np.unique(f,return_inverse=True)
        m.geo[k]={field:v[ids] for field,v in a.items()},inv.reshape(-1,3).astype('i4')

def save(m):
    # Rebuild the same uncompressed glTF layout, preserving node pivots,
    # accessor types, paint roles, wheel positions and all named components.
    j=m.j
    nodes={v['name']:v for v in j['nodes']}
    j.update(nodes=[],meshes=[],accessors=[],bufferViews=[])
    data=bytearray()
    def put(v,kind):
        v=np.ascontiguousarray(v)
        data.extend(bytes(-len(data)%4))
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=v.nbytes))
        data.extend(v.tobytes())
        ac=dict(bufferView=len(j['bufferViews'])-1,componentType={'f':5126,'H':5123,'I':5125,'B':5121}[v.dtype.char],count=len(v),type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[v.shape[1]])
        if kind=='POSITION':ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        if kind=='COLOR_0':ac.update(normalized=True)
        j['accessors'].append(ac)
        return len(j['accessors'])-1
    for k,(a,f) in m.geo.items():
        part=m.parts[k]
        p=a['POSITION']
        node=nodes.get(k,dict(name=k))
        if 'Wheel' not in k and '_Mid' not in k:
            lo,hi=p.min(0),p.max(0)
            c=(lo+hi)/2
            node['translation']=c.tolist()
            part.update(c=[round(float(x),4) for x in (c[0],-c[2],c[1])],s=[round(float(x),4) for x in (hi-lo)[[0,2,1]]])
        node['mesh']=len(j['nodes'])
        j['nodes'].append(node)
        part['t']=len(f)
        attrs={field:put(v if field!='POSITION' else v-np.array(node.get('translation',[0]*3),'f4'),field) for field,v in a.items()}
        prim=dict(attributes=attrs,indices=put(f.reshape(-1,1).astype('u2' if len(p)<65535 else 'u4'),'idx'))
        j['meshes'].append(dict(name=k,primitives=[prim]))
    j['scenes'][0]['nodes']=list(range(len(j['nodes'])))
    data.extend(bytes(-len(data)%4))
    j['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(j,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    b=struct.pack('<4sIIII',b'glTF',2,len(js)+len(data)+28,len(js),0x4e4f534a)+js+struct.pack('<II',len(data),0x004e4942)+data
    (A/m.n/(m.n+'.glb')).write_bytes(b)
    (A/m.n/'parts.json').write_text(json.dumps(m.meta,indent=0))


def simplify(m,target):
    # Collapse only short edges within a smooth patch. Split UV vertices
    # follow the same geometric endpoint. Reject flips and hard corners.
    for k in [k for k in m.geo if '_Trim_x_' in k]:
        if target<=0:break
        a,f=m.geo[k]
        pos=a['POSITION']
        p,ids=np.unique(pos.round(5),axis=0,return_inverse=True)
        ids=ids.ravel()
        tri=ids[f]
        near=[set() for _ in p]
        for i,t in enumerate(tri):
            for j in t: near[j].add(i)
        def normals(q):
            n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
            return n/np.maximum(1e-10,np.linalg.norm(n,axis=1)[:,None])
        old=normals(p[tri])
        E=np.unique(np.sort(np.stack([tri,np.roll(tri,1,1)],2).reshape(-1,2),axis=1),axis=0)
        dist=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)/3.57
        locked=set()
        keep=np.ones(len(f),bool)
        for e in dist.argsort():
            if target<=0 or dist[e]>.05: break
            u,v=E[e]
            if u in locked or v in locked:continue
            both=near[u]&near[v]
            if len(both)!=2: continue
            if len(set(tri[list(near[u])].flat)&set(tri[list(near[v])].flat))!=4: continue
            for x,y in [(u,v),(v,u)]:
                idx=list(near[x]-both)
                if len(idx)<2:continue
                # Closed fan only. Do not shorten a boundary or bridge a gap.
                if len(set(tri[list(near[x])].flat))!=len(near[x])+1:continue
                if np.max(abs(old[list(near[x])]@(p[x]-p[y])))>.005:continue
                q=tri[idx].copy();q[q==x]=y
                if np.min(np.sum(normals(p[q])*old[idx],axis=1))<.945:continue
                pos[ids==x]=pos[np.argmax(ids==y)]
                locked.update(tri[list(near[x]|near[y])].flat)
                keep[list(both)]=False
                target-=2
                break
        m.geo[k]=a,f[keep]
    if target>0:raise ValueError(f'need {target} more triangles')

@njit
def layout(sizes):
    # Best-fit shelves, tallest charts first.
    shelves=np.zeros((2048,3),np.int32)
    xy=np.zeros_like(sizes)
    count=0
    bottom=0
    for i in range(len(sizes)):
        w,h=sizes[i]
        if w>2048:return xy,9999
        best=-1;cost=1.e9
        for j in range(count):
            if shelves[j,0]+w<=2048 and shelves[j,1]>=h:
                c=(shelves[j,1]-h)*1000+2048-shelves[j,0]-w
                if c<cost:best=j;cost=c
        if best==-1:
            if bottom+h>2048:return xy,9999
            best=count
            shelves[count,1]=h
            shelves[count,2]=bottom
            bottom+=h
            count+=1
        xy[i,0]=shelves[best,0]
        xy[i,1]=shelves[best,2]
        shelves[best,0]+=w
    return xy,bottom

SWATCH=[(24,27,32),(44,49,55),(78,85,91),(158,164,164),(210,137,51),(123,22,16),(211,210,183),(12,14,18),(45,28,24),(117,85,62),(85,47,33),(20,50,51)]
def pack(m):
    import cv2
    charts=[]
    for k,(a,f) in m.geo.items():
        at=m.parts[k]['atlas']
        if not at:continue
        uv=a['TEXCOORD_0']
        for ix in groups(a,f,'TEXCOORD_0'):
            idx=np.unique(f[ix])
            b=uv[idx]
            if b[0,0]<-1:continue
            lo=b.min(0);span=np.ptp(b,0)
            weight=.52 if at=='wheel' else 1.
            if any(x in k for x in ['Door','Bonnet','Boot','PlateR','PlateF','Bumper']):weight=1.32
            elif at=='body' and np.prod(span)>.002:weight=1.15
            charts.append((k,idx,lo,span,weight,at))
    # Reserve a strip for procedural trim materials.
    dims=np.array([c[3]*2048*c[4] for c in charts])
    low,high=.1,1.8
    for _ in range(12):
        mid=(low+high)/2
        sizes=np.ceil(dims*mid).astype('i4')+6
        order=np.argsort(-sizes[:,1],kind='stable')
        xy,bottom=layout(sizes[order])
        if bottom>2016:high=mid
        else:low=mid;best=xy[np.argsort(order)],sizes
    xy,sizes=best
    print('atlas scale',round(low,3),len(charts),flush=True)
    # Filter all three maps identically. Keep gutters from the original bake.
    dest=np.zeros((2048,2048,5),np.uint8)
    for at in ('body','wheel'):
        source=np.dstack([np.array(Image.open(m.path(at,ch)).convert('RGB' if ch=='C' else 'L')) for ch in 'CRM'])
        # Reduce aliasing in dense spoke and tread charts at the new scale.
        # Restore local contrast on baked panels without lifting the paint.
        if at=='wheel':
            source=cv2.GaussianBlur(source,(3,3),.57)
        else:
            rgb=source[:,:,:3].copy()
            blur=cv2.GaussianBlur(rgb,(7,7),1.35)
            source[:,:,:3]=cv2.addWeighted(rgb,1.30,blur,-.30,0)
        for i,(k,idx,lo,span,weight,src) in enumerate(charts):
            if src!=at:continue
            x,y=xy[i];w,h=sizes[i];scale=low*weight
            uv=m.geo[k][0]['TEXCOORD_0']
            uv[idx]=(uv[idx]-lo)*scale+(xy[i]+3)/2048
            xx,yy=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
            xx=(xx-2.5)/scale+lo[0]*2048-.5
            yy=(yy-2.5)/scale+lo[1]*2048-.5
            dest[y:y+h,x:x+w]=cv2.remap(source,xx,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    for i,col in enumerate(SWATCH):
        dest[2016:,i*32:i*32+32]=[*col,180 if i in (0,1,7) else 92,16 if i in (0,7) else 175]
    for k,(a,f) in m.geo.items():
        if not m.parts[k]['atlas']:continue
        m.parts[k]['atlas']='body'
        uv=a['TEXCOORD_0'];mask=uv[:,0]<-1
        uv[mask,0]=(-uv[mask,0]-2+.5)/64
        uv[mask,1]=2032/2048
        assert uv.min()>=0 and uv.max()<=1
    for ch,im in zip('CRM',[dest[:,:,:3],dest[:,:,3],dest[:,:,4]]):
        Image.fromarray(im).convert('RGB').save(UP/f'{m.n}_body_{ch}.png')


def panel(m,rows,shade=0,name='Trim_x_0',pair=False):
    k=m.n+'_'+name
    if k not in m.geo:
        role,part,_=name.split('_')
        m.parts[k]=dict(role=role,part=part,atlas='' if role in ('Paint','Chrome') else 'body')
        a={key:np.empty((0,size),'f4') for key,size in [('NORMAL',3),('POSITION',3),('TEXCOORD_0',2)]}
        f=np.empty((0,3),'i4')
    else:a,f=m.geo[k]
    rows=np.array(rows)
    if pair:
        panel(m,rows[:,::-1]*[-1,1,1],shade,name)
        a,f=m.geo[k]
    w=rows.shape[1]
    p=game(rows.reshape(-1,3))
    faces=np.array([t for i in range(len(rows)-1) for j in range(w-1) for b in [i*w+j] for t in [(b,b+1,b+w+1),(b,b+w+1,b+w)]],'i4')
    q=p[faces]
    normal=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    nn=np.zeros_like(p)
    for idx in faces.T:np.add.at(nn,idx,normal)
    nn/=np.maximum(np.linalg.norm(nn,axis=1)[:,None],1.e-10)
    uv=np.tile([-2-shade if m.parts[k]['atlas'] else 0,0],(len(p),1)).astype('f4')
    data=dict(POSITION=p,NORMAL=nn,TEXCOORD_0=uv)
    if 'COLOR_0' in a:data['COLOR_0']=np.full((len(p),4),65535,'u2')
    m.geo[k]={field:np.vstack([v,data[field]]) for field,v in a.items()},np.vstack([f,faces+len(a['POSITION'])])

def shell(m,sections,shade=0,name='Trim_x_0',pair=False):
    # Stations along the length. The upper/lower widths can differ.
    rings=[[(x,y,z) for x,z in ((-b,l),(b,l),(t,h),(-t,h))] for y,b,t,l,h in sections]
    for i in range(4):panel(m,[[q[i],q[(i+1)%4]] for q in rings],shade,name,pair)
    for q in (rings[0],rings[-1][::-1]):panel(m,[q[:2],q[3:1:-1]],shade,name,pair)

def glasswing(m):
    # Taper the engine cradle clear of the 345 mm tyres. A continuous
    # rear valance ties the diffuser to the tail, behind the fins.
    shell(m,[(.47,.56,.55,.155,.44),(.82,.58,.60,.154,.64),(1.03,.535,.535,.16,.67),
             (1.72,.52,.52,.16,.64),(1.88,.69,.72,.175,.62),(2.16,.685,.77,.28,.66),
             (2.235,.63,.72,.332,.57)],0)
    for i in range(3):
        z=.37+i*.074
        panel(m,[[(x,2.246-.085*x*x,z+h) for x in (-.67,-.33,0,.33,.67)] for h in (0,.021)],2)
    panel(m,[[(.52,.41,.19),(.58,.78,.18),(.55,.97,.20)],
             [(.78,.42,.29),(.86,.78,.30),(.83,.96,.32)],
             [(.84,.43,.48),(.81,.78,.51),(.77,.95,.58)],
             [(.66,.48,.65),(.68,.78,.67),(.66,.94,.70)]],1,pair=True)
    for y in (.58,.69,.80):
        panel(m,[[(.842,y,.335),(.852,y+.032,.335)],[(.828,y+.055,.49),(.834,y+.084,.49)]],2,pair=True)
    panel(m,[[(.63,-1.0,.22),(.74,-.70,.23),(.70,-.43,.21)],
             [(.76,-.95,.46),(.88,-.75,.47),(.81,-.45,.45)],
             [(.70,-.925,.60),(.73,-.75,.67),(.68,-.49,.60)]],0,pair=True)
    # Camera blade return and optical insert.
    panel(m,[[(.976,-.53,.805),(.997,-.52,.817)],[(.974,-.444,.80),(.994,-.443,.812)]],0,pair=True)
    panel(m,[[(.903,-.481,.781),(.987,-.442,.8)],[(.904,-.480,.795),(.987,-.441,.813)]],3,pair=True)

def run(n):
    m=Model(n)
    count=lambda:sum(len(f) for a,f in m.geo.values())
    before=count()
    globals()[n](m)
    for k,(a,f) in m.geo.items():
        if '_Trim_x_' not in k:continue
        q=a['POSITION'][f]
        keep=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1e-8
        m.geo[k]=a,f[keep]
    delta=count()-before
    print(n,'new',delta,flush=True)
    if delta>0:
        keys,score=savings(m)
        trim(m,keys,score,delta)
        simplify(m,count()-before+(3 if n=="sandskip" else 0))
    compact(m)
    assert count()<=before
    print('final',count(),flush=True)
    pack(m)
    save(m)
    result=Model(n,False)
    assert sum(p['t'] for p in result.parts.values())==count()
    render(result,'after')


def split_lid(m,key,ix,shrink=False):
    src=m.n+'_'+key
    a,f=m.geo[src]
    name=m.n+'_'+m.parts[src]['role']+'_Boot_0'
    ids,new=np.unique(f[ix],return_inverse=True)
    b={k:v[ids].copy() for k,v in a.items()}
    if shrink:
        p=xyz(b['POSITION'])
        p[:,0]*=.979
        p[:,2]=.742+(p[:,2]-.742)*.97
        p[:,1]+=.002
        b['POSITION']=game(p)
    m.geo[name]=b,new.reshape(-1,3).astype('i4')
    m.parts[name]=dict(role=m.parts[src]['role'],part='Boot',atlas=m.parts[src]['atlas'])
    m.geo[src]=a,np.delete(f,ix,axis=0)

def pudding(m):
    a,f=m.geo['pudding_Trim_x_0']
    ix=groups(a,f)[5]
    q=xyz(a['POSITION'])[f[ix]]
    mask=(q[:,:,1].min(1)>1.07)&(np.abs(q[:,:,0]).max(1)<.31)&(q[:,:,2].max(1)<.91)
    assert mask.sum()==48
    split_lid(m,'Trim_x_0',ix[mask],True)
    # Recessed luggage well. The rim follows the cream shoulder.
    def curve(x,t):
        w=abs(x)
        return (.298*x,1.293-.054*w*w-.137*t**1.55+.008*w*w*t,.570+.043*w*w+(.337-.043*w*w)*t)
    def back(x,t):return (.254*x,1.071-.05*x*x,.643+.235*t)
    for t in (0,1):
        panel(m,[[fn(x,t) for x in (-1,-.5,0,.5,1)] for fn in [curve,back]],0)
    panel(m,[[curve(1,t),back(1,t)] for t in (0,.33,.67,1)],0,pair=True)
    panel(m,[[back(x,t) for x in (-1,0,1)] for t in (0,1)],7)
    # Chrome finger pull and its shadow.
    for y,z,r,shade in [(1.291,.651,.018,0),(1.305,.658,.009,3)]:
        panel(m,[[(x,y-.49*x*x,z+d) for x in (-.106,0,.106)] for d in (-r,r)],shade,'Trim_Boot_0')
    # Rubber around each headlamp bezel.
    d=np.array([.20,-1,.12]);d/=np.linalg.norm(d)
    u=np.cross([0,0,1],d);u/=np.linalg.norm(u)
    w=np.cross(d,u)
    panel(m,[[np.array([.525,-1.095,.60])+d*.014+(u*np.cos(t)+w*np.sin(t))*rr for rr in (.093,.106)] for t in np.linspace(0,2*np.pi,16)],2,pair=True)

def vigil(m):
    # The entire stained-glass centre panel lifts with its cast surround.
    a,f=m.geo['vigil_Head_x_0']
    q=xyz(a['POSITION'])[f]
    split_lid(m,'Head_x_0',np.flatnonzero((q[:,:,1].min(1)>2.84)&(abs(q[:,:,0]).max(1)<.13)))
    a,f=m.geo['vigil_Trim_x_1']
    ids=groups(a,f)
    split_lid(m,'Trim_x_1',np.r_[ids[92],ids[93]])
    a,f=m.geo['vigil_Trim_x_0']
    ii=np.unique(f[groups(a,f)[11]])
    p=xyz(a['POSITION'][ii])
    p[:,1]=np.minimum(p[:,1],2.68)
    a['POSITION'][ii]=game(p)
    # Tapered dark reliquary with a bronzed sill.
    outline=[(-.125,.479),(.125,.479),(.114,.90),(0,1.025),(-.114,.90),(-.125,.479)]
    panel(m,[[(x,2.94-(z-.48)*.11,z),(x*.87,2.695,z)] for x,z in outline],0)
    panel(m,[[(x*.87,2.695,z),(0,2.675,.73)] for x,z in outline],7)
    panel(m,[[(x,y,z) for x in (-.104,.104)] for y,z in [(2.95,.515),(2.992,.512),(2.996,.526),(2.95,.53)]],4,'Trim_Boot_0')
    # Brass radiator shutters on the otherwise blank front face.
    for z in (.49,.62,.75):
        panel(m,[[(x,-2.195,z+d) for x in (-.205,.205)] for d in (0,.012)],9)
    # Cast brackets bring the pipes back to the frame.
    for y in (-1.45,):
        panel(m,[[(.26,y,.36),(.45,y,.53)],[(.26,y+.038,.36),(.45,y+.038,.53)]],2,pair=True)

def cinder(m):
    a,f=m.geo['cinder_Trim_x_1']
    ids=groups(a,f)
    split_lid(m,'Trim_x_1',np.concatenate([ids[i] for i in (28,29,30,31,32,33,37,38,40,42,43,44,45,46,47,51,52,57)]))
    # The drums, straps and hose travel with the load deck. The original
    # floor is at 0.72 m. Leave that in place and line the sides.
    shell(m,[(1.59,.58,.59,.744,.773),(2.35,.58,.58,.744,.775),(2.4,.56,.56,.75,.77)],2,'Trim_Boot_0')
    panel(m,[[(.572,y,.723),(.61,y,.88)] for y in (1.59,2.388)],0,pair=True)
    panel(m,[[(x,y,.776) for y in (1.61,2.376)] for x in (.505,.537)],9,'Trim_Boot_0',True)
    # The importer puts the pivot at the highest load point. Tie that pivot
    # to the rear bulkhead and triangulate the moving carrier down to its base.
    for name,points in [('Trim_x_0',[(1.50,.92),(1.545,1.09),(1.59,1.207)]),
                        ('Trim_Boot_0',[(1.59,1.207),(1.608,.93),(1.69,.767)])]:
        panel(m,[[(x,y,z) for x in (.477,.518)] for y,z in points],1,name,True)
        panel(m,[[(.50,y+d,z) for d in (-.018,.018)] for y,z in points],9,name,True)
    panel(m,[[(x,y,z) for x in (-.544,.544)] for y,z in [(1.579,1.191),(1.610,1.20),(1.592,1.221),(1.579,1.191)]],2)
    # Recessed reinforcement and stamped diagonal beads on the underside.
    panel(m,[[(x,y,.742) for x in (-.494,.494)] for y in (1.65,2.33)],1,'Trim_Boot_0')
    panel(m,[[(x+d,y,.738) for d in (-.029,.029)] for x,y in [(.47,1.66),(-.47,2.32)]],2,'Trim_Boot_0',True)
    # Twin folded steel corner guards frame the rear plate.
    for x in (-.747,.745):
        panel(m,[[(x+d,2.48-.15*x*x,z) for d in (-.023,.023)] for z in (.634,.889)],2)


def basalt(m):
    a,f=m.geo['basalt_Trim_x_0']
    ids=groups(a,f)
    split_lid(m,'Trim_x_0',np.concatenate([ids[i] for i in (29,31,32,33)]))
    # Ribbed service bay just above the cabin core.
    rows=[(.885,.375,.959,1.003),(1.32,.359,.885,.922),(1.91,.34,.763,.799),(2.09,.325,.712,.744)]
    panel(m,[[(-w,y,z),(w,y,z)] for y,w,z,h in rows],0)
    panel(m,[[(w,y,z),(w,y,h)] for y,w,z,h in rows],1,pair=True)
    for y,w,z,h in rows[::3]:
        panel(m,[[(-w,y,t),(w,y,t)] for t in (z,h)],1)
    for x in (.09,.21):
        panel(m,[[(x+d,y,z+.005) for d in (-.018,.018)] for y,w,z,h in rows],2,pair=True)
    # Tapered intake backing connects the splitter to the nose.
    panel(m,[[(.38,-2.23,.15),(.69,-2.12,.17),(.91,-1.98,.185)],
             [(.43,-2.26,.368),(.68,-2.13,.385),(.90,-2.00,.419)]],0,pair=True)
    # Dark cheeks around the exposed turbine frame.
    panel(m,[[(.41,1.94,.29),(.48,2.22,.32)],[(.85,1.94,.47),(.82,2.19,.46)],
             [(.91,1.99,.72),(.86,2.20,.74)]],0,pair=True)
    for z in (.48,.54,.60,.66):
        panel(m,[[(.50,2.224,z+d),(.824,2.207,z+d)] for d in (0,.017)],2,pair=True)

def mirage(m):
    # Dark-lined well sits above the fixed core, under the original moving tail.
    shell(m,[(1.786,.49,.49,.818,.825),(2.015,.49,.49,.818,.825)],7)
    panel(m,[[(.49,y,.823),(.504,y,.853)] for y in (1.79,2.018)],1,pair=True)
    for y in (1.789,2.017):
        panel(m,[[(-.50,y,z),(.50,y,z)] for z in (.822,.852)],1)
    # Tapered cooling darts at the back of the rocker.
    for y in (.45,.52,.59):
        panel(m,[[(.894,y-.065,.275),(.898,y-.022,.275)],[(.921,y,.436),(.923,y+.043,.436)]],0,pair=True)
    # Amber side repeaters and dark rubber lower lip.
    panel(m,[[(.907,-.898,.512),(.911,-.789,.512)],[(.902,-.898,.536),(.909,-.789,.536)]],4,pair=True)
    panel(m,[[(.827,-.927,.153),(.802,-.32,.148),(.816,.20,.15),(.846,.776,.154)],
             [(.833,-.927,.13),(.806,-.32,.125),(.82,.20,.124),(.853,.776,.132)]],0,pair=True)

def sandskip(m):
    # The original export has three repeated triangles on its fenders.
    for k,(a,f) in m.geo.items():
        if '_Trim_Plate' in k:
            ids=np.unique(np.sort(f,axis=1),axis=0,return_index=True)[1]
            m.geo[k]=a,f[np.sort(ids)]
    # Folded stays between the space frame and the inner return of the rear wing.
    panel(m,[[(.58,.70,.64),(.58,.87,.86),(.61,1.26,1.08),(.61,1.72,1.10),(.61,2.2,1.03),(.57,2.48,.86)],
             [(.745,.71,.78),(.747,.87,1.105),(.735,1.26,1.30),(.727,1.72,1.33),(.724,2.20,1.212),(.69,2.48,1.09)]],1,pair=True)
    panel(m,[[(.59,.64,.66),(.69,.88,.8),(.73,.95,1.156)],[(.59,.64,.98),(.68,.82,1.13),(.72,.95,1.188)]],0,pair=True)
    # Back the exposed ends of the lamp strip and add two mounting straps.
    panel(m,[[(.48,2.51,1.02),(.79,2.44,1.02)],[(.48,2.52,1.114),(.79,2.46,1.114)]],0,pair=True)
    for y in (-.445,.414):
        panel(m,[[(.81,y,.63),(.966,y,.58),(.967,y,.53)],[(.81,y+.054,.63),(.966,y+.054,.58),(.967,y+.054,.53)]],2,pair=True)


def fathom(m):
    # Guard the aft screw with an annular grille tied to the inner duct.
    for theta in np.arange(6)*np.pi/3:
        panel(m,[[(r*np.cos(theta)-d*np.sin(theta),y,1.18+r*np.sin(theta)+d*np.cos(theta)) for d in (-.014,.014)]
                 for r,y in ((.115,2.671),(.32,2.679),(.51,2.654))],1)
    panel(m,[[(r*np.cos(t),2.68,1.18+r*np.sin(t)) for r in (.287,.304)] for t in np.linspace(0,2*np.pi,25)],2)
    # Rubber anti-chafe strips between the ballast straps.
    panel(m,[[(x,y,1.36+d) for y,x in ((-.525,1.09),(-.21,1.098),(.55,1.098),(.855,1.082))] for d in (-.029,.029)],0,pair=True)
    for y in (-.52,.18,.86):
        panel(m,[[(1.106,y+d,z) for d in (-.041,.041)] for z in (1.312,1.408)],2,pair=True)

def farside(m):
    # Tapered cradles under both long cargo pods. Close their open rear caps.
    panel(m,[[(.34,y,1.30),(.47,y,1.378),(.512,y,1.51)] for y in (1.73,2.68)],1,pair=True)
    for y,x,z,r in [(2.981,.35,1.61,.077),(.061,.70,1.13,.076)]:
        panel(m,[[(x+rr*np.cos(t),y,z+rr*np.sin(t)) for rr in (0,r)] for t in np.linspace(0,2*np.pi,11)],1,pair=True)
    # Reinforced sidewalls to the radiator and dark inset behind the tow loop.
    panel(m,[[(.326,2.9,.994),(.353,3.073,.981),(.396,3.041,.981)],
             [(.326,2.9,1.331),(.353,3.073,1.32),(.396,3.041,1.32)]],2,pair=True)
    panel(m,[[(x,3.085,z) for x in (-.33,.33)] for z in (.938,.991)],0)

def brasswick(m):
    # Blacken the exhaust throats inside the rolled copper lips.
    panel(m,[[(.350+.025*np.cos(t),3.137,.482+.120*np.sin(t)),(.350,3.114,.482)]
             for t in np.linspace(0,2*np.pi,17)],7,pair=True)
    # Two rows of punched louvres following the taper of the boat tail.
    for i in range(6):
        y=1.93+i*.067
        def edge(v,z):
            w=.375-(v-1.8)*.236
            return (w*np.sqrt(1-((z-.796)/.39)**2)+.005,v,z)
        panel(m,[[edge(y+d,.713),edge(y+d+.029,.89)] for d in (0,.029)],8,pair=True)
    # Tie the two fishtail outlets to the tail frame.
    panel(m,[[(.162,2.70,.692),(.33,2.824,.464)],[(.167,2.73,.70),(.357,2.848,.465)]],9,pair=True)


if __name__=='__main__':
    # Regenerate from the original export, never from a repacked sheet.
    if len(sys.argv)<2:sys.exit("Pass a car name or 'all'")
    for n in CARS if sys.argv[1]=='all' else sys.argv[1:]:
        assert n in CARS
        original=Model(n)
        render(original,'before')
        run(n)
