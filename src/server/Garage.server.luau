-- Makes the cars, lets people in and out, and passes tuning changes on. Everything here is outside the predicted simulation.
local Players, RunService, RS, Physics = game:GetService("Players"), game:GetService("RunService"), game:GetService("ReplicatedStorage"), game:GetService("PhysicsService")
local Kit = RS:WaitForChild("CarKit")
local Config, Sim = require(Kit.Config), require(RS:WaitForChild("Simulation"))
local S = Config.S
local folder = workspace:FindFirstChild("Cars") or Instance.new("Folder")
folder.Name, folder.Parent = "Cars", workspace
for _, g in { "WheelRay", "Car", "Person", "Rider", "Ghost" } do pcall(function() Physics:RegisterCollisionGroup(g) end) end
Physics:CollisionGroupSetCollidable("WheelRay", "Car", false)
Physics:CollisionGroupSetCollidable("WheelRay", "Person", false)
Physics:CollisionGroupSetCollidable("WheelRay", "Rider", false)
-- Ghost is for drawn-only copies of people. A Humanoid keeps turning its torso solid again, so CanCollide = false is not enough.
for _, g in { "Default", "WheelRay", "Car", "Person", "Rider", "Ghost" } do Physics:CollisionGroupSetCollidable("Ghost", g, false) end
Physics:CollisionGroupSetCollidable("Car", "Rider", false) -- getting in or out: you must not shove the car from inside it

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
	local k, shift = Config.fit(spec, look)
	for _, q in { { "DriverSeat", look.seat }, { "PassengerSeat", look.mate } } do
		local seat = Instance.new("Seat")
		seat.Name, seat.Size, seat.Transparency, seat.CanCollide, seat.CanTouch, seat.Massless, seat.CollisionGroup = q[1], Vector3.new(1.4, .4, 1.4), 1, false, false, true, "Car"
		seat.CFrame = root.CFrame * CFrame.new(q[2] * k + shift)
		seat.Parent = car
		local c = Instance.new("WeldConstraint") c.Part0, c.Part1, c.Parent = root, seat, seat
	end
	Sim.write(root, specName, require(Kit.Core).state(spec, Sim.styles[specName]))
	car.Parent = folder
	return car
end
-- One file per feature in systems/. Each may have: start(api), car(car) for every car that appears, step(dt) after each physics step.
local api = { Sim = Sim, Config = Config, folder = folder, spawnCar = spawnCar }
local systems = {}
api.systems = systems
local function call(what, ...) for name, m in systems do if m[what] then local ok, e = xpcall(m[what], debug.traceback, ...) if not ok and not m["bad" .. what] then m["bad" .. what] = true warn(("system %s.%s: %s"):format(name, what, e)) end end end end

local spots = workspace:WaitForChild("World"):WaitForChild("Spots")
for n, c in Config.cars do spawnCar(c, spots[tostring(n)].CFrame * CFrame.new(0, -spots[tostring(n)].Size.Y / 2, 0)) end

-- people
local function person(char)
	local function tag(p) if p:IsA("BasePart") then p.CollisionGroup = "Person" end end
	for _, p in char:GetDescendants() do tag(p) end
	char.DescendantAdded:Connect(tag)
end
local function group(char, name) for _, p in char:GetDescendants() do if p:IsA("BasePart") then p.CollisionGroup = name end end end
local function seatOf(char) local h = char and char:FindFirstChildOfClass("Humanoid") return h and h.SeatPart, h end
local SEATED = .72 -- blocky avatars are about twice as wide as a real car seat, so they ride a little smaller
local function leave(player)
	local char = player.Character
	local seat, h = seatOf(char)
	if not seat then return end
	h:SetStateEnabled(Enum.HumanoidStateType.Jumping, true)
	local root = seat.Parent:FindFirstChild("Root")
	local side = root and root.CFrame:PointToObjectSpace(seat.Position).X < 0 and -1 or 1
	h.Sit = false
	task.delay(.35, function() if char.Parent and not h.SeatPart then group(char, "Person") end end)
	task.wait()
	if char.Parent then char:ScaleTo(1) end
	if not root or not char.Parent then return end
	for _, x in { side, -side } do -- step out on your own side, or the other one if something is in the way
		local at = root.CFrame * CFrame.new(x * 1.75 * S, 2, 0)
		if not workspace:Raycast(root.Position, at.Position - root.Position, (function() local q = RaycastParams.new() q.CollisionGroup = "WheelRay" return q end)()) or x == -side then
			char:PivotTo(CFrame.new(at.Position) * CFrame.Angles(0, math.atan2(-root.CFrame.LookVector.X, -root.CFrame.LookVector.Z), 0))
			break
		end
	end
end
local function enter(player, car)
	local char = player.Character
	local seat, h = seatOf(char)
	if not h or h.Health <= 0 or not car then return end
	if seat then leave(player) task.wait(.1) end
	for _, n in { "DriverSeat", "PassengerSeat" } do
		local st = car:FindFirstChild(n)
		if st and not st.Occupant then
			h:SetStateEnabled(Enum.HumanoidStateType.Jumping, false) -- Space is the handbrake, not a way out of the seat
			group(char, "Rider")
			char:ScaleTo(SEATED)
			st:Sit(h)
			return
		end
	end
end
api.enter, api.leave, api.seatOf = enter, leave, seatOf
local was = {}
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
RunService.PostSimulation:Connect(function(dt)
	call("step", dt)
	for _, p in Players:GetPlayers() do
		if pressed(p, "Door") then
			local seat = seatOf(p.Character)
			if seat then task.spawn(leave, p) else
				local r = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
				local best, d = nil, 16
				for _, car in folder:GetChildren() do local q = r and car.PrimaryPart and (car.PrimaryPart.Position - r.Position).Magnitude if q and q < d then best, d = car, q end end
				if best then task.spawn(enter, p, best) end
			end
		end
		for n, c in Config.cars do if pressed(p, "Car" .. n) then local car = folder:FindFirstChild(c.id) if car then task.spawn(enter, p, car) end end end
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
	local t = Sim.specs[spec]
	if not t or type(path) ~= "string" or type(value) ~= "number" or value ~= value then return end
	local keys = path:split(".")
	for n = 1, #keys - 1 do t = t[keys[n]] if type(t) ~= "table" then return end end
	local k = keys[#keys]
	if i then t = t[k] k = i end
	if type(t) ~= "table" or type(t[k]) ~= "number" then return end
	t[k] = value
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
