"""python tools/ground.py   asphalt maps for the pad and road from a CC0 Poly Haven scan -> art/ground, then upload"""
import numpy as np,cv2,os,urllib.request,json
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/'; os.makedirs(A+'ground',exist_ok=True); U=A+'skyline/up/'
q=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'curl'}),timeout=120).read(); n='asphalt_02'; f=json.loads(q('https://api.polyhaven.com/files/'+n))
for k,s in(('Diffuse','C'),('nor_gl','N'),('Rough','R')):
    p=A+f'ground/{n}_{s}.jpg'
    if not os.path.exists(p): open(p,'wb').write(q(f[k]['2k']['jpg']['url']))
c=cv2.imread(A+f'ground/{n}_C.jpg').astype(np.float32)/255; g=c.mean(-1,keepdims=True); c=g*.85+c*.15; low=cv2.GaussianBlur(np.tile(c,(3,3,1)),(0,0),140)[2048:4096,2048:4096]; c=np.clip(c/low.clip(.05)*.27*(1+.35*(low/low.mean()-1)),0,1); c[...,0]*=.95 # neutral grey, even, a breath of warmth
nm=cv2.imread(A+f'ground/{n}_N.jpg').astype(np.float32)/255*2-1; nm[...,1:]*=.6; nm/=np.linalg.norm(nm,axis=-1,keepdims=True)
r=cv2.imread(A+f'ground/{n}_R.jpg').astype(np.float32)/255; r=np.clip(.80+(r-r.mean())*.8,0,1)
for k,a in(('C',c),('N',nm*.5+.5),('R',r)): cv2.imwrite(U+f'ground_{k}.png',cv2.resize((a*255+.5).clip(0,255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA))
