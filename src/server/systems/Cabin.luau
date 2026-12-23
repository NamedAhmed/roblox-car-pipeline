-- Works every switch in a car. Clients ask, this checks the seat, the reach and the rate, and writes the car's attributes.
local RS, Players = game:GetService("ReplicatedStorage"), game:GetService("Players")
local Acts = require(RS:WaitForChild("CarKit"):WaitForChild("CabinActs"))
local Cabin = {}
local api
local turned, held, budget = setmetatable({}, { __mode = "k" }), {}, {}

-- open(car, "DoorFL", 0 to 1). For any feature on the server
function Cabin.open(car, part, amount) car:SetAttribute("Open_" .. part, math.clamp(tonumber(amount) or 0, 0, 1)) end
-- how: press, step (amount +1 or -1), set (amount)
function Cabin.use(car, name, how, amount)
	local a = Acts[name]
	if a.kind == "part" then
		local now = car:GetAttribute("Open_" .. name) or 0
		Cabin.open(car, name, how == "step" and now + math.sign(amount) * .25 or now > .5 and 0 or 1)
		return
	end
	local now = car:GetAttribute(a.attr) or a.start or 0
	local new
	if a.kind == "toggle" then new = now == a.value and 0 or a.value
	else
		local lo, hi, by = a.min or 0, a.max or #a.states - 1, a.step or 1
		if how == "set" then
			new = math.clamp(lo + math.round((amount - lo) / by) * by, lo, hi)
			if new == now then new = lo end
		elseif how == "step" then new = math.clamp(now + math.sign(amount) * by, lo, hi)
		else
			new = now + by
			if new > hi + .01 then new = lo end
		end
	end
	if a.stamp then car:SetAttribute(a.stamp, workspace:GetServerTimeNow()) turned[car] = 0 end
	car:SetAttribute(a.attr, new)
end
local function reach(player, a, asked) -- the car this person may work with this action
	local seat = api.seatOf(player.Character)
	local car
	if seat then
		car = seat.Parent
		if a.driver and seat.Name ~= "DriverSeat" then return end
	elseif a.outside and typeof(asked) == "Instance" and asked.Parent == api.folder then
		local r = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if r and asked.PrimaryPart and (r.Position - asked.PrimaryPart.Position).Magnitude < 14 then car = asked end
	end
	if not car or car.Parent ~= api.folder then return end
	if a.slow and car.PrimaryPart.AssemblyLinearVelocity.Magnitude / api.Config.S * 3.6 > a.slow then return end
	return car
end
function Cabin.start(a)
	api = a
	local remote = Instance.new("RemoteEvent")
	remote.Name, remote.Parent = "Cabin", RS
	remote.OnServerEvent:Connect(function(p, name, how, amount, asked)
		local act = type(name) == "string" and Acts[name]
		if not act then return end
		if how == "hold" then
			if act.kind ~= "hold" or type(amount) ~= "boolean" then return end
			if not amount then held[p] = nil return end -- letting go must always work
		elseif act.kind == "hold" then return
		elseif how ~= "press" and (how ~= "step" and how ~= "set" or type(amount) ~= "number" or not (math.abs(amount) <= 100)) then return
		elseif how == "set" and act.kind ~= "lever" and act.kind ~= "dial" then return end
		local now = os.clock()
		local b = budget[p] or { 10, now }
		budget[p] = b
		b[1], b[2] = math.min(10, b[1] + (now - b[2]) * 10), now
		if b[1] < 1 then return end
		b[1] -= 1
		local car = reach(p, act, asked)
		if not car then return end
		if how == "hold" then held[p] = name else Cabin.use(car, name, how, amount) end
	end)
	Players.PlayerRemoving:Connect(function(p) held[p], budget[p] = nil, nil end)
end
function Cabin.car(car)
	for _, a in Acts do if a.start then car:SetAttribute(a.attr, a.start) end end
end
local pressing = {} -- car -> the hold action pressed in it now
function Cabin.step(dt)
	table.clear(pressing)
	for _, p in Players:GetPlayers() do
		local ctx = p:FindFirstChild(api.Sim.CONTEXT)
		for name, a in Acts do
			if a.kind == "hold" then
				local k = ctx and a.key and ctx:FindFirstChild(a.key)
				if held[p] == name or k and k:GetState() == true then
					local car = reach(p, a)
					if car then pressing[car] = pressing[car] or {} pressing[car][name] = true end
				end
			elseif a.key and api.pressed(p, a.key) then
				local car = reach(p, a)
				if car then Cabin.use(car, name, "press") end
			end
		end
	end
	for _, car in api.folder:GetChildren() do
		for name, a in Acts do
			if a.kind == "hold" then
				local on = pressing[car] ~= nil and pressing[car][name] == true
				if (car:GetAttribute(a.attr) or false) ~= on then car:SetAttribute(a.attr, on) end
			end
		end
		-- an indicator goes off by itself once the car has turned that way and the wheel is straight again
		local side, root = car:GetAttribute("Blink"), car.PrimaryPart
		if (side == 1 or side == 2) and root then
			local spin = root.AssemblyAngularVelocity.Y * (side == 1 and 1 or -1)
			turned[car] = math.max(0, (turned[car] or 0) + spin * dt)
			local input = root:GetAttribute("i1")
			if turned[car] > .6 and spin < .12 and (not input or math.abs(input.Z) < .2) then car:SetAttribute("Blink", 0) end
		end
	end
end
return Cabin
