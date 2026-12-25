--!strict
-- The one place cars are simulated. Runs on the server and on every client, and Roblox replays it when a prediction was wrong.
-- Rules: anything that changes is stored in attributes on the car's root. No clocks, no random, no waiting, no effects in here.
local Players, RunService, RS = game:GetService("Players"), game:GetService("RunService"), game:GetService("ReplicatedStorage")
local Kit = RS:WaitForChild("CarKit")
local Build, Config = require(Kit:WaitForChild("Build")) :: any, require(Kit:WaitForChild("Config")) :: any
local Rules = require(Kit:WaitForChild("Rules")) :: any
local Smash = require(Kit:WaitForChild("Smash")) :: any -- cars against breakable things
local S = Config.S
local Sim = { out = {}, specs = {}, styles = {}, actions = require(Kit:WaitForChild("Actions")) :: any }
Sim.CONTEXT = "Driving"
local SERVER = RunService:IsServer()
local NONE = Enum.PredictionStatus.None

-- Every car (kit/vehicles) with every style (kit/styles). Sim.specs["Skyline/Fury"] is one pair, Sim.specs["Skyline"] the car in its first style.
-- Sim.styles[name] = { row, model, hooks, list }: list is the order its remembered numbers travel in, three to an attribute.
Sim.order = {} -- style names, for menus
Sim.version = 0 -- goes up when a number is tuned, so worked-out tables are made again
for _, m in Kit:WaitForChild("styles"):GetChildren() do
	local row = require(m) :: any
	local model, hooks = Build.models[row.model], row.behaviour and require(Kit:WaitForChild("behaviours"):WaitForChild(row.behaviour)) :: any or {}
	local list, extra = table.clone(model.FIELDS), {}
	for k in hooks.state or {} do table.insert(extra, k) end
	table.sort(extra)
	for _, k in extra do table.insert(list, k) end
	Sim.styles[row.name] = { row = row, model = model, hooks = hooks, list = list }
	table.insert(Sim.order, row.name)
end
table.sort(Sim.order)
Sim.first = {} -- the style each car starts in: Config row `style`, else Simcade
for _, c in Config.cars do
	if not Sim.specs[c.spec] then
		local car = Build.car(c.facts or require(Kit.vehicles:WaitForChild(c.spec)), c.scale)
		for name, st in Sim.styles do Sim.specs[c.spec .. "/" .. name] = Build.spec(car, st.row) end
		Sim.first[c.spec] = Sim.styles[c.style] and c.style or "Simcade"
		Sim.specs[c.spec] = Sim.specs[c.spec .. "/" .. Sim.first[c.spec]]
	end
end
function Sim.style(root: BasePart): string
	local n = root:GetAttribute("Style") :: string?
	return n and Sim.styles[n] and n or Sim.first[(root.Parent :: Model):GetAttribute("Spec")]
end
function Sim.key(root: BasePart): string return tostring((root.Parent :: Model):GetAttribute("Spec")) .. "/" .. tostring(Sim.style(root)) end
function Sim.spec(root: BasePart) return Sim.specs[Sim.key(root)] end
-- Big numbers travel small. Roblox replays a step when an attribute is off by a fixed small amount, and for revs or newtons that is nothing.
-- Powers of two, so no digit is lost.
local SMALL = { rpm = 1024, gF = 8192, gR = 8192 }
-- where one remembered number sits on the root: attribute name, axis, and what to multiply it by. nil when this style has no such number
function Sim.slot(style: string, key: string)
	local n = table.find(Sim.styles[style].list, key)
	if n then return "s" .. (n - (n - 1) % 3), ({ "X", "Y", "Z" })[(n - 1) % 3 + 1], SMALL[key] or 1 end
	return
end
-- change one number of one pair, on the server and on every client
function Sim.tune(key: string, path: string, i: number?, value: number): boolean
	local t = Sim.specs[key]
	local keys = path:split(".")
	for n = 1, #keys - 1 do t = type(t) == "table" and t[keys[n]] end
	local k: any = keys[#keys]
	if i and type(t) == "table" then t = t[k] k = i end
	if type(t) ~= "table" or type(t[k]) ~= "number" then return false end
	t[k] = value
	Sim.version += 1
	Build.models.Fury.forget()
	return true
end

function Sim.read(root: BasePart)
	local name = Sim.style(root)
	local st = Sim.styles[name]
	local s, list = {}, st.list
	for n = 1, #list, 3 do
		local v = root:GetAttribute("s" .. n) :: Vector3?
		if not v then return st.model.state(Sim.spec(root), st.hooks) end
		s[list[n]] = v.X
		if list[n + 1] then s[list[n + 1]] = v.Y end
		if list[n + 2] then s[list[n + 2]] = v.Z end
	end
	for k, by in SMALL do if s[k] then s[k] *= by end end
	return s
end
function Sim.write(root: BasePart, s)
	local list = Sim.styles[Sim.style(root)].list
	for n = 1, #list, 3 do
		local a, b, c = list[n], list[n + 1], list[n + 2]
		local v = Vector3.new(s[a] / (SMALL[a] or 1), (s[b] or 0) / (SMALL[b] or 1), (s[c] or 0) / (SMALL[c] or 1))
		if root:GetAttribute("s" .. n) ~= v then root:SetAttribute("s" .. n, v) end
	end
end

-- server: another style on a car, moving or not. Speed, gear, revs and steering carry over, the rest starts fresh
local KEEP = { "steer", "delta", "w1", "w2", "w3", "w4", "gear", "rpm", "gas" }
function Sim.setStyle(root: BasePart, name: string): boolean
	local st = Sim.styles[name]
	if not st or Sim.style(root) == name then return false end
	local was = Sim.read(root)
	root:SetAttribute("Style", name)
	local s = st.model.state(Sim.spec(root), st.hooks)
	for _, k in KEEP do s[k] = was[k] end
	-- an automatic left in reverse would drive backwards on W once the gears are manual
	if s.gear < 0 and Sim.spec(root).gears.manual and root.CFrame.LookVector:Dot(root.AssemblyLinearVelocity) > -7 then s.gear = 1 end
	Sim.write(root, s)
	return true
end

local ray = RaycastParams.new()
ray.CollisionGroup = "WheelRay" -- sees the world, not cars or people
ray.IgnoreWater = true
local wetTag = "Wet"
local mixed = {} :: any -- a surface under a sky, worked out once
local function under(surf, sky: string)
	local t = mixed[sky]
	if not t then t = {} mixed[sky] = t end
	if not t[surf] then
		local w, o = Config.weather[sky], table.clone(surf)
		o.grip *= w.grip o.drag *= w.drag
		if o.name == "road" then o.name = w.road end
		t[surf] = o
	end
	return t[surf]
end
local function cast(o: Vector3, d: Vector3, len: number)
	local hit = workspace:Raycast(o * S, d * (len * S), ray)
	if not hit then return end
	local surf = hit.Instance:HasTag(wetTag) and Config.wet or Config.surfaces[hit.Material] or Config.road
	local sky = workspace:GetAttribute("Weather")
	return hit.Distance / S, hit.Normal, sky and Config.weather[sky] and under(surf, sky) or surf
end

local function num(v: any, lo: number, hi: number): number
	v = tonumber(v) or 0
	return v == v and math.clamp(v, lo, hi) or 0
end
local function readInput(player: Player)
	local c = player:FindFirstChild(Sim.CONTEXT)
	if not c then return Vector3.zero, 0 end
	local function g(n) local a = c:FindFirstChild(n) :: InputAction? return a and a:GetState() end
	local stick = g("SteerStick") :: any
	local analog = typeof(stick) == "Vector2" and stick.Magnitude > .12
	local steer = analog and num(math.sign(stick.X) * math.max(0, math.abs(stick.X) - .1) / .9, -1, 1) or num(g("Steer"), -1, 1)
	local bits = (g("Hand") and 1 or 0) + (g("Boost") and 2 or 0) + (g("GearUp") and 4 or 0) + (g("GearDown") and 8 or 0) + (analog and 16 or 0) + (g("Reset") and 32 or 0)
	return Vector3.new(num(g("Throttle"), 0, 1), num(g("Brake"), 0, 1), steer), bits
end
function Sim.driver(car: Model): Player?
	local seat = car:FindFirstChild("DriverSeat") :: Seat?
	local h = seat and seat.Occupant
	return h and Players:GetPlayerFromCharacter(h.Parent) or nil
end

-- What parts and damage do to one car's driving. Written by the server as attributes on Root, so it is predicted like everything else.
-- tuneA / hurtA = (power, grip, brakes) multipliers. tuneB / hurtB = (steering pull in radians, ride height in metres, spring stiffness multiplier).
-- tuneC / hurtC = (boost multiplier, drag multiplier, flat tyres as bits: 1 FL, 2 FR, 4 RL, 8 RR). Leave an attribute out when nothing changed.
-- hurtD = how far bent wheels shake the steering, in radians.
local ONE, NEUTRAL = Vector3.one, Vector3.new(0, 0, 1)
local made = setmetatable({}, { __mode = "k" }) :: any
function Sim.modded(root: BasePart, spec)
	local g = function(n) return root:GetAttribute(n) :: Vector3? end
	local ta, ha, tb, hb, tc, hc = g("tuneA"), g("hurtA"), g("tuneB"), g("hurtB"), g("tuneC"), g("hurtC")
	local hd = root:GetAttribute("hurtD") :: number?
	if not (ta or ha or tb or hb or tc or hc or hd) then return spec end
	local a = (ta or ONE) * (ha or ONE)
	local p, q = tb or NEUTRAL, hb or NEUTRAL
	local b = Vector3.new(p.X + q.X, p.Y + q.Y, p.Z * q.Z)
	local r, u = tc or Vector3.new(1, 1, 0), hc or Vector3.new(1, 1, 0)
	local c = Vector3.new(r.X * u.X, r.Y * u.Y, bit32.bor(r.Z, u.Z))
	local m = made[root]
	if m and m.a == a and m.b == b and m.c == c and m.d == hd and m.from == spec and m.version == Sim.version then return m.spec end
	local o = table.clone(spec)
	o.power, o.pull, o.ride, o.wobble, o.stiff = (spec.power or 1) * a.X, b.X, b.Y, hd, b.Z
	o.tyres = table.clone(spec.tyres) o.tyres.grip *= a.Y
	o.brakes = table.clone(spec.brakes) o.brakes.torque *= a.Z
	o.susp = table.clone(spec.susp) o.susp.spring = { spec.susp.spring[1] * b.Z, spec.susp.spring[2] * b.Z }
	o.aero = table.clone(spec.aero) o.aero.drag *= c.Y
	if spec.boost then o.boost = table.clone(spec.boost) o.boost.push *= c.X end
	o.flat = c.Z ~= 0 and c.Z or nil
	made[root] = { a = a, b = b, c = c, d = hd, from = spec, version = Sim.version, spec = o }
	return o
end

local IDLE = Vector3.zero
local up = Vector3.yAxis
local function stepCar(car: Model, root: BasePart, dt: number, others)
	local spec = Sim.spec(root)
	if not spec then return end
	local style = Sim.styles[Sim.style(root)]
	spec = Sim.modded(root, spec)
	local player = Sim.driver(car)
	local pedals, bits
	if player and (SERVER or player == Players.LocalPlayer) then
		pedals, bits = readInput(player)
		if root:GetAttribute("i1") ~= pedals then root:SetAttribute("i1", pedals) end
		if root:GetAttribute("i2") ~= bits then root:SetAttribute("i2", bits) end
	elseif player or root:GetAttribute("bot") then -- another player, or the test robot
		pedals, bits = root:GetAttribute("i1") or IDLE, root:GetAttribute("i2") or 0
	else
		pedals, bits = IDLE, 1 -- parked: handbrake on
	end
	if root:GetAttribute("Work") then pedals, bits = IDLE, 1 end -- the sticks move the arm now, see kit/Rigs
	-- a parked car that has settled costs nothing until somebody comes close
	if not player and not root:GetAttribute("bot") then
		local quiet = root:GetAttribute("quiet") or 0
		local near = false
		for _, o in others do
			if o ~= root and not o.Anchored then
				local d = (o.Position - root.Position).Magnitude
				if d < 24 + o.AssemblyLinearVelocity.Magnitude * .35 then near = true break end
			end
		end
		if root.Anchored then
			if not near then return end
			root.Anchored = false
			quiet = 0
		elseif not near and root.AssemblyLinearVelocity.Magnitude < .25 and root.AssemblyAngularVelocity.Magnitude < .05 then
			quiet += 1
			if quiet > 60 then root.Anchored = true end
		else
			quiet = 0
		end
		root:SetAttribute("quiet", quiet)
		if root.Anchored then return end
	elseif root.Anchored then
		root.Anchored = false
	end

	local cf = root.CFrame
	local held = Rules.flip == "key" and bit32.btest(bits, 32)
	if held and not root:GetAttribute("resetWas") then
		local f = Vector3.new(cf.LookVector.X, 0, cf.LookVector.Z)
		f = f.Magnitude > .1 and f.Unit or Vector3.new(0, 0, -1)
		cf = CFrame.lookAlong(cf.Position + up * 4, f)
		root.CFrame = cf
		root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	end
	if root:GetAttribute("resetWas") ~= held then root:SetAttribute("resetWas", held) end

	-- people in the seats move the real centre of mass a little, so convert to and from the car's own centre
	local com = root.AssemblyCenterOfMass
	local arm = cf.Position - com
	local w = root.AssemblyAngularVelocity
	local v = root.AssemblyLinearVelocity
	local s = Sim.read(root)
	local out = Sim.out[root]
	if not out then out = {} Sim.out[root] = out end
	local dv, dw = style.model.step(spec, style.hooks, s, {
		right = cf.RightVector, up = cf.UpVector, look = cf.LookVector, pos = cf.Position / S, vel = (v + w:Cross(arm)) / S, ang = w,
	}, {
		throttle = pedals.X, brake = pedals.Y, steer = spec.tracks and 0 or pedals.Z,
		hand = bit32.btest(bits, 1), boost = bit32.btest(bits, 2), up = bit32.btest(bits, 4), down = bit32.btest(bits, 8), analog = bit32.btest(bits, 16),
	}, cast, dt, out)
	out.s = s
	if spec.tracks and cf.UpVector.Y > .3 then -- tracks turn by driving their two sides at different speeds, standing still too
		local back = s.gear < 0 and -1 or 1
		local turn = -pedals.Z * back * spec.tracks.turn - w:Dot(up)
		dw += cf.UpVector * math.clamp(turn, -1, 1) * math.min(1, spec.tracks.bite * dt)
	end
	-- the car models have their own gravity, so hand back what Roblox is about to add
	root.AssemblyAngularVelocity = w + dw
	root.AssemblyLinearVelocity = v + dv * S - dw:Cross(arm) + up * (workspace.Gravity * dt)
	Sim.write(root, s)
end

function Sim.step(dt: number)
	local folder = workspace:FindFirstChild("Cars")
	if not folder then return end
	local roots = {}
	for _, car in folder:GetChildren() do
		local r = car:FindFirstChild("Root") :: BasePart?
		if r then table.insert(roots, r) end
	end
	for _, root in roots do
		if SERVER or RunService:GetPredictionStatus(root) ~= NONE then
			stepCar(root.Parent :: Model, root, dt, roots)
			if not root.Anchored then Smash.step(root, Sim.specs[(root.Parent :: Model):GetAttribute("Spec")]) end
		end
	end
end

local function addInput(player: Player)
	if player:FindFirstChild(Sim.CONTEXT) then return end
	local c = Instance.new("InputContext")
	c.Name = Sim.CONTEXT
	for _, a in Sim.actions :: { any } do
		local action = Instance.new("InputAction")
		action.Name, action.Type = a[1], a[2]
		for _, k in a.keys do local b = Instance.new("InputBinding") b.KeyCode = k b.Parent = action end
		for _, p in a.pairs or {} do local b = Instance.new("InputBinding") b.Up = p[1] if p[2] then b.Down = p[2] end b.Parent = action end
		if a.touch then local b = Instance.new("InputBinding") b.Name = "Touch" b.Type = Enum.InputBindingType.Scriptable b.Parent = action end
		action.Parent = c
	end
	c.Parent = player
end
function Sim.Start()
	if SERVER then
		Players.PlayerAdded:Connect(addInput)
		for _, p in Players:GetPlayers() do addInput(p) end
	end
	RunService:BindToSimulation(Sim.step, Enum.StepFrequency.Hz60)
end
return Sim
