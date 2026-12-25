"""python tools/bring_mods.py [mods|cabins]   (Edit mode) upload art/<kit>/parts.glb and store it as ReplicatedStorage.CarMods or CarCabins, one folder per part, one mesh per material"""
import json,os,shutil,sys,time
from studio import Studio
K=(sys.argv+['mods'])[1]; F={'mods':'CarMods','cabins':'CarCabins'}[K]
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/'+K+('2' if K=='cabins' else '')+'/'; E=os.path.expanduser('~/Downloads/RobloxExport/CarPipeline/').replace('\\','/'); shutil.copy(A+'parts.glb',E+K+'.glb'); J=json.load(open(A+'parts.json'))
s=Studio(); i=s.upload(E+K+'.glb','Model','cp_'+K)
for _ in range(8):
    if 'uccess' in s.call('insert_asset',assetId=i,assetType='Model',assetName='imp_'+K,datamodel_type='Edit'): break
    time.sleep(5)
rows=','.join(f'["{k}"]=Vector3.new({-v["c"][0]},{v["c"][2]},{v["c"][1]})' for k,v in J.items())
print(s.lua('local M={'+rows+'''} local src=workspace:FindFirstChild("imp_'''+K+'''") if not src then return "NOT INSERTED" end
local RS=game.ReplicatedStorage local old=RS:FindFirstChild("'''+F+'''") if old then old:Destroy() end local f=Instance.new("Folder") f.Name="'''+F+'''" local n,o=0,"" local at=src:GetPivot()
for _,d in src:GetDescendants() do if d:IsA("MeshPart") and M[d.Name] then n+=1 local q=d.Name:split("__") local r=at:ToObjectSpace(d.CFrame).Rotation if r~=CFrame.identity then o=d.Name.." turned "..tostring(r) end
 d:SetAttribute("At",M[d.Name]) d:ClearAllChildren() d.Name=q[2] d.CFrame=CFrame.identity d.Anchored,d.CanCollide,d.CanQuery,d.CanTouch=true,false,false,false d.CollisionFidelity="Box" d.DoubleSided=true
 local g=f:FindFirstChild(q[1]) or Instance.new("Folder") g.Name=q[1] g.Parent=f d.Parent=g end end
src:Destroy() f.Parent=RS return n.." meshes "..o''')[:400]); s.close()
