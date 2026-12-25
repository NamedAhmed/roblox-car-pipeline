-- Puts another driving style on the car you drive. Names are checked against kit/styles.
local Style = {}
function Style.start(api)
	local remote = Instance.new("RemoteEvent")
	remote.Name = "DriveStyle"
	local last = {}
	remote.OnServerEvent:Connect(function(player, name)
		local h = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		local seat = h and h.SeatPart
		local car = seat and seat.Name == "DriverSeat" and seat.Parent
		local now = os.clock()
		if type(name) ~= "string" or not car or car.Parent ~= api.folder or now - (last[player] or 0) < .15 then return end
		last[player] = now
		api.Sim.setStyle(car.Root, name)
	end)
	game:GetService("Players").PlayerRemoving:Connect(function(p) last[p] = nil end)
	remote.Parent = game:GetService("ReplicatedStorage")
end
return Style
