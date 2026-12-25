-- Dresses every physics shell with a body and four wheels. Client only, so the server never moves a mesh.
local RS, RunService = game:GetService("ReplicatedStorage"), game:GetService("RunService")
local Kit = RS:WaitForChild("CarKit")
local Config, Sim = require(Kit.Config), require(RS:WaitForChild("Simulation"))
local S = Config.S
local Visual = { cars = {}, added = {}, removed = {} } -- added / removed: functions called with each dressed car
local ray = RaycastParams.new()
ray.CollisionGroup = "WheelRay"
ray.IgnoreWater = true
local store = Instance.new("Folder")
store.Name, store.Parent = "CarVisuals", workspace

local function anchor(name)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = name, Vector3.one * .2, 1, true, false, false, false, false
	return p
end
local function weld(a, b)
	b.Anchored, b.Massless, b.CanCollide, b.CanQuery, b.CanTouch = false, true, false, false, false
	local w = Instance.new("Weld") w.Part0, w.Part1, w.C0, w.Parent = a, b, a.CFrame:ToObjectSpace(b.CFrame), b
end
local CORNERS = { "FL", "FR", "RL", "RR" }
function Visual.add(car)
	local root = car:WaitForChild("Root", 10)
	if not root or Visual.cars[root] then return end
	local look = Config.byId[car:GetAttribute("Look")]
	local spec = Sim.specs[look.spec]
	local m = RS:WaitForChild("CarBodies"):WaitForChild(look.body):Clone()
	local k, shift = Config.fit(spec, look) -- stretch the whole body so its axles match the physics
	m:ScaleTo(k)
	m:PivotTo(CFrame.new())
	local v = { root = root, car = car, spec = spec, look = look, model = m, hubs = {}, x = { 0, 0, 0, 0 }, turn = { 0, 0, 0, 0 }, brake = {}, inside = {}, bits = {}, glass = {}, riders = {}, k = k, offset = CFrame.new(shift) }
	local body = anchor("Body")
	local mid = {}
	v.wheels = { {}, {}, {}, {} } -- the car's own wheel meshes, per corner
	local fit = spec.wheels.radius * S / (look.r * k)
	for n, id in CORNERS do
		-- A wheel must turn about its own true middle and lie straight on its axle, or it wobbles.
		local tyre
		for _, p in m:GetChildren() do if p.Name == "Wheel_" .. id and (not tyre or p.Size.Y > tyre.Size.Y) then tyre = p end end
		local at = tyre.Position
		mid[n] = Vector3.new(at.X, look.r * k, -(n < 3 and look.front or look.rear) * k)
		local hub = anchor("Hub" .. id)
		hub.CFrame = CFrame.new(mid[n])
		v.hubs[n] = hub
		local straight = CFrame.Angles(0, math.rad(n < 3 and look.frontYaw or 0), 0)
		for _, p in m:GetChildren() do
			if p.Name == "Wheel_" .. id then
				p.CFrame = CFrame.new(mid[n]) * straight * (CFrame.new(-at) * p.CFrame)
				p.Size *= fit
				weld(hub, p)
				table.insert(v.wheels[n], p)
			end
		end
	end
	if look.steer then
		local c, axle = look.steer[1] * k, look.steer[2].Unit
		v.wheelAt = CFrame.lookAlong(c, axle)
		v.wheel = anchor("SteerHub")
		v.wheel.CFrame = v.wheelAt
	end
	v.moving, v.parts = {}, {} -- parts: every mesh by its Part name, "Body" when it has none
	for name, d in look.moving or {} do -- pivot, axis (or slide), open in degrees, speed in full swings a second. Model space, studs
		local hub = anchor("Move" .. name)
		local home = CFrame.new(d.pivot * k)
		hub.CFrame = home
		local key = d.joint and "Rig_" .. d.joint or "Open_" .. name
		local h = { hub = hub, home = home, joint = d.joint ~= nil, axis = d.axis and d.axis.Unit, slide = d.slide and d.slide * k, open = math.rad(d.open or 0), speed = d.speed or 2.4, now = 0, want = car:GetAttribute(key) or 0 }
		v.moving[name] = h
		car:GetAttributeChangedSignal(key):Connect(function() h.want = car:GetAttribute(key) or 0 v.redo = true end)
	end
	for name, h in v.moving do -- a door window hangs on its door
		local on = look.moving[name].on
		local base = v.moving[on]
		weld(base and base.hub or body, h.hub)
		h.weld = h.hub:FindFirstChildOfClass("Weld")
		h.home = h.weld.C0
	end
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") and not p.Name:find("^Wheel_") and p.Name ~= "MidL" and p.Name ~= "MidR" then
			local on = p:GetAttribute("Part")
			local list = v.parts[on or "Body"] or {}
			v.parts[on or "Body"] = list
			table.insert(list, p)
			if p.Name == "Paint" then local sa = p:FindFirstChildOfClass("SurfaceAppearance") if sa then sa.Color = look.paint else p.Color = look.paint end end
			if p.Name == "Glass" then table.insert(v.glass, p) end
			local small = math.max(p.Size.X, p.Size.Y, p.Size.Z) < 1.6 * k
			if small or p.Name == "Inside" or p.Name == "Steer" or p.Name == "Glass" then p.CastShadow = false end -- nobody misses the shadow of a mirror, and each one is drawn again for every shadow map
			if math.max(p.Size.X, p.Size.Y, p.Size.Z) < 1.1 * k then table.insert(v.bits, p) end
			if p.Name == "Tail" then table.insert(v.brake, p) end
			if p.Name == "Inside" or p.Name == "Steer" then table.insert(v.inside, p) end
			weld(p.Name == "Steer" and v.wheel or v.moving[on] and v.moving[on].hub or body, p)
		end
	end
	-- extra axles that only turn (a six-wheeler's middle pair): meshes called MidL and MidR
	v.extra = {}
	for n, name in { "MidL", "MidR" } do
		local big
		for _, p in m:GetChildren() do if p.Name == name and (not big or p.Size.Y > big.Size.Y) then big = p end end
		if big then
			local hub = anchor("Hub" .. name)
			hub.CFrame = CFrame.new(big.Position)
			for _, p in m:GetChildren() do if p.Name == name then weld(hub, p) end end
			hub.Parent = m
			table.insert(v.extra, { hub = hub, at = big.Position, side = n })
		end
	end
	v.mid = mid
	body.Parent = m
	for _, h in v.moving do h.hub.Parent = m end
	for _, h in v.hubs do h.Parent = m end
	if v.wheel then v.wheel.Parent = m end
	v.body = body
	m.Name = car.Name
	m.Parent = store
	Visual.cars[root] = v
	for _, fn in Visual.added do task.spawn(fn, v) end
end
-- Doors, boot, bonnet, windows: a mesh with the attribute Part = "DoorFL" hangs on that hub. The server says how far open: car attribute Open_DoorFL, 0 to 1.
local function moveParts(dt, v) -- true while anything is still on its way
	local busy = false
	for name, h in v.moving do
		local d = h.want - h.now
		if d ~= 0 then
			busy = true
			h.now = math.abs(d) < .002 and h.want or h.now + (h.joint and d * (1 - math.exp(-18 * dt)) or math.clamp(d * (1 - math.exp(-9 * dt)), -h.speed * dt, h.speed * dt))
			h.weld.C0 = h.home * (h.slide and CFrame.new(h.slide * h.now) or CFrame.fromAxisAngle(h.axis, h.open * h.now))
		end
	end
	return busy
end
function Visual.remove(root)
	local v = Visual.cars[root]
	if v then
		for _, fn in Visual.removed do task.spawn(fn, v) end
	 v.model:Destroy() Visual.cars[root] = nil end
end

-- People in the seats are drawn as a copy that rides with the drawn body, because the real one rides with the physics and would shake.
-- Every limb is anchored and placed by systems/People from rig: parent, and the joint seen from both sides.
function Visual.sit(player, v, scale)
	local char = player.Character
	if not (char and char:FindFirstChild("HumanoidRootPart")) then return end
	local was = char.Archivable
	char.Archivable = true
	local d = char:Clone()
	char.Archivable = was
	d:ScaleTo(d:GetScale() * scale)
	local rig = {}
	for _, j in d:GetDescendants() do
		if j:IsA("Motor6D") and j.Part0 and j.Part1 then rig[j.Part1.Name] = { from = j.Part0.Name, a = j.C0, b = j.C1 }
		elseif j:IsA("AnimationConstraint") and j.Attachment0 and j.Attachment1 then rig[j.Attachment1.Parent.Name] = { from = j.Attachment0.Parent.Name, a = j.Attachment0.CFrame, b = j.Attachment1.CFrame } end
	end
	local limbs = {}
	for _, j in d:GetDescendants() do
		if j:IsA("LuaSourceContainer") or j:IsA("Sound") or j:IsA("BillboardGui") or j:IsA("JointInstance") and not j.Parent.Parent:IsA("Accessory") or j:IsA("Constraint") then j:Destroy()
		elseif j:IsA("BasePart") then
			j.CanCollide, j.CanQuery, j.CanTouch, j.Massless, j.LocalTransparencyModifier = false, false, false, true, 0
			j.CollisionGroup = "Ghost"
			if j.Parent == d then j.Anchored = true limbs[j.Name] = j else j.Anchored = false end
		end
	end
	local h = d:FindFirstChildOfClass("Humanoid")
	h.DisplayDistanceType, h.EvaluateStateMachine, h.RequiresNeck, h.BreakJointsOnDeath = Enum.HumanoidDisplayDistanceType.None, false, false, false
	d.Name = "Rider"
	d.Parent = store
	local ghost = {} -- a sealed body: nobody to draw, until systems/Cockpit builds a cabin round them
	if v.look.closed then for _, q in d:GetDescendants() do if q:IsA("BasePart") or q:IsA("Decal") then ghost[q] = q.Transparency q.Transparency = 1 end end end
	local rider = { model = d, v = v, rig = rig, limbs = limbs, ghost = ghost }
	v.riders[player] = rider
	return rider
end
function Visual.stand(player, v)
	local r = v.riders[player]
	if r then r.model:Destroy() v.riders[player] = nil end
end

local parts, frames = {}, {}
function Visual.update(dt, mine)
	table.clear(parts) table.clear(frames)
	local eye = workspace.CurrentCamera.CFrame.Position
	for root, v in Visual.cars do
		if not root.Parent then Visual.remove(root) continue end
		v.spec = Sim.spec(root) -- the driving style can change at any time
		local cf = root.CFrame
		local far = (cf.Position - eye).Magnitude
		if root.Anchored and v.still and v.last == cf and not v.redo then continue end
		v.redo = nil
		-- Physics steps do not line up with drawn frames: read straight, a steady car jumps 0 to 2 steps a frame.
		-- So the picture runs on the car's own speed and is pulled gently onto the physics. This also hides network corrections.
		local shown = v.smoothed
		if not shown or root.Anchored or (cf.Position - shown.Position).Magnitude > 14 then shown = cf
		else
			local w = root.AssemblyAngularVelocity
			local at = shown.Position + root:GetVelocityAtPosition(root.Position) * dt
			at += (cf.Position - at) * (1 - math.exp(-14 * dt))
			local turn = shown.Rotation
			if w.Magnitude > 1e-4 then turn = CFrame.fromAxisAngle(w.Unit, w.Magnitude * dt) * turn end
			shown = CFrame.new(at) * turn:Lerp(cf.Rotation, 1 - math.exp(-20 * dt))
		end
		-- at a standstill the physics still flutters by a hair: hold the picture completely still until it really moves
		local rest = v.rest
		if rest and (cf.Position - rest.Position).Magnitude < .03 and cf.LookVector:Dot(rest.LookVector) > .999998 and cf.UpVector:Dot(rest.UpVector) > .999998 then
			v.calm = (v.calm or 0) + dt
			if v.calm > .25 and v.hold then shown = v.hold elseif v.calm > .25 then v.hold = shown end
		else v.rest, v.calm, v.hold = cf, 0, nil end
		v.last = cf
		v.smoothed = shown
		-- Sample once per corner at the drawn pose. Keep any correction out
		-- of the next frame's extrapolation so it cannot accumulate.
		do
			local spec, st = v.spec, v.stance
			local limit = spec.susp.travel + .03 - (st and st.ride or 0)
			local reach = spec.wheels.radius + spec.susp.droop
			local start = spec.cg
			local lift = 0
			local contact = v.contact or {}
			v.contact = contact
			for n = 1, 4 do
				local home = v.offset * v.mid[n]
				local o = shown * (home + Vector3.yAxis * (start * S))
				local hit = workspace:Raycast(o, -shown.UpVector * ((start + reach) * S), ray)
				local x = -spec.susp.droop
				if hit and hit.Normal:Dot(shown.UpVector) > .2 then
					x = start + spec.wheels.radius - hit.Distance / S
				end
				contact[n] = x
				lift = math.max(lift, x - limit)
			end
			shown += shown.UpVector * (lift * S)
			for n = 1, 4 do
				local x = math.max(-spec.susp.droop, contact[n] - lift)
				-- Follow rising ground immediately, damp only the rebound.
				v.x[n] = x + math.max(0, v.x[n] - x) * math.exp(-45 * dt)
			end
		end
		v.shown = shown
		table.insert(parts, v.body) table.insert(frames, shown * v.offset)
		local busy = moveParts(dt, v)
		local out = Sim.out[root]
		local s = out and out.s
		local spec = v.spec
		local still = root.Anchored and not busy -- a parked car is not redrawn, unless a door or lid is moving
		local st = v.stance -- { ride, camber, lift }, set by systems/Mods
		local seen = far < 110 -- cabins are half the triangles and nobody can see in from further away
		if v.seen ~= seen then v.seen = seen for _, p in v.inside do p.Transparency = seen and 0 or 1 end for _, p in v.bits do p.LocalTransparencyModifier = seen and 0 or 1 end end
		if v.wheel then
			local want = s and -s.delta * 9 or 0 -- road wheels to steering wheel, about 1.5 turns lock to lock
			v.hand = (v.hand or 0) + (want - (v.hand or 0)) * (1 - math.exp(-18 * dt))
			table.insert(parts, v.wheel) table.insert(frames, shown * v.offset * v.wheelAt * CFrame.Angles(0, 0, -v.hand))
		end
		do
			for n = 1, 4 do
				local m = v.mid[n]
				local home = v.offset * m -- wheel centre in the car's own space
				if s then v.turn[n] = (v.turn[n] + s["w" .. n] * dt) % (math.pi * 2) end
				local steer = n < 3 and s and -s.delta or 0
				table.insert(parts, v.hubs[n])
				local at = shown * CFrame.new(home.X, home.Y + v.x[n] * S, home.Z) * CFrame.Angles(0, steer, 0)
				if st then local side = n % 2 == 1 and -1 or 1 at = shown * CFrame.new(home.X, home.Y + v.x[n] * S + st.lift, home.Z) * CFrame.Angles(0, steer, side * st.camber) end
				table.insert(frames, at * CFrame.Angles(-v.turn[n], 0, 0))
				if v.knuckles then table.insert(parts, v.knuckles[n]) table.insert(frames, at) end -- brake calipers: steer with the wheel, do not spin
			end
			for _, e in v.extra do -- sits between the front and rear wheel of its side
				local home = v.offset * e.at
				table.insert(parts, e.hub) table.insert(frames, shown * CFrame.new(home.X, home.Y + (v.x[e.side] + v.x[e.side + 2]) / 2 * S, home.Z) * CFrame.Angles(-v.turn[e.side + 2], 0, 0))
			end
			local stop = out and out.brake or 0
			if v.stop ~= (stop > .05) then
				v.stop = stop > .05
				for _, p in v.brake do local sa = p:FindFirstChildOfClass("SurfaceAppearance") if sa then pcall(function() sa.EmissiveStrength = v.stop and 5 or .8 end) end end
			end
		end
		v.still = still
	end
	workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end
return Visual
