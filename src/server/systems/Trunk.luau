-- Boots: open, shut, put a tool in, take one out. What a car has is `trunk` in its file. Tools live in ServerStorage while they are inside.
-- For everyone to see: car attributes TrunkOpen and Trunk1, Trunk2 ... = the name of the thing in that slot.
local Players, RS, Storage = game:GetService("Players"), game:GetService("ReplicatedStorage"), game:GetService("ServerStorage")
local Kit = RS:WaitForChild("CarKit")
local Seats, Items, Rules = require(Kit:WaitForChild("Seats")), require(Kit:WaitForChild("Items")), require(Kit:WaitForChild("Rules"))
local Trunk = {}
local api, store
local held = {} -- car -> { slot = Tool }
local REACH = 9

local function info(car) local look = api.Config.byId[car:GetAttribute("Look")] return Seats.list(look, api.Sim.specs[look.spec]).trunk end
local function near(player, car)
	local r, t = player.Character and player.Character:FindFirstChild("HumanoidRootPart"), info(car)
	return r and t and (car.PrimaryPart.CFrame * t.at - r.Position).Magnitude < REACH
end
function Trunk.toggle(car, to)
	local t = Rules.trunk and info(car)
	if not t then return end
	if to == nil then to = not car:GetAttribute("TrunkOpen") end
	car:SetAttribute("TrunkOpen", to or nil)
	if t.lid and not car:GetAttribute("Broken_" .. t.lid) then api.systems.Cabin.open(car, t.lid, to and 1 or 0) end
end
-- put(car, tool, slot): slot may be left out. Returns the slot, or nil when it is full
function Trunk.put(car, tool, slot)
	local t = info(car)
	if not t or not tool:IsA("Tool") then return end
	held[car] = held[car] or {}
	if not slot then for n = 1, t.slots do if not held[car][n] then slot = n break end end end
	if not slot or slot > t.slots or held[car][slot] then return end
	held[car][slot] = tool
	tool.Parent = store
	car:SetAttribute("Trunk" .. slot, tool.Name)
	return slot
end
function Trunk.take(car, slot, player)
	local tool = held[car] and held[car][slot]
	local bag = player:FindFirstChildOfClass("Backpack")
	if not tool or not bag then return end
	held[car][slot] = nil
	car:SetAttribute("Trunk" .. slot, nil)
	tool.Parent = bag
	return tool
end
function Trunk.make(name)
	local d = Items[name]
	local tool, handle = Instance.new("Tool"), Instance.new("Part")
	tool.Name, tool.ToolTip, tool.CanBeDropped = name, d.tip or "", false
	handle.Name, handle.Size, handle.Color, handle.Material, handle.Massless, handle.CanCollide = "Handle", d.size, d.colour, Enum.Material.SmoothPlastic, true, false
	handle.Parent = tool
	tool.Activated:Connect(function()
		local player = Players:GetPlayerFromCharacter(tool.Parent)
		local r = tool.Parent and tool.Parent:FindFirstChild("HumanoidRootPart")
		if not player or not r then return end
		local best, car = 14, nil
		for _, c in api.folder:GetChildren() do local far = (c.PrimaryPart.Position - r.Position).Magnitude if far < best then best, car = far, c end end
		if car and d.use(player, car, api) then tool:Destroy() end
	end)
	return tool
end
function Trunk.start(a)
	api = a
	store = Instance.new("Folder")
	store.Name, store.Parent = "Trunks", Storage
	local remote = Instance.new("RemoteEvent")
	remote.Name = "Trunk"
	remote.OnServerEvent:Connect(function(p, car, what, slot)
		if typeof(car) ~= "Instance" or car.Parent ~= api.folder or not car:GetAttribute("TrunkOpen") or not near(p, car) then return end
		if type(slot) ~= "number" or slot ~= slot or slot % 1 ~= 0 or slot < 1 then return end
		if what == "take" then Trunk.take(car, slot, p)
		elseif what == "put" then
			local tool = p.Character:FindFirstChildOfClass("Tool")
			if tool then Trunk.put(car, tool, slot) end
		end
	end)
	remote.Parent = RS
end
function Trunk.car(car)
	if not Rules.trunk or not info(car) then return end
	for _, name in Rules.starter do if Items[name] then Trunk.put(car, Trunk.make(name)) end end
	car.Destroying:Connect(function() for _, t in held[car] or {} do t:Destroy() end held[car] = nil end)
end
local clock = 0
function Trunk.step(dt) -- shuts by itself when you walk off or drive away
	clock += dt
	if clock < .5 then return end
	clock = 0
	for _, car in api.folder:GetChildren() do
		if car:GetAttribute("TrunkOpen") then
			local stay = car.PrimaryPart.AssemblyLinearVelocity.Magnitude < 8
			local any = false
			for _, p in Players:GetPlayers() do if near(p, car) then any = true end end
			if not (stay and any) then Trunk.toggle(car, false) end
		end
	end
end
return Trunk
