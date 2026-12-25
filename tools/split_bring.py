"""python tools/split_bring.py skyline [data]   (Edit mode, inside a turn) bring the car in parts into ReplicatedStorage.CarBodies. The body it replaces is kept as ServerStorage.<body>_old and lends its surfaces.
With 'data' it only writes src/kit/Parts<Id>.luau, no Studio. Numbers below are in Blender axes: x is the car's left, front is -y, z is up."""
import json,os,sys,time,shutil
H=os.path.dirname(os.path.abspath(__file__)); n=sys.argv[1]
G=lambda sx,k:dict(pivot=(sx*k[0],k[1],k[2]),axis=(0,0,-sx),open=k[3],speed=2)
CARS=dict(
 skyline=dict(id='Skyline',dir='skyline',pre='sky',
  moving=dict(DoorFL=G(1,(2.7,-2.74,1.7,62)),DoorFR=G(-1,(2.7,-2.74,1.7,62)),
   Bonnet=dict(pivot=(0,-3.56,2.84),axis=(-1,0,0),open=52,speed=1.2),Boot=dict(pivot=(0,5.72,2.8),axis=(1,0,0),open=62,speed=1.4),
   WindowFL=dict(pivot=(-1.89,.13,2.15),axis=(0,1,0),open=18.5,speed=.5,on='DoorFL'),WindowFR=dict(pivot=(1.89,.13,2.15),axis=(0,-1,0),open=18.5,speed=.5,on='DoorFR'),
   WiperL=dict(pivot=(.745,-3.18,2.95),axis=(0,-.62,.785),open=92,speed=1.5),WiperR=dict(pivot=(-1.86,-3.1,2.93),axis=(0,-.62,.785),open=92,speed=1.5)),
  back=((1.1,1.9,.62),(-1.1,1.9,.62)),ride=((1.15,6.5,2.72),(-1.15,6.5,2.72))),
 asti=dict(id='Old',dir='asti',pre='old',
  moving=dict(DoorFL=G(1,(2.62,-2.5,1.7,62)),DoorFR=G(-1,(2.62,-2.5,1.7,62)),DoorRL=G(1,(2.7,1.12,1.7,58)),DoorRR=G(-1,(2.7,1.12,1.7,58)),
   Bonnet=dict(pivot=(0,-3.0,3.05),axis=(-1,0,0),open=50,speed=1.2),Boot=dict(pivot=(0,4.5,4.55),axis=(1,0,0),open=78,speed=1.4),WindowBack=dict(pivot=(0,4.5,4.55),axis=(1,0,0),open=0,speed=1,on='Boot'),
   **{'Window'+a+b:dict(pivot=(s*-1.9,y,2.2),axis=(0,s,0),open=17,speed=.5,on='Door'+a+b) for a,y in(('F',-.3),('R',2.2)) for b,s in(('L',1),('R',-1))}),
  back=((1.1,2.6,.75),(-1.1,2.6,.75)),ride=((1,3.2,4.85),(-1,3.2,4.85))), # a hatchback has no flat boot lid: people ride on the roof
)
C=CARS[n]; A=H+f'/../art/{C["dir"]}/'; D=json.load(open(A+n+'_parts.json')); J=D['parts']
R=lambda p:(round(-p[0],3)+0,round(p[2],3),round(p[1],3)); vec=lambda p:'V(%g, %g, %g)'%R(p)
def data():
    L=['-- Written by tools/split_bring.py, do not edit by hand. The parts of this car that move, in the body\'s own studs: hinge lines, people spots, and a box round every part.','-- on: this part hangs on another one. Windows swing on a big circle, as curved side glass really does.','-- back: seat spots, like seat in Config. ride: the panel under your feet when you stand on the back.','local V = Vector3.new','return {','\tmoving = {']
    for k,d in C['moving'].items(): L.append(f'\t\t{k} = {{ pivot = {vec(d["pivot"])}, axis = {vec(d["axis"])}, open = {d["open"]}, speed = {d["speed"]}'+(f', on = "{d["on"]}"' if 'on' in d else '')+' },')
    L+=['\t},','\tback = { '+', '.join(map(vec,C['back']))+' },','\tride = { '+', '.join(map(vec,C['ride']))+' },','\tbox = { -- middle, size']
    B={}
    for v in J.values():
        if v['part']:
            b=B.setdefault(v['part'],[[9e9]*3,[-9e9]*3])
            for i in range(3): b[0][i]=min(b[0][i],v['c'][i]-v['s'][i]/2); b[1][i]=max(b[1][i],v['c'][i]+v['s'][i]/2)
    for k,(a,b) in sorted(B.items()): s=[q-p for p,q in zip(a,b)]; L.append(f'\t\t{k} = {{ {vec([(p+q)/2 for p,q in zip(a,b)])}, V(%g, %g, %g) }},'%(round(s[0],2),round(s[2],2),round(s[1],2)))
    open(H+f'/../src/kit/Parts{C["id"]}.luau','w',newline='\n').write('\n'.join(L+['\t},','}'])+'\n')
data()
if 'data' in sys.argv: sys.exit()
from studio import Studio
I={k:'rbxassetid://'+v['id'] for k,v in json.load(open(H+'/images.json')).items()}; pre=C['pre']
E=os.path.expanduser('~/Downloads/RobloxExport/CarPipeline/'); os.makedirs(E,exist_ok=True); f=E+n+'_parts.glb'; shutil.copy(A+n+'_parts.glb',f)
s=Studio(); aid=s.upload(f,'Model','cp_'+n+'_parts'); print('model',aid)
s.lua(f'local o=workspace:FindFirstChild("imp_{n}") if o then o:Destroy() end')
for _ in range(8):
    r=s.call('insert_asset',assetId=aid,assetType='Model',assetName='imp_'+n,datamodel_type='Edit')
    if 'uccess' in r: break
    time.sleep(5)
v3=lambda p:'Vector3.new(%g,%g,%g)'%R(p); rows=[]
for k,v in J.items(): z=v['s']; rows.append(f'["{k}"]={{p={v3(v["c"])},s=Vector3.new({z[0]},{z[2]},{z[1]}),n="{"Trim" if v["role"]=="Wiper" else v["role"]}",part="{v["part"]}"'+(f',at={v3(v["at"])}' if v.get('at') else '')+'}')
print(s.lua('local M={'+','.join(rows)+'''} local name="'''+n+'''" local SS=game.ServerStorage local kit=game.ReplicatedStorage.CarBodies
local old=SS:FindFirstChild(name.."_old") if not old then old=kit[name]:Clone() old.Name=name.."_old" old.Parent=SS end
local src=workspace:FindFirstChild("imp_"..name) if not src then return "NOT INSERTED" end
local list={} for _,p in old:GetDescendants() do if p:IsA("MeshPart") then table.insert(list,p) end end
local m=Instance.new("Model") m.Name=name local at=src:GetPivot() local n,odd,off,made=0,{},{},{}
for _,d in src:GetDescendants() do if d:IsA("MeshPart") then local q=M[d.Name] if not q then table.insert(odd,d.Name) continue end M[d.Name]=nil n+=1
 for _,c in d:GetChildren() do c:Destroy() end local cf=at:ToObjectSpace(d.CFrame) if (cf.Position-q.p).Magnitude>.1 or (d.Size-q.s).Magnitude>.2 then table.insert(off,d.Name..tostring(cf.Position)) end
 d.TextureID="" d.Anchored,d.CanCollide,d.CanTouch,d.CanQuery,d.Massless=true,false,false,false,true d.CFrame=cf
 if q.at then local best,b=9e9 for _,o in list do local e=(old:GetPivot():PointToObjectSpace(o.Position)-q.at).Magnitude if e<best then best,b=e,o end end
  if best>.1 then table.insert(off,"LOOK "..d.Name) end
  d.Material,d.Color,d.Reflectance,d.Transparency,d.CastShadow,d.DoubleSided=b.Material,b.Color,b.Reflectance,b.Transparency,b.CastShadow,b.DoubleSided or q.n=="Paint" pcall(function() d.RenderFidelity=b.RenderFidelity end)
  local a=b:FindFirstChildOfClass("SurfaceAppearance") if a then a:Clone().Parent=d end
 elseif q.n=="Under" then d.Material="Metal" d.Color=Color3.fromRGB(22,22,23)
 else d.Material="SmoothPlastic" d.Color=Color3.new(1,1,1) d.DoubleSided=true d.CastShadow=false
  local a=made[1] and made[1]:Clone() or Instance.new("SurfaceAppearance") if not made[1] then a.ColorMap="'''+I.get(pre+'_Bay_C','')+'''" a.RoughnessMap="'''+I.get(pre+'_Bay_R','')+'''" a.MetalnessMap="'''+I.get(pre+'_Bay_M','')+'''" made[1]=a end a.Parent=d end
 d.Name=q.n if q.part~="" then d:SetAttribute("Part",q.part) end d.Parent=m end end
src:Destroy() m.WorldPivot=CFrame.new() local o=kit:FindFirstChild(name) if o then o:Destroy() end m.Parent=kit local left={} for k in M do table.insert(left,k) end
return n.." meshes. missing: "..table.concat(left," ").." | unexpected: "..table.concat(odd," ").." | off: "..table.concat(off," ")''')[:900]); s.close()
