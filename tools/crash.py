"""python tools/crash.py CAR SPEED:SIDE ... [@shot]   In Play: throws a car at a wall (or a post) and prints what broke. SIDE front, side, rear or post. @name keeps the last wreck for a picture."""
import sys,time; from studio import Studio
s=Studio(); car=sys.argv[1]
GO='''local car=workspace.Cars["%s"] local r=car.Root local S=3.57 local old=workspace:FindFirstChild("CrashWall") if old then old:Destroy() end
local at=workspace.World.Spots.Stress.CFrame.Position+Vector3.new(0,-workspace.World.Spots.Stress.Size.Y/2,0) game.ReplicatedStorage.DamageCall:Invoke("repair",car)
local side="%s" local v=%f/3.6*S local w=Instance.new("Part") w.Name="CrashWall" w.Anchored=true w.Size=side=="post" and Vector3.new(1.2,12,1.2) or Vector3.new(30,8,2) w.Color=Color3.new(.5,.5,.5) w.Position=at+Vector3.new(side=="post" and 1 or 0,3,-20) w.Parent=workspace
for i,c in workspace.Cars:GetChildren() do if c~=car and (c.Root.Position-at).Magnitude<60 then c.Root.CFrame=CFrame.new(at+Vector3.new(90+i*14,3,30)) c.Root.AssemblyLinearVelocity=Vector3.zero end end -- earlier wrecks out of the way
local turn=side=="side" and math.pi/2 or side=="rear" and math.pi or 0
r.Anchored=false r:SetAttribute("bot",true) r:SetAttribute("i1",Vector3.zero) r:SetAttribute("i2",0) r.CFrame=CFrame.new(at+Vector3.new(0,2,-1))*CFrame.Angles(0,turn,0) r.AssemblyAngularVelocity=Vector3.zero task.wait(.35) if side=="side" then r.CFrame=CFrame.new(at.X,r.Position.Y,at.Z-12)*CFrame.Angles(0,turn,0) end r.AssemblyLinearVelocity=Vector3.new(0,0,-v)
local near,top=1e3,0 local e=os.clock()+2.2 while os.clock()<e do task.wait() near=math.min(near,r.Position.Z-w.Position.Z) top=math.max(top,r.AssemblyLinearVelocity.Magnitude) end r:SetAttribute("bot",nil) w:Destroy()
local o={} for k,x in car:GetAttributes() do if k:find("Harm_") or k=="Wreck" or k=="Smoke" then table.insert(o,k:gsub("Harm_","")..":"..tostring(x)) end end table.sort(o) for _,k in {"hurtA","hurtB","hurtC","hurtD"} do table.insert(o,k.."="..tostring(r:GetAttribute(k))) end
return ("near %%.1f top %%.0f km/h loose %%d "):format(near,top/S*3.6,#workspace.LooseParts:GetChildren())..(car:GetAttribute("Dents1") or "NO DENT").." | "..table.concat(o," ")'''
for a in sys.argv[2:]:
    if a[0]=='@': continue
    sp,_,side=a.partition(':'); s.lua('game.ReplicatedStorage.DamageStats:Invoke(true) return game.ReplicatedStorage.Probe:Invoke()','Client')
    r=s.lua(GO%(car,side,float(sp)),'Server').strip(); print(a,r[:520]); print('   ',s.lua('return game.ReplicatedStorage.DamageStats:Invoke().." | "..game.ReplicatedStorage.Probe:Invoke():match("[^|]*$")','Client').strip()[:260],flush=True)
s.close()
