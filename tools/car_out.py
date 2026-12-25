# The half of car_make.py outside Blender: sheets, the Parts file, and the way into Studio.
import json,os,sys,math,time,shutil,subprocess
from car_set import CARS
H=os.path.dirname(os.path.abspath(__file__)); S=3.57; UP=H+'/../art/skyline/up/' # the folder the local picture server shows to Studio
art=lambda n:H+f'/../art/{n}/'
rd=lambda n:json.load(open(art(n)+'parts.json'))
def boxes(n): # box round each named part, studs, Blender axes
    B={}
    for v in rd(n)['parts'].values():
        if v['part']:
            b=B.setdefault(v['part'],[[9e9]*3,[-9e9]*3])
            for i in range(3): b[0][i]=min(b[0][i],v['c'][i]-v['s'][i]/2); b[1][i]=max(b[1][i],v['c'][i]+v['s'][i]/2)
    return B
def moving(n): # every part that is there gets its hinge from its own box. C['hinge'] overrides single values, metres where they are places
    C=CARS[n]; B=boxes(n); J=rd(n); M={}
    for k,(a,b) in B.items():
        mid=[(p+q)/2 for p,q in zip(a,b)]; s=1 if mid[0]>0 else -1
        if k.startswith('Door'): M[k]=dict(pivot=(s*max(abs(a[0]),abs(b[0]))*.965,a[1]+.02,mid[2]),axis=(0,0,-s),open=62,speed=2)
        elif k=='Bonnet': M[k]=dict(pivot=(0,b[1],b[2]-.05),axis=(-1,0,0),open=52,speed=1.2)
        elif k=='Boot':
            low=C.get('boot')=='down'; M[k]=dict(pivot=(0,mid[1] if low else a[1],a[2] if low else b[2]-.05),axis=(-1 if low else 1,0,0),open=86 if low else 62,speed=1.4)
        elif k[:-1] in('WindowF','WindowR') and 'Door'+k[-2:] in B: M[k]=dict(slide=(-s*(b[0]-a[0])*-.55,0,-(b[2]-a[2])*.93),pivot=mid,axis=(0,0,1),speed=.5,on='Door'+k[-2:])
        elif k.startswith('Wiper') and J.get('screen'): side=C.get('wiper',{}).get(k,1); M[k]=dict(pivot=((a[0] if side>0 else b[0]),a[1]+.05,a[2]+.03),axis=[side*q for q in J['screen']],open=80,speed=1.5)
    for k,d in C.get('hinge',{}).items():
        if k in M: M[k].update({q:([x*S for x in v] if q in('pivot','slide') else v) for q,v in d.items()})
    return M
R=lambda p:(round(-p[0],3)+0,round(p[2],3),round(p[1],3)); vec=lambda p:'V(%g, %g, %g)'%R(p); m2=lambda p:vec([x*S for x in p]) # Blender front -Y becomes Roblox front -Z
def data(n):
    C=CARS[n]; J=rd(n); L=['-- Written by tools/car_make.py, do not edit by hand: change this car in tools/car_set.py. Body studs, front at -Z, road at 0.','-- moving: hinge lines, on: hangs on another part. back: seats like seat. ride: the floor under your feet on the back. box: middle and size of every part.','local V = Vector3.new','return {']
    L.append('\tfront = %g, rear = %g, r = %g,'%(round(J['front'],3),round(J['rear'],3),round(J['r'],4)))
    if J['steer']: L.append(f"\tsteer = {{ {vec(J['steer'][0])}, {vec(J['steer'][1])} }},")
    for k in('eye','hood','seat','mate'): L.append(f'\t{k} = {m2(C[k])},')
    L.append('\tmoving = {')
    for k,d in sorted(moving(n).items()): L.append(f"\t\t{k} = {{ pivot = {vec(d['pivot'])}, "+(f"slide = {vec(d['slide'])}" if 'slide' in d else f"axis = {vec(d['axis'])}, open = {d['open']:g}")+f", speed = {d['speed']:g}"+(f", on = \"{d['on']}\"" if 'on' in d else '')+' },')
    L.append('\t},')
    for k in('back','ride'):
        if C.get(k): L.append(f"\t{k} = {{ "+', '.join(map(m2,C[k]))+' },')
    L.append('\tbox = {')
    for k,(a,b) in sorted(boxes(n).items()): s=[q-p for p,q in zip(a,b)]; L.append(f'\t\t{k} = {{ {vec([(p+q)/2 for p,q in zip(a,b)])}, V(%g, %g, %g) }},'%(round(s[0],2),round(s[2],2),round(s[1],2)))
    f=H+f"/../src/kit/Parts{C['id']}.luau"; open(f,'w',newline='\n').write('\n'.join(L+['\t},','}'])+'\n'); print('wrote',os.path.normpath(f))
def tex(n):
    import numpy as np
    from PIL import Image
    C=CARS[n]; A=art(n)+'bake/'; os.makedirs(UP,exist_ok=True); P=rd(n)['parts'].values(); paint={v['atlas'] for v in P if v['role']=='Paint'}
    rdi=lambda f,m='RGB':np.asarray(Image.open(A+f).convert(m),np.float32)/255
    def W(k,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(UP+f'{n}_{k}.png')
    for at in sorted({v['atlas'] for v in P if v['atlas']}):
        c=rdi(at+'_C.png'); ao=rdi(at+'_AO.png','L')[...,None]; a=C.get('shade',{}).get(at,.42); k=a+(1-a)*ao # never pitch black, Roblox adds its own shade
        if at in paint: # what is not the car's own paint stays, the paint itself is left clear so the part's colour shows
            base=np.array(C['paint_raw'])/255; far=np.clip((np.abs(c-base).max(-1)-C.get('paint_near',.16))*8,0,1); W(at+'_C',np.dstack([c*k,far])); print(at,'overlay on %.0f%% of the paint sheet'%(far.mean()*100)); continue
        r,m=rdi(at+'_R.png','L'),rdi(at+'_M.png','L'); W(at+'_C',c*k); W(at+'_R',np.dstack([r]*3)); W(at+'_M',np.dstack([m]*3)); W(at+'_N',rdi(at+'_N.png')); print(at,'rough %.2f metal %.2f shade %.2f'%(r.mean(),m.mean(),ao.mean()))
def up(n): subprocess.run([sys.executable,H+'/up_images.py',n+'_*'],check=True)
def bring(n):
    from studio import Studio
    C=CARS[n]; J=rd(n)['parts']; I={k:'rbxassetid://'+v['id'] for k,v in json.load(open(H+'/images.json')).items()}; E=os.path.expanduser('~/Downloads/RobloxExport/CarPipeline/'); os.makedirs(E,exist_ok=True); shutil.copy(art(n)+n+'.glb',E+n+'.glb')
    s=Studio(); aid=s.upload(E+n+'.glb','Model','cp_'+n); print('model',aid); s.lua(f'local o=workspace:FindFirstChild("imp_{n}") if o then o:Destroy() end')
    for _ in range(8):
        r=s.call('insert_asset',assetId=aid,assetType='Model',assetName='imp_'+n,datamodel_type='Edit')
        if 'uccess' in r: break
        time.sleep(5)
    rows=[]
    for k,v in J.items():
        t=','.join(f'{b}="{I[q]}"' for b,q in((b,f"{n}_{v['atlas']}_{a}") for a,b in(('C','ColorMap'),('N','NormalMap'),('R','RoughnessMap'),('M','MetalnessMap'))) if v['atlas'] and q in I); z=v['s']
        rows.append(f'["{k}"]={{p=Vector3.new{R(v["c"])},s=Vector3.new({z[0]},{z[2]},{z[1]}),n="{v["role"]}",part="{v["part"]}",m="{v["atlas"]}",t={{{t}}}'+(f',surf="{v["surf"]}",col=Color3.fromRGB({v["col"][0]},{v["col"][1]},{v["col"][2]})' if v.get("surf") else "")+"}")
    c=C['paint']
    print(s.lua('local M={'+',\n'.join(rows)+'} local name,paint="'+n+f'",Color3.fromRGB({c[0]},{c[1]},{c[2]}) '+'''
local looks,kit,src={},game.ReplicatedStorage.CarBodies,workspace:FindFirstChild("imp_"..name) if not src then return "NOT INSERTED" end
local m=Instance.new("Model") m.Name=name local n,odd,off=0,{},{} local at=src:GetPivot()
for _,d in src:GetDescendants() do if d:IsA("MeshPart") then local q=M[d.Name] if not q then table.insert(odd,d.Name) continue end M[d.Name]=nil n+=1
 for _,c in d:GetChildren() do c:Destroy() end local cf=at:ToObjectSpace(d.CFrame) if (d.Size-q.s).Magnitude>.2 or (cf.Position-q.p).Magnitude>.1 then table.insert(off,d.Name) end
 d.TextureID="" d.Anchored,d.CanCollide,d.CanTouch,d.CanQuery,d.Massless=true,false,false,false,true d.CFrame=cf d.Name=q.n if q.part~="" then d:SetAttribute("Part",q.part) end
 d.CastShadow=not(q.n=="Glass" or q.n=="Head" or q.n=="Tail" or q.n=="Steer") d.Reflectance=0 d.Material="SmoothPlastic"
 pcall(function() d.RenderFidelity=q.n=="Chrome" and "Precise" or "Automatic" end)
 if q.surf then local mv=game.MaterialService.CarSurfaces["Car_"..q.surf] d.Material=mv.BaseMaterial d.MaterialVariant=mv.Name d.Color=q.col d:SetAttribute("Surf",q.surf) d.Reflectance=(q.surf=="paint" and .14 or q.surf=="steel" and .06 or 0) d.DoubleSided=not q.n:find("Wheel")
 elseif q.n=="Glass" then d.Color=Color3.fromRGB(12,18,18) d.Transparency=q.part=="Windscreen" and .88 or .7 d.Reflectance=.22 d.DoubleSided=true
 elseif q.n=="Paint" then d.Material="Metal" d.Color=paint d.Reflectance=.16 d.DoubleSided=true -- a crisp mirror of the sky, no maps: they hide it, and a texture would hide the colour too
 elseif q.n=="Chrome" then d.Color=Color3.fromRGB(150,152,156) d.Reflectance=.8 d.DoubleSided=true
 else d.Color=Color3.new(1,1,1) d.DoubleSided=not q.n:find("Wheel") local key=q.m..q.n:sub(1,4) local new=not looks[key] local a=new and Instance.new("SurfaceAppearance") or looks[key]:Clone()
  if new then for k,v in q.t do a[k]=v end if q.n=="Head" or q.n=="Tail" then pcall(function() a.EmissiveMaskContent=Content.fromUri(q.t.ColorMap) a.EmissiveStrength=q.n=="Tail" and .8 or .5 end) end looks[key]=a end a.Parent=d end
 d.Parent=m end end
src:Destroy() m.WorldPivot=CFrame.new() local o=kit:FindFirstChild(name) if o then o:Destroy() end m.Parent=kit local left={} for k in M do table.insert(left,k) end
return n.." meshes in. missing: "..table.concat(left," ").." | unexpected: "..table.concat(odd," ").." | off: "..table.concat(off," ")''')[:700]); s.close()
def pack(n):
    import pack as p; p.model(n)
