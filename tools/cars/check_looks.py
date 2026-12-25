"""Validate local game assets and preview the Boot rotation used by car_out."""
from refine import *
sys.path.insert(0,'tools')
import kit_in, car_out

def bounds(m):
    q=np.vstack([a['POSITION'][f].reshape(-1,3) for a,f in m.geo.values()])
    return np.r_[q.min(0),q.max(0)]

def verify(n):
    m=Model(n,False)
    orig=Model(n)
    assert np.allclose(bounds(m),bounds(orig),atol=.00001)
    assert {k:v for k,v in orig.meta.items() if k!='parts'}=={k:v for k,v in m.meta.items() if k!='parts'}
    assert set(orig.geo)<=set(m.geo)
    assert {p['atlas'] for p in m.parts.values()}- {''}=={'body'}
    for ch in 'CRM':assert Image.open(m.path('body',ch)).size==(2048,2048)
    for k,(a,f) in m.geo.items():
        p=xyz(a['POSITION'])*3.57
        assert len(f)==m.parts[k]['t'] and len(f)<20000
        assert f.min()>=0 and f.max()<len(p)
        assert all(np.isfinite(v).all() for v in a.values())
        assert np.min(np.linalg.norm(a['NORMAL'],axis=1))>.95
        assert np.max(abs((p.max(0)+p.min(0))/2-m.parts[k]['c']))<.0002
        assert np.max(abs(np.ptp(p,0)-m.parts[k]['s']))<.0002
        if k in orig.parts:
            for field in ['part','role']:assert orig.parts[k][field]==m.parts[k][field]
            if orig.parts[k]['part']:
                for field in ['c','s']:assert np.allclose(orig.parts[k][field],m.parts[k][field],atol=.00015),(k,field)
            if orig.parts[k]['atlas']=='':assert m.parts[k]['atlas']==''
        if 'Wheel' in k or '_Mid' in k:
            for field in ['POSITION','NORMAL']:assert np.allclose(orig.geo[k][0][field],a[field],atol=1e-6)
            assert np.array_equal(orig.geo[k][1],f)
    total=lambda car:sum(len(f) for a,f in car.geo.values())
    assert total(m)<=total(orig)
    print(n,total(orig),total(m),flush=True)
    boot=car_out.moving(n).get('Boot')
    if boot:
        angle=np.deg2rad(boot['open'])
        c,s=np.cos(angle),np.sin(angle)
        rot=np.array([[1,0,0],[0,c,s],[0,-s,c]])
        pivot=game([np.array(boot['pivot'])/3.57])[0]
        for k,(a,f) in m.geo.items():
            if m.parts[k]['part']=='Boot':
                a['POSITION'][:]=(a['POSITION']-pivot)@rot+pivot
                a['NORMAL'][:]=a['NORMAL']@rot
        render(m,'open')
if __name__=='__main__':
    for n in CARS:verify(n)
