-- Moves the joints and works the tools of special vehicles. The driver's keys are read here, so a client can never claim an angle or a hit.
local RS = game:GetService("ReplicatedStorage")
local Kit = RS:WaitForChild("CarKit")
local Rigs, Config = require(Kit:WaitForChild("Rigs")), require(Kit:WaitForChild("Config"))
local Server = { tools = {} }
local V, S = Vector3.new, Config.S
local api
local cars = {} -- car -> { look, now = { joint = angle }, ready = { tool = time } }

-- One function per kind of tool: (car, state, tool, frame, player). frame: where the tool is in the world, facing its -Z. Add your own to Server.tools.
function Server.tools.cannon(car, _, t, cf, _)
	local ray = RaycastParams.new()
	ray.FilterType, ray.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { car }
	local hit = workspace:Raycast(cf.Position, cf.LookVector * (t.reach or 900), ray)
	local root = car.PrimaryPart
	root.AssemblyLinearVelocity -= cf.LookVector * (t.kick or 4)
	if not hit then return end
	local power = t.power or 25
	for _, o in api.folder:GetChildren() do
		local far = (o.PrimaryPart.Position - hit.Position).Magnitude
		if o ~= car and far < (t.blast or 14) then
			if o.PrimaryPart.Anchored then o.PrimaryPart.Anchored = false end
			api.systems.Damage.hit(o, hit.Position, cf.LookVector, power * (1 - far / (t.blast or 14) * .7))
			o.PrimaryPart.AssemblyLinearVelocity += (cf.LookVector + V(0, .5, 0)) * power
		end
	end
	local flash = Instance.new("Explosion")
	flash.BlastPressure, flash.DestroyJointRadiusPercent, flash.BlastRadius, flash.Position, flash.Parent = 0, 0, t.blast or 14, hit.Position, workspace
end
function Server.tools.dig(car, st, t, cf) -- press to scoop, press again to tip it out
	local size = t.size or 4
	if st.load then
		workspace.Terrain:FillBall(cf.Position + V(0, -size * .5, 0), size * .8, st.load)
		st.load = nil
	else
		local hit = workspace:Raycast(cf.Position + V(0, 2, 0), V(0, -size - 2, 0))
		if hit and hit.Instance == workspace.Terrain then st.load = hit.Material workspace.Terrain:FillBall(hit.Position, size, Enum.Material.Air) end
	end
	car:SetAttribute("RigLoad", st.load and st.load.Name or nil)
end
function Server.tools.grab(car, st, t, cf) -- a claw or a magnet: takes hold of the nearest loose thing, or lets go
	if st.held then st.held:Destroy() st.held = nil return end
	local best, part = t.size or 7, nil
	for _, p in workspace:GetPartBoundsInRadius(cf.Position, best) do
		if not p.Anchored and not p:IsDescendantOf(car) and not p.Parent:FindFirstChildOfClass("Humanoid") then
			local far = (p.Position - cf.Position).Magnitude
			if far < best then best, part = far, p end
		end
	end
	if not part then return end
	local hook = Instance.new("AlignPosition")
	local a = Instance.new("Attachment") a.Parent = part
	hook.Mode, hook.Attachment0, hook.RigidityEnabled, hook.MaxForce, hook.Position = Enum.PositionAlignmentMode.OneAttachment, a, false, part.AssemblyMass * workspace.Gravity * 4, cf.Position
	hook.Parent = part
	hook.Destroying:Connect(function() a:Destroy() end)
	st.held, st.holds = hook, t
end

local function axis(ctx, pair)
	local x = 0
	if pair[1] == "SteerRight" then
		local a, b = ctx:FindFirstChild("Steer"), ctx:FindFirstChild("SteerStick")
		local stick = b and b:GetState()
		x = (a and a:GetState() or 0) + (typeof(stick) == "Vector2" and stick.X or 0)
	else
		for n, name in pair do
			local a = ctx:FindFirstChild(name)
			local s = a and a:GetState()
			x += (s == true and 1 or type(s) == "number" and s or 0) * (n == 1 and 1 or -1)
		end
	end
	return math.clamp(x, -1, 1)
end
local function where(car, st, t) -- a tool's place in the world
	local look = st.look
	local k, shift = Config.fit(api.Sim.specs[look.spec], look)
	local cf = Rigs.frame(look.rig, t.on, st.now) * CFrame.new(t.at) * (t.turn or CFrame.identity)
	return car.PrimaryPart.CFrame * CFrame.new(shift) * (CFrame.new(cf.Position * k) * cf.Rotation)
end
Server.where = where

function Server.start(a) api = a end
function Server.car(car)
	local look = Config.byId[car:GetAttribute("Look")]
	if not look or not look.rig then return end
	for _, text in Rigs.check(look.rig) do warn(look.id .. " rig: " .. text) end
	local st = { look = look, now = {}, ready = {} }
	for name, j in look.rig.joints or {} do st.now[name] = Rigs.start(j) car:SetAttribute("Rig_" .. name, st.now[name]) end
	cars[car] = st
	car.Destroying:Connect(function() if st.held then st.held:Destroy() end cars[car] = nil end)
end
function Server.step(dt)
	for car, st in cars do
		local player = api.Sim.driver(car)
		local ctx = player and player:FindFirstChild(api.Sim.CONTEXT)
		local rig, root = st.look.rig, car.PrimaryPart
		if ctx and rig.work and api.pressed(player, "Reset") then root:SetAttribute("Work", not root:GetAttribute("Work") or nil) end
		if not player and root:GetAttribute("Work") then root:SetAttribute("Work", nil) end
		if ctx and (not rig.work or root:GetAttribute("Work")) then
			local look = player:GetAttribute("Look") or Vector3.zero -- where the driver looks, seen from the car
			for name, j in rig.joints or {} do
				local aim = j.aim == "yaw" and math.deg(look.X) or j.aim == "pitch" and math.deg(look.Y) or nil
				local to = Rigs.move(j, st.now[name], j.stick and axis(ctx, Rigs.sticks[j.stick]) or 0, aim, dt)
				if math.abs(to - st.now[name]) > 1e-4 then
					st.now[name] = to
					local shown = math.round(to * 20) / 20
					if car:GetAttribute("Rig_" .. name) ~= shown then car:SetAttribute("Rig_" .. name, shown) end
				end
			end
			if rig.tools and api.pressed(player, "Tool") then
				local now = os.clock()
				for n, t in rig.tools do
					local use = Server.tools[t.kind]
					if use and now >= (st.ready[n] or 0) then
						st.ready[n] = now + (t.every or .4)
						local ok, e = pcall(use, car, st, t, where(car, st, t), player)
						if not ok then warn(st.look.id .. " tool " .. t.kind .. ": " .. e) end
					end
				end
			end
		end
		if st.held then st.held.Position = where(car, st, st.holds).Position end
	end
end
return Server
