-- run on the client while sitting still: how far the car creeps and shivers in 4 seconds, in thousandths of a stud
local RS=game:GetService("RunService") local car=nil for _,c in workspace.Cars:GetChildren() do if c.DriverSeat.Occupant then car=c end end if not car then return "nobody is driving" end
local r,b=car.Root,workspace.CarVisuals[car.Name].Body local A,B,C={},{},{} local e=os.clock()+4 while os.clock()<e do RS.RenderStepped:Wait() A[#A+1]=r.CFrame B[#B+1]=b.CFrame C[#C+1]=workspace.CurrentCamera.CFrame end
local function f(T) local j,m=0,0 for i=2,#T do local d=(T[i].Position-T[i-1].Position).Magnitude j+=d m=math.max(m,(T[i].Position-T[1].Position).Magnitude) end local rot=0 for i=2,#T do rot+=math.acos(math.clamp(T[i].LookVector:Dot(T[i-1].LookVector),-1,1)) end return ("creep %.2f, wander %.2f, turn %.3f deg"):format((T[#T].Position-T[1].Position).Magnitude*1000,(j)*1000,math.deg(rot)) end
return "physics "..f(A).." | drawn "..f(B).." | camera "..f(C)
