local M={}
function M.start(api)
	task.spawn(function()
		repeat task.wait(1) until #game.Players:GetPlayers()>=2
		task.wait(14)
		local P=game.Players:GetPlayers() local car=workspace.Cars.Skyline
		print("MPT server players",#P)
		api.enter(P[1],car,"DriverSeat") task.wait(1) api.enter(P[2],car,"RearSeatL") task.wait(2)
		for _,p in P do print("MPT server seat",p.Name,p.Character and p.Character.Humanoid.SeatPart) end
		car:SetAttribute("Lights",2) car:SetAttribute("Blink",3)
		workspace:SetAttribute("Mp","go")
		task.wait(7) workspace:SetAttribute("Mp","stop") task.wait(2)
		print("MPT server car",car.Root.Position)
		api.systems.Damage.hit(car,(car.Root.CFrame*CFrame.new(0,0,-8)).Position,-car.Root.CFrame.LookVector*-1,9,P[1]) task.wait(3)
		workspace:SetAttribute("Mp","end") task.wait(3)
		game:GetService("StudioTestService"):EndTest("done")
	end)
end
return M
