"""python tools/yard.py   (Edit mode, after build.luau) insert the yard's uploaded models and run world/yard.luau"""
import json,os,re,time
from studio import Studio
H=os.path.dirname(os.path.abspath(__file__)); I=json.load(open(H+'/images.json')); M=json.load(open(H+'/models.json')); D=json.load(open(H+'/../art/yard/parts.json'))
def lua(v): return '{'+','.join((f'["{k}"]=' if isinstance(v,dict) else '')+lua(x) for k,x in (v.items() if isinstance(v,dict) else enumerate(v)))+'}' if isinstance(v,(dict,list)) else json.dumps(round(v,3) if isinstance(v,float) else v)
tex={k[5:]:'rbxassetid://'+v['id'] for k,v in I.items() if k.startswith('yard_')}
s=Studio()
for n in('trees','lawn','driveway'):
    s.lua(f'local o=workspace:FindFirstChild("imp_{n}") if o then o:Destroy() end')
    for _ in range(6):
        r=s.call('insert_asset',assetId=M['cp_yard_'+n]['id'],assetType='Model',assetName='imp_'+n,datamodel_type='Edit')
        if 'uccess' in r: break
        time.sleep(4)
    else: print(n,r[:200])
print(s.lua(open(H+'/../world/yard.luau',encoding='utf8').read().replace('local TEX, DATA = nil, nil --@@',f'local TEX, DATA = {lua(tex)}, {lua(D)}').replace('--@pack',open(H+'/pack.luau',encoding='utf8').read()))[:900]); s.close()
