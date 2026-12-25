"""Review actual game GLBs. Run from CarPipeline with Python, numpy, Pillow and numba."""
from pathlib import Path
import sys, json, struct, shutil, re
import numpy as np
from PIL import Image
from numba import njit

A=Path('art')
UP=A/'skyline/up'
OUT=A/'_looks'
CARS='vigil pudding cinder basalt glasswing mirage fathom farside sandskip brasswick'.split()
PAINT={n:list(map(int,c.split(','))) for n,c in re.findall(r' (\w+)=dict\(.*?paint=\((.*?)\)',Path('tools/kit_in.py').read_text())}
def backup(n):
    d=A/'_before'/n
    d.mkdir(parents=True,exist_ok=True)
    for f in [A/n/(n+'.glb'),A/n/'parts.json',*UP.glob(n+'_*.png')]:
        if not (d/f.name).exists(): shutil.copy2(f,d)

class Model:
    def __init__(self,n,old=True):
        self.n=n
        self.folder=A/'_before'/n if old else A/n
        self.up=self.folder if old else UP
        self.meta=json.loads((self.folder/'parts.json').read_text())
        self.parts=self.meta['parts']
        b=(self.folder/(n+'.glb')).read_bytes()
        end=20+struct.unpack_from('<I',b,12)[0]
        self.j=j=json.loads(b[20:end])
        self.bin=b[end+8:]
        def read(i):
            a=j['accessors'][i]
            v=j['bufferViews'][a['bufferView']]
            dt={5126:'f4',5123:'u2',5121:'u1',5125:'u4'}[a['componentType']]
            return np.frombuffer(self.bin,dt,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]).reshape(a['count'],-1).copy()
        self.geo={}
        for node in j['nodes']:
            assert 'rotation' not in node and 'scale' not in node
            name=node['name']
            p,=j['meshes'][node['mesh']]['primitives']
            attrs={k:read(i) for k,i in p['attributes'].items()}
            attrs['POSITION']+=node.get('translation',[0]*3)
            self.geo[name]=(attrs,read(p['indices']).reshape(-1,3).astype('i4'))
    def path(self,at,m): return self.up/f'{self.n}_{at}_{m}.png'

@njit(cache=False)
def draw(p,f,n,uv,tex,col,buf,zbuf,eye,light,glass):
    for i,j,k in f:
        a,b,c=p[i],p[j],p[k]
        x1,y1=b[0]-a[0],b[1]-a[1]
        x2,y2=c[0]-a[0],c[1]-a[1]
        det=x1*y2-x2*y1
        if abs(det)<1.e-7: continue
        for y in range(max(0,int(min(a[1],b[1],c[1]))),min(buf.shape[0],1+int(max(a[1],b[1],c[1])))):
            for x in range(max(0,int(min(a[0],b[0],c[0]))),min(buf.shape[1],1+int(max(a[0],b[0],c[0])))):
                r=((x-a[0])*y2-(y-a[1])*x2)/det
                s=((y-a[1])*x1-(x-a[0])*y1)/det
                t=1-r-s
                if min(r,s,t)<-1.e-6: continue
                z=a[2]*t+b[2]*r+c[2]*s
                if z<=zbuf[y,x]: continue
                zbuf[y,x]=z
                u=int((uv[i,0]*t+uv[j,0]*r+uv[k,0]*s)*tex.shape[1])%tex.shape[1]
                v=int((uv[i,1]*t+uv[j,1]*r+uv[k,1]*s)*tex.shape[0])%tex.shape[0]
                nx,ny,nz=n[i]*t+n[j]*r+n[k]*s
                d=nx*eye[0]+ny*eye[1]+nz*eye[2]
                h=2*d*ny-eye[1]
                spec=(.16+.84*(1-min(abs(d),1))**3)*(42*max(h,0)+95*np.exp(-((h-.32)/.085)**2))
                gain=.64+.24*ny+.42*max(0,nx*.61+ny*.68+nz*.4)
                rough=tex[v,u,3]/255
                metal=tex[v,u,4]/255
                if col[0]<0:
                    spec*=(.65+metal)*(1.48-rough)
                    gain*=1+metal*(.17*h-.04)
                for l in range(3):
                    color=col[l] if col[0]>=0 else tex[v,u,l]
                    val=color*gain+spec*light
                    buf[y,x,l]=min(255,max(0,val if not glass else .52*buf[y,x,l]+.48*val+15))

def render(m,tag):
    OUT.mkdir(exist_ok=True)
    maps={at:np.dstack([np.array(Image.open(m.path(at,ch)).convert('RGB' if ch=='C' else 'L')) for ch in 'CRM']) for at in {p['atlas'] for p in m.parts.values()} if at}
    maps['']=np.zeros((1,1,5),np.uint8)
    pts=np.vstack([a['POSITION'] for a,f in m.geo.values()])
    views=[]
    for vec in [(1,.46,1.2),(1,.51,-1.2),(1,.065,0)]:
        eye=np.array(vec)/np.linalg.norm(vec)
        right=np.cross([0,1,0],eye);right/=np.linalg.norm(right)
        basis=np.stack([right,np.cross(right,eye),eye],1)
        q=pts@basis
        w,h=1440,824
        scale=min(w/np.ptp(q[:,0]),h/np.ptp(q[:,1]))*.92
        off=np.array([w/2,h/2,0])-(q.max(0)+q.min(0))*.5*scale
        buf=np.full((h,w,3),187,'uint8')
        zb=np.full((h,w),-1.e5)
        for key in sorted(m.geo,key=lambda k:m.parts[k]['role']=='Glass'):
            a,f=m.geo[key];role=m.parts[key]['role']
            p=a['POSITION']@basis*scale+off
            col=dict(Paint=PAINT[m.n],Chrome=[155]*3,Glass=[26,38,44]).get(role,[-1]*3)
            draw(p,f,a['NORMAL'],a.get('TEXCOORD_0',np.zeros((len(p),2),'f4')),maps[m.parts[key]['atlas']],np.array(col),buf,zb,eye,2.6 if role in ('Chrome','Glass','Paint') else .65,role=='Glass' and m.n not in ('basalt','cinder','farside','mirage','pudding','vigil'))
        views.append(buf)
    img=Image.fromarray(np.hstack(views)).resize((2160,412),Image.Resampling.LANCZOS)
    img.save(OUT/f'{m.n}_{tag}.png')
    if tag=='after':
        Image.fromarray(np.vstack([np.asarray(Image.open(OUT/f'{m.n}_before.png')),np.asarray(img)])).save(OUT/f'{m.n}.jpg',quality=95)
    print(m.n,tag,flush=True)

if __name__=='__main__':
    for n in sys.argv[1:] or CARS:
        backup(n)
        render(Model(n),'before')
