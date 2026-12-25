-- Makes the cars, lets people in and out, and passes tuning changes on. Everything here is outside the predicted simulation.
local Players, RunService, RS, Physics = game:GetService("Players"), game:GetService("RunService"), game:GetService("ReplicatedStorage"), game:GetService("PhysicsService")
local Kit = RS:WaitForChild("CarKit")
local Config, Sim = require(Kit.Config), require(RS:WaitForChild("Simulation"))
local S = Config.S
local People = require(script.Parent:WaitForChild("CarSystems"):WaitForChild("People")) -- seats, doors, getting in and out
local folder = workspace:FindFirstChild("Cars") or Instance.new("Folder")
folder.Name, folder.Parent = "Cars", workspace
for _, g in { "WheelRay", "Car", "Person", "Rider", "Ghost", "Shot" } do pcall(function() Physics:RegisterCollisionGroup(g) end) end
Physics:CollisionGroupSetCollidable("WheelRay", "Car", false)
Physics:CollisionGroupSetCollidable("WheelRay", "Person", false)
Physics:CollisionGroupSetCollidable("WheelRay", "Rider", false)
-- Ghost is for drawn-only copies of people. A Humanoid keeps turning its torso solid again, so CanCollide = false is not enough.
for _, g in { "Default", "WheelRay", "Car", "Person", "Rider", "Ghost" } do Physics:CollisionGroupSetCollidable("Ghost", g, false) end
Physics:CollisionGroupSetCollidable("Shot", "Ghost", false) -- bullets see everything else
Physics:CollisionGroupSetCollidable("Car", "Rider", false) -- getting in or out: you must not shove the car from inside it
Physics:CollisionGroupSetCollidable("Default", "Rider", false) -- legs under the floor must not drag on the road

local function part(props, parent)
	local p = Instance.new("Part")
	p.TopSurface, p.BottomSurface, p.Transparency, p.CanTouch, p.CastShadow, p.Massless = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth, 1, false, false, true
	for k, v in props do p[k] = v end
	p.CollisionGroup = "Car"
	p.Parent = parent
	return p
end
-- Physics shell only. What you see is dressed on each player's own device, so the server stays light.
local function spawnCar(look, cf) -- look: a row of Config.cars. cf: the spot on the road, facing forward
	local specName = look.spec
	local spec = Sim.specs[specName]
	local W = spec.wheels
	local car = Instance.new("Model")
	car.Name = look.id
	car:SetAttribute("Spec", specName)
	car:SetAttribute("Look", look.id)
	local size = Vector3.new(1.3, .5, 2.2) * S
	local root = part({ Name = "Root", Size = size, CanCollide = false, Massless = false, CFrame = cf * CFrame.new(0, spec.cg * S, 0), Anchored = true,
		CustomPhysicalProperties = PhysicalProperties.new(math.clamp(spec.mass / (size.X * size.Y * size.Z), .1, 100), .3, 0) }, car)
	car.PrimaryPart = root
	local mid = (W.base * W.front - W.base * (1 - W.front)) / 2 -- middle of the wheelbase, measured back from the centre of mass
	local smooth = PhysicalProperties.new(.01, .25, .1, 5, 1)
	local function shell(name, w, h, l, bottom, z)
		local p = part({ Name = name, Size = Vector3.new(w, h, l) * S, CFrame = cf * CFrame.new(0, (bottom + h / 2) * S, (mid + z) * S), CanCollide = true, CustomPhysicalProperties = smooth }, car)
		local c = Instance.new("WeldConstraint") c.Part0, c.Part1, c.Parent = root, p, p
	end
	shell("Lower", 1.72, .46, W.base + 1.5, .24, 0)
	shell("Cabin", 1.4, .52, 1.9, .7, .15)
	People.build(car, root, look, spec)
	Sim.write(root, Sim.read(root)) -- nothing there yet, so this lays down a fresh state
	car.Parent = folder
	return car
end
-- One file per feature in systems/. Each may have: start(api), car(car) for every car that appears, step(dt) after each physics step.
local api = { Sim = Sim, Config = Config, folder = folder, spawnCar = spawnCar }
local systems = {}
api.systems = systems
local function call(what, ...) for name, m in systems do if m[what] then local ok, e = xpcall(m[what], debug.traceback, ...) if not ok and not m["bad" .. what] then m["bad" .. what] = true warn(("system %s.%s: %s"):format(name, what, e)) end end end end

-- A part named after the car's number in World.Spots says where it stands. Without a map they stand in a row on whatever is at the origin.
local spots = workspace:FindFirstChild("World") and workspace.World:FindFirstChild("Spots")
local function bay(n)
	local spot = spots and spots:FindFirstChild(tostring(n))
	if spot then return spot.CFrame * CFrame.new(0, -spot.Size.Y / 2, 0) end
	local x = (n - (#Config.cars + 1) / 2) * 16
	local floor = workspace:Raycast(Vector3.new(x, 200, 40), Vector3.yAxis * -500)
	return CFrame.new(x, floor and floor.Position.Y or 0, 40)
end
local bodies = RS:WaitForChild("CarBodies", 10)
for n, c in Config.cars do
	if bodies and bodies:FindFirstChild(c.body) then spawnCar(c, bay(n)) else warn(c.id .. " has no body in ReplicatedStorage.CarBodies, so it was left out") end
end

-- people
local function person(char)
	local function tag(p) if p:IsA("BasePart") then p.CollisionGroup = "Person" end end
	for _, p in char:GetDescendants() do tag(p) end
	char.DescendantAdded:Connect(tag)
end
local was = {}
local at = {} -- which car in the list each player asked for last
Players.PlayerRemoving:Connect(function(p) at[p] = nil end)
local function pressed(player, name)
	local c = player:FindFirstChild(Sim.CONTEXT)
	local a = c and c:FindFirstChild(name)
	local on = a and a:GetState() == true
	local key = player.UserId .. name
	local new = on and not was[key]
	was[key] = on
	return new
end
api.pressed = pressed -- pressed(player, action): true once per press. Each action may have one reader only
-- off the edge of the map: back to the bay, before the engine deletes the car with its driver in it
local function backToBay(car)
	local root = car.Root
	for n, c in Config.cars do
		if c.id == car.Name then
			root.CFrame = bay(n) * CFrame.new(0, Sim.specs[c.spec].cg * S + 1, 0)
			root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
			return
		end
	end
end
RunService.PostSimulation:Connect(function(dt)
	call("step", dt)
	for _, c in folder:GetChildren() do local r = c:FindFirstChild("Root") if r and r.Position.Y < -40 then backToBay(c) end end
	for _, p in Players:GetPlayers() do
		local want
		for n in Config.cars do if n <= 10 and pressed(p, "Car" .. n) then want = n end end
		local step = (pressed(p, "CarNext") and 1 or 0) - (pressed(p, "CarBack") and 1 or 0)
		if step ~= 0 then want = ((at[p] or 0) + step - 1) % #Config.cars + 1 end
		if want then
			at[p] = want
			local car = folder:FindFirstChild(Config.cars[want].id)
			if car then task.spawn(api.enter, p, car) end
		end
	end
end)
local function join(p)
	p.CharacterAdded:Connect(person)
	if p.Character then person(p.Character) end
end
Players.PlayerAdded:Connect(join)
for _, p in Players:GetPlayers() do join(p) end

for _, f in script.Parent:WaitForChild("CarSystems"):GetChildren() do
	local ok, m = pcall(require, f)
	if ok and type(m) == "table" then systems[f.Name] = m if m.start then local good, e = xpcall(m.start, debug.traceback, api) if not good then warn("system " .. f.Name .. ": " .. e) end end else warn("system " .. f.Name .. " did not load: " .. tostring(m)) end
end
for _, c in folder:GetChildren() do call("car", c) end
folder.ChildAdded:Connect(function(c) call("car", c) end)

-- live tuning: only in Studio or for the owner of the place
local tune = Instance.new("RemoteEvent")
tune.Name, tune.Parent = "Tune", RS
tune.OnServerEvent:Connect(function(p, spec, path, i, value)
	if not (RunService:IsStudio() or p.UserId == game.CreatorId) then return end
	if type(spec) ~= "string" or not Sim.specs[spec] or type(path) ~= "string" or type(value) ~= "number" or value ~= value then return end
	if i ~= nil and type(i) ~= "number" or not Sim.tune(spec, path, i, value) then return end
	tune:FireAllClients(spec, path, i, value)
	RS:SetAttribute(("tuned %s %s %s"):format(spec, path, tostring(i or "")):sub(1, 90):gsub("[^%w_]", "_"), value)
end)

-- stress test, Studio only: set workspace attribute Stress to a number of cars, a quarter of them driving in circles
if RunService:IsStudio() then
	local made = {}
	workspace:GetAttributeChangedSignal("Stress"):Connect(function()
		for _, c in made do c:Destroy() end
		made = {}
		local pad = workspace.World.Spots.Stress.Position
		for n = 1, workspace:GetAttribute("Stress") or 0 do
			local moving = n % 4 == 0
			local col, row = (n - 1) % 10, math.floor((n - 1) / 10)
			local c = spawnCar(Config.cars[n % #Config.cars + 1], CFrame.new(pad + Vector3.new(col * 24 - 108, 0, row * -30)))
			if moving then c.Root:SetAttribute("bot", true) c.Root:SetAttribute("i1", Vector3.new(.6, 0, n % 8 == 0 and .7 or -.7)) c.Root:SetAttribute("i2", 0) end
			table.insert(made, c)
		end
	end)
end
