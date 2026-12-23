"""python tools/bring_skyline.py   (Edit mode) upload art/skyline/skyline.glb, dress it, put it in ReplicatedStorage.CarBodies.skyline"""
import json,os,time
from studio import Studio
H=os.path.dirname(os.path.abspath(__file__)); A=H+'/../art/skyline/'; J=json.load(open(A+'parts.json'))['parts']; I={k:'rbxassetid://'+v['id'] for k,v in json.load(open(H+'/images.json')).items()}
import shutil
E='~/Downloads/RobloxExport/CarPipeline/'; os.makedirs(E,exist_ok=True); shutil.copy(A+'skyline.glb',E+'skyline.glb') # the owner's approved transfer folder
s=Studio(); aid=s.upload(os.path.abspath(E+'skyline.glb'),'Model','cp_skyline'); print('model',aid)
s.lua('for _,d in workspace:GetChildren() do if d.Name=="imp_skyline" or d.Name=="PackProbe" or d:IsA("MeshPart") then d:Destroy() end end')
for _ in range(8):
    r=s.call('insert_asset',assetId=aid,assetType='Model',assetName='imp_skyline',datamodel_type='Edit')
    if 'uccess' in r: break
    time.sleep(5)
rows=[]
for k,v in J.items():
    c,z=v['c'],v['s']; role,mat=k.split('__'); t=','.join(f'{b}="{I["sky_"+mat+"_"+a]}"' for a,b in(('C','ColorMap'),('N','NormalMap'),('R','RoughnessMap'),('M','MetalnessMap')) if 'sky_'+mat+'_'+a in I)
    name='Paint' if role.startswith('Paint') else 'Chrome' if role=='Chrome' else 'Glass' if role=='Glass' else role if role.startswith('Wheel') or role in('Head','Tail','Steer','Under') else 'Inside' if role.startswith('In') else 'Trim'
    rows.append(f'["{k}"]={{p=Vector3.new({-c[0]},{c[2]},{c[1]}),s=Vector3.new({z[0]},{z[2]},{z[1]}),n="{name}",m="{mat}",t={{{t}}}}}') # Blender front -Y becomes Roblox front -Z
print(s.lua(('local M={'+','.join(rows)+'''}

local looks={}
local kit=game.ReplicatedStorage.CarBodies local src=workspace:FindFirstChild("imp_skyline") if not src then return "NOT INSERTED" end
local o=kit:FindFirstChild("skyline") if o then o:Destroy() end local m=Instance.new("Model") m.Name="skyline"
local n,odd=0,{} local rot='' local at=src:GetPivot()
for _,d in src:GetDescendants() do if d:IsA("MeshPart") then local q=M[d.Name] if not q then table.insert(odd,d.Name) continue end M[d.Name]=nil n+=1
 for _,c in d:GetChildren() do c:Destroy() end
 local cf=at:ToObjectSpace(d.CFrame) if (d.Size-q.s).Magnitude>.2 then rot..=q.n..' ' end -- trust the import, only report what differs from Blender
 d.TextureID="" d.Anchored,d.CanCollide,d.CanTouch,d.CanQuery,d.Massless=true,false,false,false,true
 d.CFrame=cf d.Name=q.n
 d.CastShadow=not(q.n=="Glass" or q.n=="Head" or q.n=="Tail" or q.n=="Steer")
 pcall(function() d.RenderFidelity=(q.n=="Paint" or q.n=="Chrome" or q.n=="Trim" or q.n:find("Wheel")) and "Precise" or "Automatic" end)
 d.Reflectance=0 if q.n=="Glass" then d.Material="SmoothPlastic" d.Color=Color3.fromRGB(12,18,18) d.Transparency=q.m=="front" and .88 or .7 d.Reflectance=.22
 elseif q.n=="Under" then d.Material="Metal" d.Color=Color3.fromRGB(34,34,36)
 elseif q.m=="Body_Inside" then d.Material="Fabric" d.Color=Color3.fromRGB(34,33,33) d.DoubleSided=true -- its own maps sparkle like salt
 elseif q.n=="Paint" then d.Material="Metal" d.Color=Color3.fromRGB(18,64,150) d.Reflectance=.16 -- a crisp mirror of the sky, woods included. Maps would hide it, and Roblox may refuse to pack them
 elseif q.n=="Chrome" then d.Material="SmoothPlastic" d.Color=Color3.fromRGB(150,152,156) d.Reflectance=.8
 else d.Material="SmoothPlastic" d.Color=Color3.new(1,1,1) d.DoubleSided=q.n~="Paint" and not q.n:find("Wheel")
  local key=q.m..q.n:sub(1,4) local new=not looks[key] local a=new and Instance.new("SurfaceAppearance") or looks[key]:Clone() if new then for k,v in q.t do a[k]=v end looks[key]=a end
  if q.n=="Head" or q.n=="Tail" then pcall(function() a.EmissiveMaskContent=Content.fromUri(q.t.ColorMap) a.EmissiveStrength=q.n=="Tail" and .8 or .5 end) end
  a.Parent=d  end
 d.Parent=m end end
src:Destroy() local left={} for k in M do table.insert(left,k) end m.WorldPivot=CFrame.new() m.Parent=kit
for _,v in {"CarPaint","CarChrome"} do local x=game.MaterialService:FindFirstChild(v) if x then x:Destroy() end end return n.." parts, missing: "..table.concat(left," ").." | unexpected: "..table.concat(odd," ").." | measured differently in Blender: "..rot'''))[:700]); s.close()
import pack; pack.model('skyline')
