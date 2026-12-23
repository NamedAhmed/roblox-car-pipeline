"""Upload images through Studio's upload_image (works in an unsaved place). Cached by hash in assets.json. python up.py 'pattern' ..."""
import sys,glob,os,json,hashlib,time
from studio import Studio
OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/skyline/up'; DB=os.path.dirname(os.path.abspath(__file__))+'/images.json'; D=json.load(open(DB)) if os.path.exists(DB) else {}
F=sorted({f for p in sys.argv[1:] for f in glob.glob(OUT+'/'+p)}); todo=[]
for f in F:
    k=os.path.basename(f).rsplit('.',1)[0]; h=hashlib.md5(open(f,'rb').read()).hexdigest()
    if D.get(k,{}).get('h')!=h: todo.append((k,h,'http://localhost:8792/'+os.path.basename(f)+'?v='+h[:6]))
print(len(F),'files',len(todo),'to upload',flush=True); s=Studio()
for i in range(0,len(todo),4):
    b=todo[i:i+4]
    for t in range(4):
        r=s.call('upload_image',imagePaths=[u for _,_,u in b])
        try: R=json.loads(r)
        except ValueError: R={}
        for k,h,u in b:
            if str(R.get(u,'')).startswith('rbxassetid'): D[k]={'id':R[u].split('//')[1],'h':h}
        json.dump(D,open(DB,'w'),indent=0); b=[q for q in b if D.get(q[0],{}).get('h')!=q[1]]
        if not b: break
        print('retry',r[:300],flush=True); time.sleep(15*(t+1))
print('missing',[k for k,h,_ in todo if D.get(k,{}).get('h')!=h]); s.close()
