--!strict
-- The one place cars are simulated. Runs on the server and on every client, and Roblox replays it when a prediction was wrong.
-- Rules: anything that changes is stored in attributes on the car's root. No clocks, no random, no waiting, no effects in here.
local Players, RunService, RS = game:GetService("Players"), game:GetService("RunService"), game:GetService("ReplicatedStorage")
local Kit = RS:WaitForChild("CarKit")
local Core, Config = require(Kit:WaitForChild("Core")) :: any, require(Kit:WaitForChild("Config")) :: any
local Smash = require(Kit:WaitForChild("Smash")) :: any -- cars against breakable things
local S = Config.S
local Sim = { out = {}, specs = {}, styles = {}, actions = require(Kit:WaitForChild("Actions")) :: any }
Sim.CONTEXT = "Driving"
local SERVER = RunService:IsServer()
local NONE = Enum.PredictionStatus.None

for _, c in Config.cars do
	Sim.specs[c.spec] = require(Kit.vehicles:WaitForChild(c.spec)) :: any
	local style = Sim.specs[c.spec].style
	Sim.styles[c.spec] = require(Kit.styles:WaitForChild(style)) :: any
end

-- a car's remembered numbers travel three at a time, which is far cheaper than one attribute each
local packs = {}
for name in Sim.specs do
	local list = table.clone(Core.FIELDS)
	local extra = {}
	for k in Sim.styles[name].state or {} do table.insert(extra, k) end
	table.sort(extra)
	for _, k in extra do table.insert(list, k) end
	packs[name] = list
end
Sim.packs = packs

function Sim.read(root: BasePart, name: string)
	local s, list = {}, packs[name]
	for n = 1, #list, 3 do
		local v = root:GetAttribute("s" .. n) :: Vector3?
		if not v then return Core.state(Sim.specs[name], Sim.styles[name]) end
		s[list[n]] = v.X
		if list[n + 1] then s[list[n + 1]] = v.Y end
		if list[n + 2] then s[list[n + 2]] = v.Z end
	end
	return s
end
function Sim.write(root: BasePart, name: string, s)
	local list = packs[name]
	for n = 1, #list, 3 do
		local v = Vector3.new(s[list[n]], s[list[n + 1]] or 0, s[list[n + 2]] or 0)
		if root:GetAttribute("s" .. n) ~= v then root:SetAttribute("s" .. n, v) end
	end
end

local ray = RaycastParams.new()
ray.CollisionGroup = "WheelRay" -- sees the world, not cars or people
ray.IgnoreWater = true
local wetTag = "Wet"
local function cast(o: Vector3, d: Vector3, len: number)
	local hit = workspace:Raycast(o * S, d * (len * S), ray)
	if not hit then return end
	return hit.Distance / S, hit.Normal, hit.Instance:HasTag(wetTag) and Config.wet or Config.surfaces[hit.Material] or Config.road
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
	if m and m.a == a and m.b == b and m.c == c and m.d == hd and m.from == spec and not Sim.tuned then return m.spec end
	local o = table.clone(spec)
	o.power, o.pull, o.ride, o.wobble = a.X, b.X, b.Y, hd
	o.tyres = table.clone(spec.tyres) o.tyres.grip *= a.Y
	o.brakes = table.clone(spec.brakes) o.brakes.torque *= a.Z
	o.susp = table.clone(spec.susp) o.susp.spring = { spec.susp.spring[1] * b.Z, spec.susp.spring[2] * b.Z }
	o.aero = table.clone(spec.aero) o.aero.drag *= c.Y
	if spec.boost then o.boost = table.clone(spec.boost) o.boost.push *= c.X end
	o.flat = c.Z ~= 0 and c.Z or nil
	made[root] = { a = a, b = b, c = c, d = hd, from = spec, spec = o }
	return o
end

local IDLE = Vector3.zero
local up = Vector3.yAxis
local function stepCar(car: Model, root: BasePart, dt: number, others)
	local name = car:GetAttribute("Spec") :: string
	local spec, style = Sim.specs[name], Sim.styles[name]
	if not spec then return end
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
	local held = bit32.btest(bits, 32)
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
	local s = Sim.read(root, name)
	local out = Sim.out[root]
	if not out then out = {} Sim.out[root] = out end
	local dv, dw = Core.step(spec, style, s, {
		right = cf.RightVector, up = cf.UpVector, look = cf.LookVector, pos = cf.Position / S, vel = (v + w:Cross(arm)) / S, ang = w,
	}, {
		throttle = pedals.X, brake = pedals.Y, steer = pedals.Z,
		hand = bit32.btest(bits, 1), boost = bit32.btest(bits, 2), up = bit32.btest(bits, 4), down = bit32.btest(bits, 8), analog = bit32.btest(bits, 16),
	}, cast, dt, out)
	out.s = s
	-- the core has its own gravity, so hand back what Roblox is about to add
	root.AssemblyAngularVelocity = w + dw
	root.AssemblyLinearVelocity = v + dv * S - dw:Cross(arm) + up * (workspace.Gravity * dt)
	Sim.write(root, name, s)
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
