import json,urllib.request,sys
F=json.load(open('art/search/found.json'))
for p in sys.argv[1:]:
    for k,v in F.items():
        if k.startswith(p):
            r=json.loads(urllib.request.urlopen(urllib.request.Request('https://api.sketchfab.com/v3/models/'+k,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read())
            print(p,r['name'],'|',r['user']['username'],'|',(r['license'] or {}).get('label'),'| tris',r['faceCount'],'mats',r.get('materialCount'),'tex',r.get('textureCount'),'|',(r.get('description') or '')[:260].replace('\n',' '),'|',[t['name'] for t in r['tags']][:10]); print()
