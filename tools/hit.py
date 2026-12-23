"""python tools/hit.py   In Play: runs one parked car into another, then loads 100 cars and reads fps."""
import time
from studio import Studio
s=Studio()
print(s.lua('''local a,b=workspace.Cars.Simcade.Root,workspace.Cars.Cinematic.Root
b.Anchored=false b.CFrame=CFrame.new(0,3,-60) a.Anchored=false a.CFrame=CFrame.new(2,3,60) a.AssemblyLinearVelocity=Vector3.new(0,0,-60) a:SetAttribute("bot",true) a:SetAttribute("i1",Vector3.new(1,0,0)) a:SetAttribute("i2",0) b.AssemblyLinearVelocity=Vector3.zero
local top,hop,tilt,va=0,0,1,0 local t=0 while t<5 do t+=task.wait() va=math.max(va,a.AssemblyLinearVelocity.Magnitude/3.57*3.6) top=math.max(top,b.AssemblyLinearVelocity.Magnitude/3.57*3.6) hop=math.max(hop,a.Position.Y,b.Position.Y) tilt=math.min(tilt,a.CFrame.UpVector.Y,b.CFrame.UpVector.Y) end a:SetAttribute("bot",nil)
return ("hit at up to %.0f km/h, parked car pushed to %.0f km/h, highest %.1f studs, least upright %.2f, parked car moved to %s"):format(va,top,hop,tilt,tostring(b.Position))''','Server')[:400])
PR='return game.ReplicatedStorage.Probe:Invoke()'
s.lua('''workspace:SetAttribute("FreeCam",true) local c=workspace.CurrentCamera game:GetService("RunService"):BindToRenderStep("Look",3000,function() c.CFrame=CFrame.lookAt(Vector3.new(60,45,150),Vector3.new(60,0,-60)) c.FieldOfView=70 end)''','Client')
SEEN='''local c,a,b=workspace.CurrentCamera,0,0 for _,m in workspace.CarVisuals:GetChildren() do b+=1 local _,on=c:WorldToViewportPoint(m.Body.Position) if on then a+=1 end end return a.." of "..b.." in view"'''
for n in (0,40,100):
    s.lua(f'workspace:SetAttribute("Stress",{n})','Server'); time.sleep(8); s.lua(PR,'Client'); time.sleep(6)
    print(n,'cars |',s.lua(SEEN,'Client').strip()[:40],'|',s.lua(PR,'Client').strip()[-60:],'| server physics fps',s.lua('return math.round(workspace:GetRealPhysicsFPS())','Server').strip()[:40],'| heartbeat ms',s.lua('local t=0 for _=1,60 do t=math.max(t,task.wait()) end return t*1000','Server').strip()[:6],flush=True)
s.close()
