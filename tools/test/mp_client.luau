local M={}
local RS=game:GetService("RunService")
function M.start(api)
	local me=game.Players.LocalPlayer
	workspace:GetAttributeChangedSignal("Mp"):Connect(function()
		local w=workspace:GetAttribute("Mp")
		local car=workspace.Cars.Skyline
		local seat=me.Character.Humanoid.SeatPart
		if w=="go" then
			if seat and seat.Name=="DriverSeat" then me.Driving.Throttle:Fire(1) end
			local worst,last,n,jump=0,nil,0,0
			local c c=RS.RenderStepped:Connect(function(dt)
				local v=api.Visual.cars[car.Root] if not v or not v.shown then return end
				worst=math.max(worst,dt) n+=1
				if last then local d=(v.shown.Position-last).Magnitude/math.max(dt,.001) local s=car.Root.AssemblyLinearVelocity.Magnitude jump=math.max(jump,math.abs(d-s)*dt) end
				last=v.shown.Position
				if workspace:GetAttribute("Mp")~="go" then c:Disconnect() print("MPT client",me.Name,"seat",seat,"frames",n,"worst ms",worst*1000,"biggest jump studs",jump) end
			end)
			for i=1,3 do task.wait(2) local v=api.Visual.cars[car.Root] local r=0 for _ in v.riders do r+=1 end print("MPT client",me.Name,i,("t %.2f pos %.1f %.1f speed %.0f riders %d"):format(workspace:GetServerTimeNow()%100,car.Root.Position.X,car.Root.Position.Z,car.Root.AssemblyLinearVelocity.Magnitude/3.57*3.6,r)) end
		elseif w=="stop" then if seat and seat.Name=="DriverSeat" then me.Driving.Throttle:Fire(0) end
		elseif w=="end" then print("MPT client",me.Name,"dents",car:GetAttribute("Dents1"),"lights",car:GetAttribute("Lights"),game.ReplicatedStorage.DamageStats:Invoke()) end
	end)
end
return M
