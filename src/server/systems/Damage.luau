-- Decides what breaks. Feels a crash from a car's sudden change of speed, finds where it touched, and writes the result as attributes for everyone.
-- On the car: Dents1, Dents2.. = hits and Holes1.. = bullet marks (Dents and Holes count up with each change), Harm_<Part> = stage (1 scuffed, 2 bent or cracked, 3 hanging, 4 off), Broken_<Part>, Smoke 0 to 1, Wreck.
local RS, Physics, Players, Debris = game:GetService("ReplicatedStorage"), game:GetService("PhysicsService"), game:GetService("Players"), game:GetService("Debris")
local Harm = require(RS:WaitForChild("CarKit"):WaitForChild("Harm"))
local Damage = {}
local V, clamp = Vector3.new, math.clamp
local Rules = require(RS.CarKit:WaitForChild("Rules"))
local PER = .85 * Rules.damage -- strength for each m/s of speed lost at once, bounce included: a 50 km/h crash is about 15
local FEEL, LEAST = .55, .6 -- m/s lost in one step before it counts as a crash, and the weakest strength that leaves a mark
local WINDOW = .1 -- one crash takes several steps: add them up this long, then count it once
local DENTS, HOLES, LOOSE = 24, 24, 24 -- most of each we keep
local S, api, pile
local mem = {} -- by car. Not a weak table: Roblox may drop an Instance key while the car still exists
local rng = Random.new()

local function state(car)
	local m = mem[car]
	if m then return m end
	local look = car:GetAttribute("Look") and api.Config.byId[car:GetAttribute("Look")]
	local root = car:FindFirstChild("Root")
	local body = look and RS:WaitForChild("CarBodies"):FindFirstChild(look.body)
	if not (root and body) then return end
	local parts, all = Harm.boxes(body, look, api.Sim.specs[look.spec])
	m = { root = root, look = look, parts = parts, all = all, took = {}, dents = {}, holes = {}, shell = {} }
	for _, n in { "Lower", "Cabin" } do local p = car:FindFirstChild(n) if p then table.insert(m.shell, { cf = root.CFrame:ToObjectSpace(p.CFrame), h = p.Size / 2 }) end end
	mem[car] = m
	car.Destroying:Connect(function() mem[car] = nil end)
	return m
end
local function set(o, name, x) if o:GetAttribute(name) ~= x then o:SetAttribute(name, x) end end
local function round(x) return math.round(x * 1000) / 1000 end

-- damage changes how it drives: pulls to the bent side, wobbles, loses power and grip. Tune here
local function drive(car, m)
	local t = m.took
	local function bent(n) return clamp((t["Wheel" .. n] or 0) / 14, 0, 1) end
	local fl, fr, rl, rr = bent("FL"), bent("FR"), bent("RL"), bent("RR")
	local flat = 0
	for n, id in { "FL", "FR", "RL", "RR" } do if car:GetAttribute("Broken_Wheel" .. id) then flat += 2 ^ (n - 1) end end
	local e = m.parts.Engine
	local eng = clamp((t.Engine or 0) / (e and e.rule.off or 34), 0, 1)
	local mean, most = (fl + fr + rl + rr) / 4, math.max(fl, fr, rl, rr)
	local r = m.root
	if mean == 0 and eng == 0 and flat == 0 then for _, n in { "hurtA", "hurtB", "hurtC", "hurtD" } do set(r, n, nil) end return end
	set(r, "hurtA", V(car:GetAttribute("Wreck") and 0 or round(1 - .5 * eng), round(1 - .12 * mean), round(1 - .2 * (fl + fr) / 2)))
	set(r, "hurtB", V(round(clamp((fr - fl) * .014 + (most > .1 and (m.lean or 0) * .004 or 0), -.016, .016)), round(-.03 * mean), round(1 - .25 * mean)))
	set(r, "hurtC", V(round(1 - .5 * eng), round(1 + .3 * most), flat))
	set(r, "hurtD", round(.012 * most))
end

-- a torn off part becomes one light box on the road. Clients dress it with the real, bent panel
local function drop(car, m, name, b)
	local all = pile:GetChildren()
	if #all >= LOOSE then all[1]:Destroy() end
	local p = Instance.new("Part")
	local size = (b.h * 2 * S):Max(Vector3.one * .15)
	p.Name, p.Size, p.Transparency, p.CollisionGroup, p.CastShadow, p.CanQuery = name, size, 1, "Loose", false, false
	p.CustomPhysicalProperties = PhysicalProperties.new(clamp((b.rule.heavy or 5) / (size.X * size.Y * size.Z), .01, 5), .6, .15)
	p.CFrame = m.root.CFrame * CFrame.new(b.c * S)
	local out = V(b.c.X, .6, b.c.Z * .4).Unit
	p.AssemblyLinearVelocity = m.root:GetVelocityAtPosition(p.Position) * .8 + m.root.CFrame:VectorToWorldSpace(out) * 9
	p.AssemblyAngularVelocity = rng:NextUnitVector() * 5
	local of = Instance.new("ObjectValue") of.Name, of.Value, of.Parent = "Of", car, p
	p.Parent = pile
	Debris:AddItem(p, 90)
end
local function harm(car, m, name, b, amount, side)
	local r = b.rule
	local was = m.took[name] or 0
	local now = was + amount
	m.took[name] = now
	local old = math.abs(car:GetAttribute("Harm_" .. name) or 0)
	local stage = r.off and now >= r.off and 4 or r.hang and b.mesh and now >= r.hang and 3 or r.bent and now >= r.bent and 2 or r.scuff and now >= r.scuff and 1 or 0
	if stage <= old then return end
	set(car, "Harm_" .. name, r.by == "hit" and stage == 3 and side < 0 and -3 or stage)
	if stage < 4 then return end
	if r.inner then set(car, "Wreck", true) return end
	set(car, "Broken_" .. name, true)
	if b.mesh and r.heavy then
		drop(car, m, name, b)
		for n, d in m.look.moving or {} do if d.on == name and m.parts[n] then m.took[n] = 1e3 set(car, "Harm_" .. n, 4) set(car, "Broken_" .. n, true) end end -- its window goes with it
	end
end
local function add(car, m, list, attribute, most, text, s)
	if #list >= most then
		local weak = 1
		for n, q in list do if q.s < list[weak].s then weak = n end end
		if list[weak].s > s then return end
		table.remove(list, weak)
	end
	table.insert(list, { s = s, text = text })
	for n, q in list do set(car, attribute .. n, q.text) end -- one attribute each: a string attribute holds only 50 letters here
	car:SetAttribute(attribute, (car:GetAttribute(attribute) or 0) + 1)
end
-- p, d, spots in metres in the car's own space
local function crash(car, m, p, d, s, w, h, spots)
	if s < LEAST then return end
	s = math.min(s, 60)
	add(car, m, m.dents, "Dents", DENTS, Harm.pack({ p = p, d = d, s = s, w = w, h = h, seed = rng:NextInteger(0, 999) }), s)
	if math.abs(p.X) > .15 then m.lean = math.sign(p.X) elseif not m.lean then m.lean = rng:NextInteger(0, 1) * 2 - 1 end
	local reach = clamp(.3 + .05 * s, .3, 1.5)
	for name, b in m.parts do
		local gap = 1e3
		for _, q in spots do gap = math.min(gap, Harm.gap(q, b)) end
		local f = s * clamp(1 - gap / reach, 0, 1) * (s < 1.5 and .6 or 1) + (b.rule.shock or 0) * math.max(0, s - 14) * .6
		if f > 0 then harm(car, m, name, b, f, p.X) end
	end
	local e = m.parts.Engine
	if e then local x = clamp(((m.took.Engine or 0) - e.rule.bent) / (e.rule.off - e.rule.bent), 0, 1) set(car, "Smoke", x > 0 and round(.2 + .8 * x) or nil) end
	drive(car, m)
end

local params = RaycastParams.new()
params.FilterType, params.CollisionGroup, params.RespectCanCollide = Enum.RaycastFilterType.Exclude, "Car", true
-- where the shell touched: look out through it, against the push, from many spots
local function touch(car, m, from, push, margin)
	local skip = { car, pile }
	for _, p in Players:GetPlayers() do if p.Character then table.insert(skip, p.Character) end end
	params.FilterDescendantsInstances = skip
	local side = push:Cross(Vector3.yAxis)
	side = side.Magnitude > .3 and side.Unit or Vector3.xAxis
	local up = side:Cross(push)
	local found, near = {}, 1e3
	for _, b in m.shell do
		local function ext(a) return math.abs(a.X) * b.h.X + math.abs(a.Y) * b.h.Y + math.abs(a.Z) * b.h.Z end
		for i = -4, 4 do for j = -1, 1 do
			local at = b.cf.Position + side * (i / 4 * .97 * ext(side)) + up * (j * .9 * ext(up))
			-- walk to where this line leaves the box; lines that miss the box do not count
			local q, go = at - b.cf.Position, -push
			local a, z = -1e3, 1e3
			for _, ax in { "X", "Y", "Z" } do
				local g = go[ax]
				if math.abs(g) < 1e-4 then if math.abs(q[ax]) > b.h[ax] then z = -1e4 end
				else local t1, t2 = (-b.h[ax] - q[ax]) / g, (b.h[ax] - q[ax]) / g a, z = math.max(a, math.min(t1, t2)), math.min(z, math.max(t1, t2)) end
			end
			if z <= a then continue end
			local edge, back = at + go * z, 1.5
			local hit = workspace:Raycast(from * (edge - go * back), from:VectorToWorldSpace(go) * (back + margin), params)
			if hit and not hit.Instance.Parent:FindFirstChildOfClass("Humanoid") then
				local gap = hit.Distance - back
				near = math.min(near, gap)
				table.insert(found, { p = edge / S, gap = gap, n = from:VectorToObjectSpace(hit.Normal), world = hit.Normal, low = j == -1 })
			end
		end end
	end
	local spots, mid, n, world, high = {}, Vector3.zero, Vector3.zero, Vector3.zero, false
	for _, f in found do if f.gap < near + .9 then table.insert(spots, f.p) mid += f.p n += f.n world += f.world high = high or not f.low end end
	if #spots == 0 then return end
	mid /= #spots
	local w, h = 0, 0
	for _, p in spots do w = math.max(w, math.abs((p - mid):Dot(side))) h = math.max(h, math.abs((p - mid):Dot(up))) end
	local d = push + n / #spots
	return { p = mid, d = d.Magnitude > .2 and d.Unit or push, w = w + .1, h = h + .1, spots = spots, floor = world.Unit.Y > .7, high = high }
end
local function sense(car, dt)
	local m = state(car)
	if not m then return end
	local r = m.root
	local v, cf = r.AssemblyLinearVelocity, r.CFrame
	local was, from, asleep = m.v, m.cf, m.asleep
	m.v, m.cf, m.asleep = v, cf, r.Anchored
	local reset = r:GetAttribute("resetWas")
	if reset and not m.reset and car:GetAttribute("Wreck") then Damage.repair(car) end
	m.reset = reset
	if not was or asleep or r.Anchored or reset or (cf.Position - from.Position).Magnitude > was.Magnitude * dt * 3 + 4 then m.start = nil return end
	if m.start then
		m.left -= dt
		if m.left > 0 then return end
		local s = (v - m.start).Magnitude / S * PER
		local c = m.at
		m.start = nil
		if c.floor then s -= 9 elseif not c.high then s *= .5 end -- landings and kerbs
		crash(car, m, c.p, c.d, s, c.w, c.h, c.spots)
		return
	end
	local dv = (v - was) / S
	local level = dv - cf.UpVector * dv:Dot(cf.UpVector)
	local steps = math.max(1, dt * 60)
	if level.Magnitude < FEEL * steps and dv.Magnitude < 2.5 * steps then return end
	local fast = was.Magnitude
	for o, q in mem do if o ~= car and q.v and (q.root.Position - cf.Position).Magnitude < 40 then fast = math.max(fast, q.v.Magnitude) end end
	local at = touch(car, m, from, from:VectorToObjectSpace(dv.Unit), 1.2 + fast * dt * 2)
	if not at and level.Magnitude > 4 * steps and v.Magnitude < was.Magnitude then -- it stopped dead but what it hit is already gone: use the side it was moving to
		local go = from:VectorToObjectSpace(-dv.Unit)
		local x = V(m.all.h.X * go.X, 0, m.all.h.Z * go.Z)
		at = { p = m.all.c + x, d = -go, w = .3, h = .2, spots = { m.all.c + x }, high = true }
	end
	if at then m.start, m.left, m.at = was, WINDOW, at end
end

-- For guns and others. position and direction in the world. strength 1 = a bullet, 10 = a 50 km/h crash
function Damage.hit(car, position, direction, strength, player)
	if typeof(car) ~= "Instance" or typeof(position) ~= "Vector3" or typeof(direction) ~= "Vector3" or type(strength) ~= "number" then return end
	if position ~= position or strength ~= strength or not (direction.Magnitude > .001) then return end
	local m = car.Parent == api.folder and state(car)
	if not m then return end
	local cf = m.root.CFrame
	local p, d = cf:PointToObjectSpace(position) / S, cf:VectorToObjectSpace(direction).Unit
	if Harm.gap(p, m.all) > 1.5 then return end
	strength = clamp(strength, 0, 60)
	if strength > 2 then crash(car, m, p, d, strength, .12, .12, { p }) return end
	local best, near = nil, .16 -- a bullet: the part it goes into
	for name, b in m.parts do
		for i = 0, 3 do local g = Harm.gap(p + d * (i * .1), b) + i * .03 + (b.rule.inner and .1 or 0) if g < near then best, near = name, g end end
	end
	if best then harm(car, m, best, m.parts[best], strength * (m.parts[best].rule.bullet or .3), p.X) end
	local e = m.parts.Engine
	if e and Harm.gap(p + d * .5, e) == 0 and best ~= "Engine" then harm(car, m, "Engine", e, strength * (e.rule.bullet or 1), p.X) end
	add(car, m, m.holes, "Holes", HOLES, Harm.pack({ p = p, d = d, s = strength, w = 0, h = 0, seed = 0 }), strength)
	drive(car, m)
end
function Damage.repair(car)
	local m = state(car)
	if not m then return end
	for name in m.parts do set(car, "Harm_" .. name, nil) set(car, "Broken_" .. name, nil) end
	for n = 1, math.max(DENTS, HOLES) do set(car, "Dents" .. n, nil) set(car, "Holes" .. n, nil) end
	for _, n in { "Dents", "Holes", "Smoke", "Wreck" } do set(car, n, nil) end
	for _, p in pile:GetChildren() do if p:FindFirstChild("Of") and p.Of.Value == car then p:Destroy() end end
	m.took, m.dents, m.holes, m.lean, m.start = {}, {}, {}, nil, nil
	drive(car, m)
end

function Damage.start(a)
	api, S = a, a.Config.S
	pcall(function() Physics:RegisterCollisionGroup("Loose") end)
	Physics:CollisionGroupSetCollidable("Loose", "WheelRay", false)
	Physics:CollisionGroupSetCollidable("Loose", "Ghost", false)
	if game:GetService("RunService"):IsStudio() then -- lets tools/play.py call this system
		local b = Instance.new("BindableFunction")
		b.Name, b.Parent = "DamageCall", RS
		b.OnInvoke = function(what, ...) return Damage[what](...) end
	end
	pile = Instance.new("Folder")
	pile.Name, pile.Parent = "LooseParts", workspace
end
function Damage.step(dt)
	for _, car in api.folder:GetChildren() do sense(car, dt) end
end
return Damage
