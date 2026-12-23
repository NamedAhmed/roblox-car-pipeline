-- Dresses every physics shell with a body and four wheels. Client only, so the server never moves a mesh.
local RS, RunService = game:GetService("ReplicatedStorage"), game:GetService("RunService")
local Kit = RS:WaitForChild("CarKit")
local Config, Sim = require(Kit.Config), require(RS:WaitForChild("Simulation"))
local S = Config.S
local Visual = { cars = {} }
local ray = RaycastParams.new()
ray.CollisionGroup = "WheelRay"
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
function Visual.add(car)
	local root = car:WaitForChild("Root", 10)
	if not root or Visual.cars[root] then return end
	local name = car:GetAttribute("Spec")
	local look, spec = Config.bySpec[name], Sim.specs[name]
	local m = RS:WaitForChild("CarBodies"):WaitForChild(look.body):Clone()
	local k = spec.wheels.base * S / (look.front - look.rear) -- stretch the whole body so its axles match the physics
	m:ScaleTo(k)
	m:PivotTo(CFrame.new())
	local a = spec.wheels.base * (1 - spec.wheels.front)
	local v = { root = root, car = car, spec = spec, model = m, hubs = {}, x = { 0, 0, 0, 0 }, turn = { 0, 0, 0, 0 }, err = CFrame.identity, brake = {}, k = k }
	-- the model has its wheels on y = 0 and faces -Z; move it so the axles sit where the physics has them
	v.offset = CFrame.new(0, -spec.cg * S, -a * S + look.front * k)
	local body = anchor("Body")
	local mid = {}
	for n, id in { "FL", "FR", "RL", "RR" } do
		local lo, hi
		for _, p in m:GetChildren() do if p.Name == "Wheel_" .. id then local h = p.Size / 2 lo = lo and lo:Min(p.Position - h) or p.Position - h hi = hi and hi:Max(p.Position + h) or p.Position + h end end
		local hub = anchor("Hub" .. id)
		local zc = -(n < 3 and look.front or look.rear) * k
		mid[n] = Vector3.new((lo.X + hi.X) / 2, look.r * k, zc)
		hub.CFrame = CFrame.new(mid[n])
		v.hubs[n] = hub
	end
	local fit = spec.wheels.radius * S / (look.r * k)
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			local id = p.Name:match("^Wheel_(%u%u)$")
			if id then
				local n = table.find({ "FL", "FR", "RL", "RR" }, id)
				p.Size *= Vector3.new(1, fit, fit)
				p.Position = mid[n] + (p.Position - mid[n]) * Vector3.new(1, fit, fit)
				weld(v.hubs[n], p)
			else
				if p.Name == "Paint" then local sa = p:FindFirstChildOfClass("SurfaceAppearance") if sa then sa.Color = look.paint else p.Color = look.paint end end
				if p.Name == "Tail" then table.insert(v.brake, p) end
				weld(body, p)
			end
		end
	end
	v.mid = mid
	body.Parent = m
	for _, h in v.hubs do h.Parent = m end
	v.body = body
	m.Name = name
	m.Parent = store
	Visual.cars[root] = v
end
function Visual.remove(root)
	local v = Visual.cars[root]
	if v then v.model:Destroy() Visual.cars[root] = nil end
end

local parts, frames = {}, {}
function Visual.update(dt, mine)
	table.clear(parts) table.clear(frames)
	local eye = workspace.CurrentCamera.CFrame.Position
	for root, v in Visual.cars do
		if not root.Parent then Visual.remove(root) continue end
		local cf = root.CFrame
		local far = (cf.Position - eye).Magnitude
		if root.Anchored and v.still and v.last == cf then continue end
		-- when the network corrects the car, slide to the right place instead of jumping
		if v.last then
			local vel = root.AssemblyLinearVelocity
			local jump = cf.Position - (v.last.Position + vel * dt)
			if jump.Magnitude > .35 + vel.Magnitude * dt * .8 and jump.Magnitude < 30 then
				v.err = CFrame.new(-jump) * v.err
			end
		end
		v.err = v.err:Lerp(CFrame.identity, 1 - math.exp(-12 * dt))
		v.last = cf
		local shown = CFrame.new(v.err.Position) * cf
		v.shown = shown
		table.insert(parts, v.body) table.insert(frames, shown * v.offset)
		local out = Sim.out[root]
		local s = out and out.s
		local spec = v.spec
		local still = root.Anchored
		if far < 700 then
			for n = 1, 4 do
				local m = v.mid[n]
				local home = v.offset * m -- wheel centre in the car's own space
				local x = spec.susp.droop * -1
				local o = shown * Vector3.new(home.X, home.Y + .35 * S, home.Z)
				local hit = workspace:Raycast(o, -shown.UpVector * ((.35 + spec.susp.droop + spec.wheels.radius) * S), ray)
				if hit then x = .35 + spec.wheels.radius - hit.Distance / S end
				v.x[n] += (math.min(x, spec.susp.travel + .03) - v.x[n]) * (1 - math.exp(-45 * dt))
				if s then v.turn[n] = (v.turn[n] + s["w" .. n] * dt) % (math.pi * 2) end
				local steer = n < 3 and s and -s.delta or 0
				table.insert(parts, v.hubs[n])
				table.insert(frames, shown * CFrame.new(home.X, home.Y + v.x[n] * S, home.Z) * CFrame.Angles(0, steer, 0) * CFrame.Angles(-v.turn[n], 0, 0))
			end
			local stop = out and out.brake or 0
			if v.stop ~= (stop > .05) then
				v.stop = stop > .05
				for _, p in v.brake do local sa = p:FindFirstChildOfClass("SurfaceAppearance") if sa then pcall(function() sa.EmissiveStrength = v.stop and 5 or .8 end) end end
			end
		else -- too far to see the springs work, but the wheels must still travel with the car
			for n = 1, 4 do
				table.insert(parts, v.hubs[n])
				table.insert(frames, shown * v.offset * CFrame.new(v.mid[n]))
			end
		end
		v.still = still
	end
	workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
end
return Visual
