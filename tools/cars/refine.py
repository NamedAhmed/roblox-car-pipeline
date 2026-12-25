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
if __name__=='__main__':inspect(*sys.argv[1:])
