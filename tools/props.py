"""python tools/props.py [place]   (Edit mode) upload and insert the breakable kit and run world/props.luau. "place" only lays the props out again."""
import json,os,sys,time
from studio import Studio
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(H+'/../art/props/parts.json')); K=set('cone bin box barrel crate fence mailbox sign lamp wall jersey chipwood chipbrick'.split()); D={k:v for k,v in D.items() if k.split('.')[0] in K} # kinds in use; the file holds more (shed, door, bench, hydrant..)
s=Studio()
def lua(v): return '{'+','.join((f'["{k}"]=' if isinstance(v,dict) else '')+lua(x) for k,x in (v.items() if isinstance(v,dict) else enumerate(v)))+'}' if isinstance(v,(dict,list)) else json.dumps(v)
s.lua('local o=workspace:FindFirstChild("imp_props") if o then o:Destroy() end')
if 'place' not in sys.argv:
    i=s.upload(os.path.expanduser('~/Downloads/RobloxExport/CarPipeline/props/props.glb'),'Model','cp_props')
    for _ in range(6):
        r=s.call('insert_asset',assetId=i,assetType='Model',assetName='imp_props',datamodel_type='Edit')
        if 'uccess' in r: break
        time.sleep(4)
print(s.lua(open(H+'/../world/props.luau',encoding='utf8').read().replace('local DATA = nil --@@','local DATA = '+lua(D)).replace('--@pack',open(H+'/pack.luau',encoding='utf8').read()))[:900]); s.close()
