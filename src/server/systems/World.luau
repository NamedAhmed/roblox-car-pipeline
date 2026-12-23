-- Server side of breakable things: gives them their number, decides what breaks, tells everyone, and stands them up again.
-- Others use: api.systems.World.hit(part, position, direction, strength, player), .blast(position, radius, strength, player), .put(kind, cframe), .ragdoll(character, velocity, seconds)
local CS, Players, RS, Physics = game:GetService("CollectionService"), game:GetService("Players"), game:GetService("ReplicatedStorage"), game:GetService("PhysicsService")
local Kit = RS:WaitForChild("CarKit")
local B, Smash = require(Kit:WaitForChild("Breakables")), require(Kit:WaitForChild("Smash"))
local S = require(Kit.Config).S
local World = {}
local api, event
local count, nextId = 0, 0
local down, heavy, moved = {}, {}, {}

local function prepare(inst)
	if inst:GetAttribute("Id") or not inst:IsDescendantOf(workspace) then return end
	local row = B.kinds[inst:GetAttribute("Kind")] or B.fallback
	local parts = inst:GetDescendants()
	table.insert(parts, inst)
	for _, p in parts do
		if p:IsA("BasePart") then
			p.CollisionGroup = row.heavy and "Heavy" or "Prop"
			if row.heavy then
				local v = p.Size.X * p.Size.Y * p.Size.Z
				p.CustomPhysicalProperties = PhysicalProperties.new(math.clamp(row.mass / v, .1, 100), .55, .02, 3, 1)
			end
			p.Anchored = not row.heavy
		end
	end
	nextId += 1
	inst:SetAttribute("Id", nextId)
end
local function solid(rec, on) -- people walk into it and bullets find it only while it stands
	local list = rec.inst:GetDescendants()
	table.insert(list, rec.inst)
	for _, p in list do if p:IsA("BasePart") and (not rec.was or rec.was[p] ~= nil or not on) then
		rec.was = rec.was or {}
		if not on then rec.was[p] = { p.CanCollide, p.CanQuery } p.CanCollide, p.CanQuery = false, false
		elseif rec.was[p] then p.CanCollide, p.CanQuery = rec.was[p][1], rec.was[p][2] end
	end end
	if on then rec.was = nil end
end
-- velocity: studs a second of whatever hit it. at: where. bend: only lean it over
local function smash(rec, velocity, at, bend, who)
	if rec.inst:GetAttribute("Down") or rec.row.heavy then return end
	count += 1
	rec.hurt = nil
	rec.inst:SetAttribute("Lean", bend and velocity or nil)
	rec.inst:SetAttribute("Down", workspace:GetServerTimeNow())
	solid(rec, false)
	down[rec] = os.clock()
	event:FireAllClients(rec.id, velocity, at, bend or false, count)
	if bend then return end
	-- whatever stood on top comes down too
	local top = rec.cf.Y + rec.size.Y / 2
	for _, o in Smash.byId do
		if o ~= rec and not o.row.heavy and math.abs(o.cf.Y - o.size.Y / 2 - top) < .5 then
			local d = o.cf.Position - rec.cf.Position
			if math.abs(d.X) < (rec.size.X + o.size.X) * .4 and math.abs(d.Z) < (rec.size.Z + o.size.Z) * .4 then smash(o, velocity * .35, o.cf.Position - Vector3.yAxis * o.size.Y * .4, false, who) end
		end
	end
end

local function unit(v) return typeof(v) == "Vector3" and v == v and v.Magnitude > .001 and v.Magnitude < 1e5 and v.Unit or nil end
function World.hit(part, position, direction, strength, player)
	local rec = Smash.find(part)
	local dir = unit(direction)
	strength = tonumber(strength) or 1
	if not rec or not dir or typeof(position) ~= "Vector3" or strength ~= strength then return false end
	strength = math.clamp(strength, 0, 200)
	if rec.row.heavy then
		local p = part:IsA("BasePart") and part or rec.inst
		if p:IsA("BasePart") then p:ApplyImpulseAtPosition(dir * p.AssemblyMass * math.min(strength * .12, 25), position) end
		return true
	end
	if rec.inst:GetAttribute("Down") then return false end
	rec.hurt = (rec.hurt or 0) + strength
	if rec.hurt < (rec.row.hp or 3) then
		event:FireAllClients(rec.id, dir * 6, position, "chip", 0)
		return true
	end
	smash(rec, dir * math.min(8 + strength * 4, 90), position, false, player)
	return true
end
function World.blast(position, radius, strength, player)
	for _, rec in Smash.byId do
		local d = rec.inst:GetPivot().Position - position
		if d.Magnitude < radius then World.hit(rec.inst, position + d * .8, d + Vector3.yAxis, strength * (1 - d.Magnitude / radius), player) end
	end
end
function World.put(kind, cf)
	local t = RS:FindFirstChild("Breakables") and RS.Breakables:FindFirstChild(kind)
	if not t then return end
	local p = t.Whole:Clone()
	p.Name = kind
	p:PivotTo(cf)
	p.Parent = workspace
	return p
end
function World.ragdoll(...)
	local people = api.systems.WorldPeople
	return people and people.ragdoll(...)
end

function World.start(a)
	api = a
	for _, g in { "Prop", "Heavy" } do pcall(function() Physics:RegisterCollisionGroup(g) end) Physics:CollisionGroupSetCollidable("WheelRay", g, false) Physics:CollisionGroupSetCollidable("Ghost", g, false) end
	Physics:CollisionGroupSetCollidable("Prop", "Car", false) -- the car pays for these in kit/Smash.luau instead, so it never snags
	Physics:CollisionGroupSetCollidable("Prop", "Heavy", false)
	Physics:CollisionGroupSetCollidable("Prop", "Rider", false)
	event = Instance.new("RemoteEvent")
	event.Name, event.Parent = "Smash", RS
	World.event = event
	table.insert(Smash.added, function(rec) if rec.row.heavy then heavy[rec] = rec.inst:GetPivot() end end)
	table.insert(Smash.removed, function(rec) heavy[rec], down[rec] = nil, nil end)
	Smash.start(prepare)
	if game:GetService("RunService"):IsStudio() then -- the command line has its own copy of every module, so tests come in through here
		local b = Instance.new("BindableFunction")
		b.Name, b.Parent, b.OnInvoke = "WorldTest", game.ServerStorage, function(what, ...) return World[what](...) end
	end
end

local before, now = {}, {}
local function crossed(car, root)
	before[root] = before[root] or {}
	local was = before[root]
	Smash.hits(root, now)
	for id in now do
		if not was[id] then
			local rec = Smash.byId[id]
			if rec then
				local v = root.AssemblyLinearVelocity
				local flat = v.Magnitude / S
				local speed, bend = Smash.before(rec.row, api.Sim.specs[car:GetAttribute("Spec")].mass, flat)
				local dir = flat > .2 and v.Unit or root.CFrame.LookVector
				smash(rec, dir * speed * S, rec.cf.Position:Lerp(root.Position, .25), bend, api.Sim.driver(car))
			end
		end
	end
	table.clear(was)
	for id in now do was[id] = true end
end
local function lonely(pos, far)
	for _, p in Players:GetPlayers() do
		local r = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if r and (r.Position - pos).Magnitude < far then return false end
	end
	for _, c in api.folder:GetChildren() do
		local r = c:FindFirstChild("Root")
		if r and (r.Position - pos).Magnitude < (r.Anchored and 25 or far) then return false end
	end
	return true
end
local clock = 0
function World.step(dt)
	for _, car in api.folder:GetChildren() do
		local root = car:FindFirstChild("Root")
		if root and not root.Anchored then crossed(car, root) end
	end
	clock += dt
	if clock < 2 then return end
	clock = 0
	local t = os.clock()
	for root in before do if not root.Parent then before[root] = nil end end
	for rec, at in down do
		if t - at > B.back.after and lonely(rec.cf.Position, B.back.away) then
			down[rec] = nil
			solid(rec, true)
			rec.inst:SetAttribute("Down", nil)
			rec.inst:SetAttribute("Lean", nil)
		end
	end
	for rec, home in heavy do
		local cf = rec.inst:GetPivot()
		if (cf.Position - home.Position).Magnitude > 1 or cf.UpVector:Dot(home.UpVector) < .98 then
			moved[rec] = moved[rec] or t
			if t - moved[rec] > B.back.after and lonely(cf.Position, B.back.away) and lonely(home.Position, B.back.away) then
				moved[rec] = nil
				rec.inst:PivotTo(home)
				for _, p in { rec.inst, unpack(rec.inst:GetDescendants()) } do if p:IsA("BasePart") then p.AssemblyLinearVelocity, p.AssemblyAngularVelocity = Vector3.zero, Vector3.zero end end
			end
		end
	end
end
return World
