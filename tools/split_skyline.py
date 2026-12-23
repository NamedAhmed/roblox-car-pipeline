# blender -b art/skyline/skyline.blend --python-exit-code 1 --python tools/split_skyline.py   finished Skyline in, the same car in parts out (art/skyline/skyline_parts.*)
import sys,os; H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); sys.path.insert(0,H)
from split import *
O=H+'/../art/skyline/'; A=json.load(open(O+'parts.json')); S0={}; at={}
for o in bpy.data.objects:
    if o.type=='MESH': k=o.name; look=k.split('__')[1]; S0[k]=soup(o); at.setdefault(look if not k.startswith(('Head','Tail')) else k[:4],A['parts'][k]['c'])
for k in('Glass__front','Glass__left'): at[k]=A['parts'][k]['c']
at['Paint']=A['parts']['Paint1__Body']['c']; at['Chrome']=A['parts']['Chrome__Bumper']['c']
G={}
def put(part,role,look,s):
    if s is not None and len(s[0]): G[(part,role,look)]=join(G.get((part,role,look)),s)
def deal(s,rule,role,look): # every loose piece goes where the rule says. rule(centre,low,high)-> part, or (part,role)
    g=isles(s); lo,hi=boxes(s,g); f=np.unique(g,return_index=True)[1]
    for i,t in enumerate(f):
        r=rule((lo[t]+hi[t])/2,lo[t],hi[t]); p,ro=r if isinstance(r,tuple) else (r,role); put(p,ro,look,pick(s,g==i))
side=lambda x:'L' if x>0 else 'R'
# painted shell: bonnet, boot lid and doors were modelled as panels of their own, only the lid still hangs on along the crease above the lamps
B=join(S0['Paint1__Body'],S0['Paint2__Body']); g=isles(B,(B[0][...,2]<2.28)&(B[0][...,1]>7.4)); lo,hi=boxes(B,g); c=(lo+hi)/2; big=np.bincount(g)[g]>900
door={k:big&(abs(c[:,0])>2.5)&((c[:,0]>0)==(k=='L')) for k in 'LR'}; bon=big&(hi[:,1]<-3)&(lo[:,2]>2)&(lo[:,1]<-7)&(hi[:,2]<2.99); lid=big&(lo[:,1]>5)&(lo[:,2]>2)
shell=pick(B,~(door['L']|door['R']|bon|lid)); print('SPLIT',door['L'].sum(),door['R'].sum(),bon.sum(),lid.sum()); assert door['L'].sum()==1564 and bon.sum()==1314 and lid.sum()==1204
put('','Paint','Paint',shell)
into=lambda d:lambda p:p*np.array([1,1,1])-np.stack([np.sign(p[:,0])*d,0*p[:,0],0*p[:,0]],1)
near=lambda v,a,b,t=0:(v>a-t)&(v<b+t)
for k,sx in(('L',1),('R',-1)):
    d=pick(B,door[k]); put('Door'+k,'Paint','Paint',d)
    mid=np.array([sx*2.6,-.6,1.8]); toMid=lambda q:mid-q
    r=rim(d,lambda a,b:(np.minimum(a[:,2],b[:,2])<2.8)); put('Door'+k,'Paint','Paint',fold(r,lambda p:np.stack([np.where(abs(p[:,0])>2.44,sx*2.44,p[:,0]),p[:,1],p[:,2]],1),lambda q:q-mid)) # the door's own edge, back to its inner panel
    r=rim(shell,lambda a,b:near(a[:,1],-2.86,1.56)&near(b[:,1],-2.86,1.56)&(a[:,0]*sx>2.3)&(b[:,0]*sx>2.3)&near(a[:,2],.5,2.84)&near(b[:,2],.5,2.84)); print('jamb',k,len(r),r.reshape(-1,3).min(0).round(2),r.reshape(-1,3).max(0).round(2))
    put('','Paint','Paint',fold(r,lambda p:np.stack([0*p[:,0]+sx*2.3,p[:,1],p[:,2]],1),toMid))
def lidded(name,m,depth,inner):
    p=pick(B,m); put(name,'Paint','Paint',p); e=rim(p,lambda a,b:np.ones(len(a),bool)); c=p[0].reshape(-1,3).mean(0)
    put(name,'Paint','Paint',back(p,depth))
    # stiffening ribs, as pressed steel has
    return e
lidded('Bonnet',bon,.05,None); lidded('Boot',lid,.05,None)
s=S0['Paint3__Bumper']; deal(s,lambda c,l,h:'BumperF' if c[1]<-6.4 and h[2]<1.1 else 'Boot' if l[1]>7 and l[0]<0<h[0] else '','Paint','Paint')
deal(S0['Chrome__Bumper'],lambda c,l,h:'BumperF' if c[1]<0 else 'BumperR','Chrome','Chrome')
def trim(c,l,h):
    x=abs(c[0]); y=c[1]; z=c[2]
    if x>2.2 and -6<y<-5.4 and l[2]>2.6: return 'Mirror'+side(c[0])
    if x>2.1 and -2.6<y<1.45 and z>1.9: return 'Door'+side(c[0])
    if l[2]>2.42 and -7.45<l[1] and h[1]<-3.4 and x<2.3: return 'Bonnet'
    if y>7.7 and l[2]>2.4: return 'Boot'
    if y<-7.2 and h[2]<1.2: return 'BumperF'
    if y>7.6 and 1<z<1.35 and x>1.9: return 'BumperR'
    return ''
for k in('Trim1__Parts','Trim2__Parts'): deal(S0[k],trim,'Trim','Parts')
deal(S0['Tail__Parts'],lambda c,l,h:('Boot','Trim') if l[2]>2.4 else ('','Trim') if abs(c[0])<1.2 else 'Tail'+side(c[0]),'Tail','Tail')
G[('Boot','Trim','Parts')]=join(G.get(('Boot','Trim','Parts')),G.pop(('Boot','Trim','Tail'),None)); G[('','Trim','Parts')]=join(G[('','Trim','Parts')],G.pop(('','Trim','Tail'),None))
def head(c,l,h): return 'Head'+side(c[0]) if h[0]-l[0]<.6 and h[2]-l[2]<.55 and 1.6<c[2]<2.05 and abs(c[0])>1.42 else ('','Trim')
deal(S0['Head__Parts'],head,'Head','Head'); G[('','Trim','Parts')]=join(G[('','Trim','Parts')],G.pop(('','Trim','Head'),None))
def seal(c,l,h):
    x=abs(c[0]); d=h-l
    if l[2]>2.85 and h[2]<3.12 and h[1]<-2.7 and l[1]>-3.25 and d[0]<1.3: return 'Wiper'+side(c[0]),'Wiper'
    if x>2.1 and h[1]<1.5 and l[1]>-2.5 and l[2]>2.8 and h[1]-l[1]<4: return 'Door'+side(c[0]),'Trim'
    return '','Inside'
deal(S0['In10__Body_Inside'],seal,'Inside','Body_Inside')
deal(S0['In5__Doors'],lambda c,l,h:'Door'+side(c[0]) if h[1]<1.45 else '','Inside','Doors')
for k in S0:
    ro,look=k.split('__')
    if ro in('In5','In10') or not ro.startswith(('In','Steer','Under','Wheel')): continue
    put('',ro if ro.startswith('Wheel') else 'Inside' if ro.startswith('In') else ro,look,S0[k])
# glass: the side panes are cut in the middle of the two bars
put('Windscreen','Glass','Glass__front',S0['Glass__front']); put('WindowBack','Glass','Glass__left',S0['Glass__rear'])
def bar(s,test): # a leaning bar: a point on it and the direction that points to the back of the car
    g=isles(s); lo,hi=boxes(s,g); m=np.array([test(a,b) for a,b in zip(lo,hi)]); p=s[0][m].reshape(-1,3); a=p[near(p[:,2],2.95,3.15)]; b=p[near(p[:,2],3.85,4.05)]; ya,yb=a[:,1].max()-.05,b[:,1].max()-.05
    print('bar',ya.round(3),yb.round(3)); d=np.array([0,yb-ya,.9]); return (0,ya,3.05),(0,d[2],-d[1])
bi=S0['In10__Body_Inside']; q1=bar(bi,lambda a,b:a[0]>2 and b[1]<-.8 and a[1]>-2.5 and b[2]>4); q2=bar(bi,lambda a,b:a[0]>2 and a[1]>1.4 and b[1]<1.9 and b[2]>4)
for k,n in(('L','left'),('R','right')):
    s=S0['Glass__'+n]; b,f=cut(s,*q1); r,w=cut(b,*q2); put('Door'+k,'Glass','Glass__left',f); put('Window'+k,'Glass','Glass__left',w); put('WindowR'+k,'Glass','Glass__left',r)
    print('window',k,w[0].reshape(-1,3).min(0).round(3),w[0].reshape(-1,3).max(0).round(3))
G={((p.replace('DoorL','DoorFL').replace('DoorR','DoorFR') if p[:4]=='Door' else {'WindowL':'WindowFL','WindowR':'WindowFR'}.get(p,p)),r,l):s for (p,r,l),s in G.items()}
if os.path.exists(O+'bay.npz'): # engine bay and boot, made by split_bay.py
    Z=np.load(O+'bay.npz')
    for n in('Bay','Tub'): G[('','Inside',n)]=(Z[n+'P'],Z[n+'N'],Z[n+'U'])
save(G,at,O,'skyline')
