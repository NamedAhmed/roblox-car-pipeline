-- People and cars: a hit makes a person stumble, fall or fly as a ragdoll, then they get up.
-- Numbers are in kit/Breakables.luau, table people. Others use api.systems.World.ragdoll(character, velocity, seconds).
local CS, Players, RS, Physics = game:GetService("CollectionService"), game:GetService("Players"), game:GetService("ReplicatedStorage"), game:GetService("PhysicsService")
local Kit = RS:WaitForChild("CarKit")
local Rules, S = require(Kit:WaitForChild("Breakables")).people, require(Kit.Config).S
local People = {}
local api
local KMH = 3.6 / S -- studs a second to km/h
local limp, safeUntil = {}, setmetatable({}, { __mode = "k" })
local rng = Random.new()

local function setGroup(char, name) for _, p in char:GetDescendants() do if p:IsA("BasePart") then p.CollisionGroup = name end end end
local function ground(pos)
	local q = RaycastParams.new()
	q.CollisionGroup = "WheelRay"
	local h = workspace:Raycast(pos + Vector3.yAxis * 3, Vector3.yAxis * -40, q)
	return h and h.Position
end
-- Turns the driven joints off and lets every limb hang on a ball joint. Works for old Motor6D bodies and for the newer ones that already have ball joints.
local function loosen(char)
	local made, off = {}, {}
	for _, j in char:GetDescendants() do
		if (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) and j.Enabled then
			local a, b
			if j:IsA("Motor6D") then
				if not j.Part0 or not j.Part1 or j.Part0.Name == "HumanoidRootPart" then continue end
				a, b = Instance.new("Attachment"), Instance.new("Attachment")
				a.CFrame, b.CFrame = j.C0, j.C1
				a.Parent, b.Parent = j.Part0, j.Part1
				table.insert(made, a) table.insert(made, b)
			else
				a, b = j.Attachment0, j.Attachment1
				if not a or not b or a.Parent.Name == "HumanoidRootPart" or b.Parent.Name == "HumanoidRootPart" then continue end
			end
			local ball
			for _, c in char:GetDescendants() do if c:IsA("BallSocketConstraint") and (c.Attachment0 == a and c.Attachment1 == b or c.Attachment0 == b and c.Attachment1 == a) then ball = c end end
			if not ball then
				ball = Instance.new("BallSocketConstraint")
				ball.Attachment0, ball.Attachment1 = a, b
				ball.LimitsEnabled, ball.TwistLimitsEnabled = true, true
				local neck = j.Name == "Neck" or j.Name == "Waist"
				ball.UpperAngle, ball.TwistLowerAngle, ball.TwistUpperAngle = neck and 30 or 70, neck and -20 or -45, neck and 20 or 45
				ball.MaxFrictionTorque = 8
				ball.Parent = a.Parent
				table.insert(made, ball)
			end
			j.Enabled = false
			table.insert(off, j)
		end
	end
	return made, off
end
-- cars pass through a person until the two are apart, so nobody is pinned
local passing = setmetatable({}, { __mode = "k" })
local function clear(char, h, r)
	if passing[char] then return end
	passing[char] = true
	setGroup(char, "Ragdoll")
	task.spawn(function()
		for _ = 1, 40 do
			task.wait(.25)
			local near = false
			for _, c in api.folder:GetChildren() do local q = c:FindFirstChild("Root") if q and r.Parent and (q.Position - r.Position).Magnitude < 11 then near = true end end
			if not near or not char.Parent then break end
		end
		passing[char] = nil
		if char.Parent and not limp[char] and not h.SeatPart then setGroup(char, "Person") end
	end)
end
function People.up(char)
	local d = limp[char]
	if not d then return end
	limp[char] = nil
	for _, j in d.off do j.Enabled = true end
	for _, o in d.made do o:Destroy() end
	for p, c in d.solid do if p.Parent then p.CanCollide = c end end
	local h, r = d.h, d.r
	if not char.Parent or h.Health <= 0 or not r.Parent then return end
	local at = r.Position
	local floor = ground(at)
	if floor then at = Vector3.new(at.X, math.max(floor.Y + h.HipHeight + r.Size.Y / 2 + .1, at.Y - 1), at.Z) end
	local look = Vector3.new(r.CFrame.LookVector.X, 0, r.CFrame.LookVector.Z)
	r.CFrame = CFrame.lookAlong(at, look.Magnitude > .1 and look.Unit or Vector3.zAxis)
	r.AssemblyLinearVelocity, r.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	h.PlatformStand = false
	h:ChangeState(Enum.HumanoidStateType.GettingUp)
	safeUntil[char] = os.clock() + Rules.grace
	clear(char, h, r)
end
function People.ragdoll(char, velocity, seconds)
	local h = char and char:FindFirstChildOfClass("Humanoid")
	local r = char and char:FindFirstChild("HumanoidRootPart")
	if not h or not r or typeof(velocity) ~= "Vector3" or velocity ~= velocity then return false end
	if velocity.Magnitude > 220 then velocity = velocity.Unit * 220 end
	seconds = math.clamp(tonumber(seconds) or 2, .3, 12)
	local d = limp[char]
	if not d then
		if h.SeatPart then
			local who = Players:GetPlayerFromCharacter(char)
			if who and api.leave then api.leave(who) else h.Sit = false end
			task.wait()
		end
		h.BreakJointsOnDeath = false
		h.PlatformStand = true
		local made, off = loosen(char)
		d = { h = h, r = r, made = made, off = off, solid = {} }
		limp[char] = d
		for _, p in char:GetDescendants() do
			if p:IsA("BasePart") and p.Parent == char then d.solid[p] = p.CanCollide p.CanCollide = p ~= r end
		end
		setGroup(char, "Ragdoll")
	end
	d.till = math.max(d.till or 0, os.clock() + seconds)
	local spin = Vector3.new(velocity.Z, 0, -velocity.X) * .06
	for _, p in char:GetDescendants() do if p:IsA("BasePart") and not p.Anchored then
		p.AssemblyLinearVelocity = velocity * (.85 + rng:NextNumber() * .3)
		p.AssemblyAngularVelocity = spin
	end end
	return true
end

local function struck(char, h, r, car, root, v)
	local speed = v.Magnitude * KMH
	safeUntil[char] = os.clock() + .6
	local dir = v.Unit
	local side = root.CFrame.RightVector
	local out = side * math.sign(side:Dot(r.Position - root.Position) + .01)
	local people = api.systems.World
	if people and people.event then people.event:FireAllClients(0, v, r.Position, "body", 0) end
	local driver = api.Sim.driver(car)
	if driver then driver:SetAttribute("PeopleHit", (driver:GetAttribute("PeopleHit") or 0) + 1) end
	if speed < Rules.down then
		h:TakeDamage(math.min(Rules.hurt[1], math.max(h.Health - 1, 0)))
		task.spawn(People.ragdoll, char, out * 9 + dir * v.Magnitude * .5 + Vector3.yAxis * 3, .6)
	elseif speed < Rules.fly then
		h:TakeDamage(math.min(Rules.hurt[2], math.max(h.Health - 1, 0)))
		task.spawn(People.ragdoll, char, dir * v.Magnitude * .8 + out * 6 + Vector3.yAxis * 7, 1.8)
	else
		local share = math.clamp((speed - Rules.fly) / (Rules.out - Rules.fly), 0, 1)
		task.spawn(People.ragdoll, char, dir * v.Magnitude * .95 + out * (5 + 6 * share) + Vector3.yAxis * (10 + 16 * share), 2.4 + 1.6 * share)
		if speed >= Rules.out then h:TakeDamage(h.MaxHealth * 2)
		else h:TakeDamage(math.min(Rules.hurt[2] + (Rules.hurt[3] - Rules.hurt[2]) * share, math.max(h.Health - 1, 0))) end
	end
end
local function sheltered(pos)
	for _, s in CS:GetTagged("Safe") do if (s.Position - pos).Magnitude < Rules.safe then return true end end
	return false
end

function People.start(a)
	api = a
	pcall(function() Physics:RegisterCollisionGroup("Ragdoll") end)
	for _, g in { "Ragdoll", "Car", "Person", "Rider", "Ghost", "WheelRay", "Prop" } do pcall(function() Physics:RegisterCollisionGroup(g) end) Physics:CollisionGroupSetCollidable("Ragdoll", g, false) end
	for _, s in workspace:GetDescendants() do if s:IsA("SpawnLocation") then s:AddTag("Safe") end end
	Players.PlayerRemoving:Connect(function(p) if p.Character then limp[p.Character] = nil end end)
end
local fast = {}
local close = setmetatable({}, { __mode = "k" })
function People.check(char, dt)
	local h, r = char:FindFirstChildOfClass("Humanoid"), char:FindFirstChild("HumanoidRootPart")
	if not h or not r or h.Health <= 0 or h.SeatPart or limp[char] or char:GetAttribute("Riding") or (safeUntil[char] or 0) > os.clock() then return end
	for _, c in fast do
		local rel = c.v - r.AssemblyLinearVelocity
		local d = c.root.CFrame:PointToObjectSpace(r.Position - rel * .07) -- a little early, before the bodies touch
		local x, z = math.abs(d.X), math.abs(d.Z - c.mid)
		if d.Y < -4 or d.Y > 5.5 then continue end
		if x < .86 * S + 1 and z < c.half + 1 then
			if rel.Magnitude * KMH >= Rules.stumble then if sheltered(r.Position) then clear(char, h, r) else struck(char, h, r, c.car, c.root, c.v) end end
			return
		elseif x < .86 * S + 4.5 and z < c.half and c.speed > 45 and (close[char] or 0) < os.clock() then
			close[char] = os.clock() + 2
			local who = api.Sim.driver(c.car)
			if who then who:SetAttribute("NearMiss", (who:GetAttribute("NearMiss") or 0) + 1) end
		end
	end
end
function People.step(dt)
	local t = os.clock()
	for char, d in limp do
		local slow = d.r.Parent and d.r.AssemblyLinearVelocity.Magnitude < 7
		if not char.Parent then limp[char] = nil elseif t > d.till and (slow or t > d.till + 4) and d.h.Health > 0 then People.up(char) end
	end
	table.clear(fast)
	for _, car in api.folder:GetChildren() do
		local root = car:FindFirstChild("Root")
		if not root or root.Anchored then continue end
		local v = root.AssemblyLinearVelocity
		local spec = api.Sim.specs[car:GetAttribute("Spec")]
		if v.Magnitude * KMH > Rules.stumble then
			local W = spec.wheels
			table.insert(fast, { car = car, root = root, v = v, pos = root.Position, speed = v.Magnitude * KMH, half = (W.base + 1.5) / 2 * S, mid = W.base * (W.front - .5) * S })
		end
	end
	if Rules.on and #fast > 0 then
		for _, p in Players:GetPlayers() do if p.Character then People.check(p.Character, dt) end end
	end
end
return People
