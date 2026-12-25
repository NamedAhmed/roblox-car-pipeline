import glob,json,subprocess,threading,queue,time,re,os
HERE=os.path.dirname(os.path.abspath(__file__))
EXE=max(glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Roblox\Versions\*\StudioMCP.exe')),key=os.path.getmtime,default='StudioMCP.exe') # comes with Roblox Studio
CREATOR=os.environ.get('ROBLOX_USER_ID') or (open(HERE+'/creator_id.txt').read().strip() if os.path.exists(HERE+'/creator_id.txt') else '') # whose account uploads go to
class Studio:
    def __init__(s):
        s.sid=open(HERE+'/studio_id.txt').read().strip(); s.n=1
        s.p=subprocess.Popen([EXE,'--stdio'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL); s.q=queue.Queue()
        threading.Thread(target=lambda:[s.q.put(l) for l in s.p.stdout],daemon=True).start()
        s.rpc('initialize',{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"claude-code","version":"1"}}); s.send({"jsonrpc":"2.0","method":"notifications/initialized"}); time.sleep(2)
    def send(s,o): s.p.stdin.write((json.dumps(o)+'\n').encode()); s.p.stdin.flush()
    limit=590
    def rpc(s,m,p,t=None):
        t=t or s.limit
        s.n+=1; i=s.n; s.send({"jsonrpc":"2.0","id":i,"method":m,"params":p}); e=time.time()+t
        while time.time()<e:
            try: r=json.loads(s.q.get(timeout=1))
            except (queue.Empty,ValueError): continue
            if r.get('id')==i and ('result' in r or 'error' in r): return r
        raise TimeoutError(m+' got no answer: Studio may be stuck starting or stopping Play')
    def call(s,tool,**a):
        a['studio_id']=s.sid; r=s.rpc('tools/call',{"name":tool,"arguments":a})
        if 'error' in r: return 'ERR '+json.dumps(r['error'])
        return '\n'.join(c.get('text','') for c in r['result'].get('content',[]))
    def lua(s,code,dm='Edit'): return s.call('execute_luau',code=code,datamodel_type=dm)
    def close(s): s.p.kill()
    def upload(s,*a,**k): # Roblox answers "Unknown Error" now and then for a file that is fine
        for n in range(4):
            try: return s.upload1(*a,**k)
            except RuntimeError as e:
                if 'Unknown Error' not in str(e) or n==3: raise
                time.sleep(3)
    def upload1(s,path,kind,name):
        import hashlib
        db=HERE+'/models.json'; D=json.load(open(db)) if os.path.exists(db) else {}
        h=hashlib.md5(open(path,'rb').read()).hexdigest()
        if D.get(name,{}).get('h')==h: return D[name]['id']
        body=json.dumps({"request":{"assetType":kind,"displayName":name[:48],"description":"Car Pipeline asset","creationContext":{"creator":{"userId":CREATOR}}}})
        r=s.call('open_cloud_invoke',method='POST',endpoint='/assets/v1/assets',body=body,files=[{"name":"fileContent","path":path}],scopes=["asset:read","asset:write"])
        m=re.search(r'"operationId":"([^"]+)"',r)
        if not m: raise RuntimeError(name+' '+r[:500])
        for _ in range(60):
            time.sleep(2); o=s.call('open_cloud_invoke',method='GET',endpoint='/assets/v1/operations/'+m[1],scopes=["asset:read"])
            a=re.search(r'"assetId":"?(\d+)',o)
            if a:
                st=re.search(r'moderationState":"(\w+)',o); print(name,a[1],st and st[1],flush=True)
                D=json.load(open(db)) if os.path.exists(db) else {}
                D[name]={'id':a[1],'h':h}; json.dump(D,open(db,'w'),indent=0); return a[1]
            if '"error"' in o: raise RuntimeError(name+' '+o[:500])
        raise TimeoutError(name)

    def shot(s,out,cam=None,look=None,dm='Edit'):
        import base64
        a=dict(studio_id=s.sid,datamodel_type=dm,capture_id=os.path.basename(out).split('.')[0])
        if cam: a.update(camera_position=cam,look_at_position=look)
        r=s.rpc('tools/call',{"name":'screen_capture',"arguments":a},90)
        for c in r.get('result',{}).get('content',[]):
            if c.get('type')=='image':
                open(out,'wb').write(base64.b64decode(c['data'])); return out
        return 'NOSHOT '+json.dumps(r)[:600]

