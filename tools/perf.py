"""python tools/perf.py [label]   In Play: frame cost now, standing still and looking down the line of cars, then with parts of it switched off one at a time. About 40 seconds"""
import sys,time; sys.path.insert(0,'tools'); from studio import Studio
s=Studio(); s.limit=100
print(s.lua('''local St,RS=game:GetService("Stats"),game:GetService("RunService") local cam=workspace.CurrentCamera workspace:SetAttribute("FreeCam",true)
local mid=workspace.Cars.Vigil.Root.Position cam.CameraType=Enum.CameraType.Scriptable cam.CFrame=CFrame.lookAt(mid+Vector3.new(-70,16,-45),mid)
local vis=workspace.CarVisuals local out={}
local function measure(name) task.wait(.7) local n,sum,cpu,gpu,hb,tris,dc=0,0,0,0,0,0,0 local t=os.clock() local worst=0
 while os.clock()-t<2.2 do local dt=RS.RenderStepped:Wait() n+=1 sum+=dt worst=math.max(worst,dt) cpu+=St.RenderCPUFrameTime gpu+=St.RenderGPUFrameTime hb+=St.HeartbeatTime tris+=St.SceneTriangleCount dc+=St.SceneDrawcallCount end
 table.insert(out,("%-22s %3.0f fps worst %3.0f ms  render cpu %.1f gpu %.1f  heartbeat %.1f ms  %4.0fk tris %4.0f draws"):format(name,n/sum,worst*1000,cpu/n,gpu/n,hb/n*1000,tris/n/1000,dc/n)) end
measure("all") local far=Vector3.new(0,900,0)
local L=game.Lighting local sh=L.GlobalShadows
local keep={} for _,d in vis:GetDescendants() do if d:IsA("BasePart") and d.CastShadow then keep[d]=true d.CastShadow=false end end measure("no car shadows") for d in keep do d.CastShadow=true end
vis.Parent=nil measure("no cars drawn") vis.Parent=workspace
local fx={} for _,e in L:GetDescendants() do if e:IsA("PostEffect") and e.Enabled then table.insert(fx,e) e.Enabled=false end end measure("no post effects") for _,e in fx do e.Enabled=true end
cam.CFrame=CFrame.lookAt(mid+Vector3.new(0,5,-400),mid+Vector3.new(0,5,-900)) measure("looking away")
workspace:SetAttribute("FreeCam",nil) cam.CameraType=Enum.CameraType.Custom
local v,p=0,{} for _,m in vis:GetChildren() do local n=0 for _,d in m:GetDescendants() do if d:IsA("BasePart") then n+=1 end end table.insert(p,m.Name.." "..n) end
return table.concat(out,"\\n").."\\nparts: "..table.concat(p,", ").."\\nmemory "..math.round(St:GetTotalMemoryUsageMb()).." MB, instances "..St.InstanceCount''','Client')); s.close()
