"""python tools/split_look.py   (Edit mode, inside a turn) both cars opened with their Config hinges, no Play needed -> shots/split.jpg. Cleans up after itself."""
import sys,os
from studio import Studio
from PIL import Image
s=Studio(); s.limit=60; X=3000; a=[]
print(s.lua('''local old=workspace:FindFirstChild("SplitLook") if old then old:Destroy() end local f=Instance.new("Folder") f.Name="SplitLook" f.Archivable=false f.Parent=workspace
local g=Instance.new("Part") g.Anchored=true g.Size=Vector3.new(120,1,60) g.CFrame=CFrame.new(3000,99.5,0) g.Material="Asphalt" g.Color=Color3.fromRGB(90,90,90) g.Parent=f
for i,q in {{"skyline","PartsSkyline",Color3.fromRGB(18,64,150)},{"asti","PartsOld",Color3.fromRGB(150,22,18)}} do local C=require(game.ReplicatedStorage.CarKit[q[2]]:Clone())
 for shut=0,1 do local m=game.ReplicatedStorage.CarBodies[q[1]]:Clone() m.Parent=f
  local function T(n) local d=C.moving[n] if not d or shut==1 or n:find("Wiper") then return CFrame.identity end local t=CFrame.new(d.pivot)*CFrame.fromAxisAngle(d.axis.Unit,math.rad(n:find("Window") and not n:find("L$") and 0 or d.open))*CFrame.new(-d.pivot) return (d.on and T(d.on) or CFrame.identity)*t end
  for _,p in m:GetChildren() do if p.Name=="Paint" then local a=p:FindFirstChildOfClass("SurfaceAppearance") if a then a.Color=q[3] end p.Color=q[3] end p.CFrame=CFrame.new(2960+i*22+shut*44-22,100,0)*T(p:GetAttribute("Part") or "")*p.CFrame end end end return "ok"''')[:300])
for i,c in enumerate((2960,2982)):
    for e,l in(((-9,5,-10),(0,2,-.5)),((8,5.5,11),(0,2,1)),((-9,3.5,-10),(0,1.8,0))):
        o=c+(44 if len(a)%3==2 else 0); f=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+f'/shots/_s{len(a)}.png'
        r=s.shot(f,[o+e[0],100+e[1],e[2]],[o+l[0],100+l[1],l[2]]); a.append(f); print('' if r==f else r[:200],end='')
s.lua('workspace.SplitLook:Destroy()'); s.close()
P=[Image.open(f).convert('RGB') for f in a]; w,h=P[0].size; O=Image.new('RGB',(w*2,h*3))
for i,p in enumerate(P): O.paste(p.resize((w,h)),(i//3*w,i%3*h))
O.thumbnail((1700,1700)); O.save(os.path.dirname(a[0])+'/split.jpg',quality=88); [os.remove(f) for f in a]
