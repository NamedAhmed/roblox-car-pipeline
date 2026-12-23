"""python ../../tools/find_cars.py out.jpg "query" ...  from art/search. Detailed Sketchfab cars (CC BY or CC0) that Objaverse can serve without a login."""
import json,urllib.request,urllib.parse,gzip,sys,io,concurrent.futures as cf
from PIL import Image,ImageDraw
H={'User-Agent':'Mozilla/5.0'}; g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120).read()
P=json.loads(gzip.open('../../../LindenDrive/src/obja/paths.gz').read()); D=json.load(open('found.json')) if __import__('os').path.exists('found.json') else {}; L=[]
def q1(q):
    o=[]; u='https://api.sketchfab.com/v3/search?'+urllib.parse.urlencode(dict(type='models',q=q,downloadable='true',count=24,sort_by='-likeCount'))
    for _ in range(4):
        r=json.loads(g(u))
        for m in r['results']:
            l=(m.get('license') or {}).get('label')
            if m['uid'] in P and l in('CC Attribution','CC0 Public Domain') and 60000<m['faceCount']<1500000: o.append((m['uid'],dict(q=q,name=m['name'],user=m['user']['displayName'],lic=l,faces=m['faceCount'],url=m['viewerUrl'],path=P[m['uid']],thumb=max(m['thumbnails']['images'],key=lambda i:i['width'] if i['width']<=720 else 0)['url'])))
        u=r.get('next')
        if not u: break
    return o[:14]
with cf.ThreadPoolExecutor(6) as e:
    for o in e.map(q1,sys.argv[2:]): L+=o
L=list(dict(L).items()); D.update(dict(L)); json.dump(D,open('found.json','w'),indent=0)
def t(k):
    try: return Image.open(io.BytesIO(g(k[1]['thumb']))).convert('RGB').resize((256,144))
    except Exception: return Image.new('RGB',(256,144))
with cf.ThreadPoolExecutor(12) as e: T=list(e.map(t,L))
W=7; S=Image.new('RGB',(W*256,(len(L)+W-1)//W*160)); d=ImageDraw.Draw(S)
for i,(k,im) in enumerate(zip(L,T)): x,y=i%W*256,i//W*160; S.paste(im,(x,y)); d.text((x+3,y+146),f"{k[0][:5]} {k[1]['faces']//1000}k {k[1]['name'][:30]}".encode('ascii','ignore').decode(),fill='white')
S.save(sys.argv[1],quality=80); print(len(L))
