-- run in Play (python tools/play.py "server=$(cat tools/cost_studio.luau)"): microseconds for one car step in Studio, with real raycasts and reading and writing the attributes
local Sim=require(game.ReplicatedStorage:FindFirstChild("Simulation",true) or game:FindFirstChild("Simulation",true)) local S=3.57
local car=workspace.Cars.Skyline local r=car.Root local was=r:GetAttribute("Style") local P=RaycastParams.new() P.CollisionGroup="WheelRay" P.IgnoreWater=true
local DRY={grip=1,drag=1,rough=0} local function cast(o,d,len) local h=workspace:Raycast(o*S,d*(len*S),P) if h then return h.Distance/S,h.Normal,DRY end end
local fake=Instance.new("Part") local m=Instance.new("Model") m:SetAttribute("Spec","Skyline") fake.Parent=m local out={}
for _,name in Sim.order do fake:SetAttribute("Style",name) local spec=Sim.spec(fake) local st=Sim.styles[name] Sim.write(fake,st.model.state(spec,st.hooks)) local o={}
 local cf=CFrame.new(r.Position) local b={right=cf.RightVector,up=cf.UpVector,look=cf.LookVector,pos=cf.Position/S,vel=Vector3.new(1,0,-30),ang=Vector3.new(0,.3,0)} local inp={throttle=1,brake=0,steer=.4,hand=false}
 for _=1,300 do local s=Sim.read(fake) st.model.step(spec,st.hooks,s,b,inp,cast,1/60,o) Sim.write(fake,s) end
 local t=os.clock() for _=1,1500 do local s=Sim.read(fake) st.model.step(spec,st.hooks,s,b,inp,cast,1/60,o) Sim.write(fake,s) end
 local n=0 for _ in fake:GetAttributes() do n+=1 end table.insert(out,("%s %.0f us, %d numbers in %d attributes"):format(name,(os.clock()-t)/1500*1e6,#st.list,math.ceil(#st.list/3))) for k in fake:GetAttributes() do fake:SetAttribute(k,nil) end task.wait() end
m:Destroy() return table.concat(out," | ")
