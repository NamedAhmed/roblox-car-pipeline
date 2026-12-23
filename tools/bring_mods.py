"""python tools/bring_mods.py   (Edit mode, inside a turn) upload art/mods/parts.glb and store it as ReplicatedStorage.CarMods.<Part>.<Material>"""
import json,os,shutil,time
from studio import Studio
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/mods/'; E='~/Downloads/RobloxExport/CarPipeline/'; shutil.copy(A+'parts.glb',E+'mods.glb'); J=json.load(open(A+'parts.json'))
s=Studio(); i=s.upload(E+'mods.glb','Model','cp_mods')
for _ in range(8):
    if 'uccess' in s.call('insert_asset',assetId=i,assetType='Model',assetName='imp_mods',datamodel_type='Edit'): break
    time.sleep(5)
rows=','.join(f'["{k}"]=Vector3.new({-v["c"][0]},{v["c"][2]},{v["c"][1]})' for k,v in J.items())
print(s.lua('local M={'+rows+'''} local src=workspace:FindFirstChild("imp_mods") if not src then return "NOT INSERTED" end
local RS=game.ReplicatedStorage local old=RS:FindFirstChild("CarMods") if old then old:Destroy() end local f=Instance.new("Folder") f.Name="CarMods" local n,o=0,"" local at=src:GetPivot()
for _,d in src:GetDescendants() do if d:IsA("MeshPart") and M[d.Name] then n+=1 local q=d.Name:split("__") local r=at:ToObjectSpace(d.CFrame).Rotation if r~=CFrame.identity then o=d.Name.." turned "..tostring(r) end
 d:SetAttribute("At",M[d.Name]) d:ClearAllChildren() d.Name=q[2] d.CFrame=CFrame.identity d.Anchored,d.CanCollide,d.CanQuery,d.CanTouch=true,false,false,false d.CollisionFidelity="Box" d.DoubleSided=true
 local g=f:FindFirstChild(q[1]) or Instance.new("Folder") g.Name=q[1] g.Parent=f d.Parent=g end end
src:Destroy() f.Parent=RS return n.." meshes "..o''')[:400]); s.close()
