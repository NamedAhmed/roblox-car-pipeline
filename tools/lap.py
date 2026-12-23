"""python tools/lap.py [seconds]   In Play: robots drive all four cars round the loop road; prints how each did."""
import re,sys,time,os
from studio import Studio
s=Studio(); secs=float(sys.argv[1]) if len(sys.argv)>1 else 110
b=open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/world/build.luau',encoding='utf8').read()
road=b[b.index('local pts ='):b.index('for x = 440')]
print(s.lua(road+'''
local tag={} _G.laps=tag local list={"Arcade","Simcade","Sim","Cinematic"}
for k,name in list do local car=workspace.Cars[name] local r=car.Root
 local i0=170-k*4 local p,q=road[i0],road[i0+1] local g=workspace:Raycast(Vector3.new(p[1],200,p[2]),Vector3.new(0,-400,0))
 r.Anchored=false r:SetAttribute("bot",true) r.CFrame=CFrame.lookAt(g.Position+Vector3.new(0,3,0),Vector3.new(q[1],g.Position.Y+3,q[2])) r.AssemblyLinearVelocity=Vector3.zero r.AssemblyAngularVelocity=Vector3.zero
 tag[name]={i=i0,start=i0,n=0,top=0,off=0,worst=0,tilt=1,t=0,gear=0}
end
local conn conn=game:GetService("RunService").Heartbeat:Connect(function(dt)
 for name,T in tag do local r=workspace.Cars[name].Root local v=r.AssemblyLinearVelocity local sp=v.Magnitude/3.57 T.t+=dt
  local function P(i) local a=road[(i-1)%#road+1] return Vector3.new(a[1],0,a[2]) end
  local here=Vector3.new(r.Position.X,0,r.Position.Z)
  for _=1,6 do if (P(T.i+1)-here).Magnitude<(P(T.i)-here).Magnitude then T.i+=1 end end
  local off=(P(T.i)-here).Magnitude T.worst=math.max(T.worst,off) if off>21 then T.off+=dt end T.top=math.max(T.top,sp*3.6) T.tilt=math.min(T.tilt,r.CFrame.UpVector.Y)
  local aim=P(T.i+math.ceil(2+sp*.13)) local l=r.CFrame:PointToObjectSpace(Vector3.new(aim.X,r.Position.Y,aim.Z)) local st=math.clamp(math.atan2(l.X,-l.Z)*3.2,-1,1)
  local want=55 for k=1,14 do local a,b,c=P(T.i+k*2-2),P(T.i+k*2),P(T.i+k*2+2) local ang=math.acos(math.clamp((b-a).Unit:Dot((c-b).Unit),-1,1)) local rad=(b-a).Magnitude/3.57/math.max(ang,1e-3) local vm=math.sqrt(6*rad) want=math.min(want,math.sqrt(vm*vm+2*5*k*2*3.3)) end
  r:SetAttribute("i1",Vector3.new(math.clamp((want-sp)*.4,0,1),math.clamp((sp-want)*.25,0,1),st))
  -- the Sim car has a manual gearbox: tap up or down by speed
  local bits=0 if name=="Sim" then local g=sp<15 and 1 or sp<24 and 2 or sp<33 and 3 or sp<43 and 4 or 5 local now=T.gear T.wait=(T.wait or 0)-dt if T.gear==0 then T.gear=1 end if g~=T.gear and T.wait<0 then bits=g>T.gear and 4 or 8 T.gear+=g>T.gear and 1 or -1 T.wait=.6 end end
  T.hold=(T.hold or 0)-dt if bits>0 then T.keep=bits T.hold=.08 end r:SetAttribute("i2",T.hold>0 and T.keep or 0)
  if not T.lap and T.i-T.start>=#road then T.lap=T.t end
 end end) _G.stopLaps=function() conn:Disconnect() for name in tag do local r=workspace.Cars[name].Root r:SetAttribute("bot",nil) end end return "racing, "..#road.." points"''','Server')[:300])
time.sleep(secs)
print(s.lua('local o={} for n,T in _G.laps do table.insert(o,("%s: lap %s, %.0f%% round, top %.0f km/h, furthest from the centre line %.1f m, off road %.1f s, least upright %.2f, Sim gear %d"):format(n,T.lap and ("%.1f s"):format(T.lap) or "-",(T.i-T.start)/737*100,T.top,T.worst/3.57,T.off,T.tilt,T.gear)) end _G.stopLaps() return table.concat(o,"\\n")','Server')); s.close()
