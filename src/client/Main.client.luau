-- Client start: shows the cars, follows the one you are in, and reads the keys that only matter on this device.
local Players, RunService, RS = game:GetService("Players"), game:GetService("RunService"), game:GetService("ReplicatedStorage")
local me = Players.LocalPlayer
local Sim = require(RS:WaitForChild("Simulation"))
local Visual, Chase, Fx, Hud, Tuner = require(script.Parent:WaitForChild("Visual")), require(script.Parent:WaitForChild("Chase")), require(script.Parent:WaitForChild("Fx")), require(script.Parent:WaitForChild("Hud")), require(script.Parent:WaitForChild("Tuner"))
local folder = workspace:WaitForChild("Cars")
folder.ChildAdded:Connect(function(c) task.spawn(Visual.add, c) end)
for _, c in folder:GetChildren() do task.spawn(Visual.add, c) end
local ctx = me:WaitForChild(Sim.CONTEXT)
Hud.setContext(ctx)

local current -- the car I am sitting in
-- One file per feature in systems/. Each may have: start(api), add(v), remove(v), enter(v), leave(v), update(dt, v, out). v is a car from Visual.cars, nil when on foot.
local api = { Sim = Sim, Visual = Visual, Chase = Chase, Fx = Fx, Hud = Hud, ctx = ctx, me = me, Config = require(RS.CarKit.Config) }
local systems = {}
api.systems = systems
local function call(what, ...) for name, m in systems do if m[what] then local ok, e = xpcall(m[what], debug.traceback, ...) if not ok and not m["bad" .. what] then m["bad" .. what] = true warn(("system %s.%s: %s"):format(name, what, e)) end end end end
-- Pressed can fire twice for one tap when Roblox replays a predicted frame, so ignore a repeat within .15 s
local function tap(name, fn)
	local last = 0
	ctx:WaitForChild(name).Pressed:Connect(function()
		local now = os.clock()
		if now - last > .15 then last = now fn() end
	end)
end
tap("Camera", function() if current then Chase.next() end end)
tap("Tune", function() Tuner.toggle(current and current.car:GetAttribute("Spec")) end)
api.tap = tap
for _, f in script.Parent:WaitForChild("systems"):GetChildren() do
	local ok, m = pcall(require, f)
	if ok and type(m) == "table" then systems[f.Name] = m if m.start then local good, e = xpcall(m.start, debug.traceback, api) if not good then warn("system " .. f.Name .. ": " .. e) end end else warn("system " .. f.Name .. " did not load: " .. tostring(m)) end
end
for _, v in Visual.cars do call("add", v) end
table.insert(Visual.added, function(v) call("add", v) end)
table.insert(Visual.removed, function(v) call("remove", v) end)
-- Space is the handbrake, so the built-in jump must not throw you out of the seat
local function jump(on)
	local h = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
	if h then h:SetStateEnabled(Enum.HumanoidStateType.Jumping, on) end
end
local function mine()
	local h = me.Character and me.Character:FindFirstChildOfClass("Humanoid")
	local seat = h and h.SeatPart
	local root = seat and seat.Parent and seat.Parent:FindFirstChild("Root")
	return root and Visual.cars[root]
end
local LEGS, seated = { LeftLowerLeg = true, RightLowerLeg = true, LeftFoot = true, RightFoot = true }, {}
local HELP = "WASD drive   Space handbrake   Mouse look, scroll to zoom   C camera   M customise   R flip   F get out"
RunService:BindToRenderStep("Cars", Enum.RenderPriority.Camera.Value + 1, function(dt)
	dt = math.min(dt, .1)
	local v = mine()
	if v ~= current then
		if current then call("leave", current) end
		if v then call("enter", v) end
		current = v
		api.current = v
		Chase.reset()
		jump(v == nil)
		Tuner.set(v and v.car:GetAttribute("Spec"))
		if v then
			local note = HELP
			Hud.note = note
			task.delay(7, function() if Hud.note == note then Hud.note = nil end end)
		else
			Hud.note = nil
			Fx.stop()
			workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
			workspace.CurrentCamera.FieldOfView = 70
			Chase.free()
		end
	end
	Visual.update(dt, v)
	local inside = v ~= nil and Chase.inside()
	for _, c in Visual.cars do local clear = inside and c == v if c.clear ~= clear then c.clear = clear for _, g in c.glass do g.LocalTransparencyModifier = clear and 1 or 0 end end end -- a real windscreen is invisible from the seat
	for _, p in Players:GetPlayers() do
		local h = p.Character and p.Character:FindFirstChildOfClass("Humanoid")
		local seat = h and h.SeatPart
		local car = seat and Visual.cars[seat.Parent:FindFirstChild("Root")]
		local was = seated[p]
		if was and was.car ~= car then
			Visual.stand(p, was.car)
			if p.Character then for _, q in p.Character:GetDescendants() do if q:IsA("BasePart") then q.LocalTransparencyModifier = 0 end end end
			seated[p], was = nil, nil
		end
		if car then
			if not was then was = { car = car, t = 0 } seated[p] = was end
			was.t += dt
			if was.t > .35 then -- once the sitting pose has settled
				if not was.rider then was.rider = Visual.sit(p, car) if was.rider then was.parts = {} for _, q in was.rider.model:GetDescendants() do if q:IsA("BasePart") then table.insert(was.parts, q) end end end end
				if was.rider then
					for _, q in p.Character:GetDescendants() do if q:IsA("BasePart") then q.LocalTransparencyModifier = 1 end end
					for _, q in was.parts do q.LocalTransparencyModifier = (inside and p == me or LEGS[q.Name]) and 1 or 0 end -- your own head must not fill the cockpit, and legs hang through a real car's floor
				end
			end
		end
	end
	local out = v and Sim.out[v.root]
	local near
	if v then
		Chase.cursor = Tuner.open() or (systems.ModsPanel ~= nil and systems.ModsPanel.cursor())
		if not workspace:GetAttribute("FreeCam") then Chase.update(dt, v, out) end -- set by tools/play.py pictures
		Fx.update(dt, v, out)
	else
		local r = me.Character and me.Character:FindFirstChild("HumanoidRootPart")
		local best = 16
		if r then for root, q in Visual.cars do local d = (root.Position - r.Position).Magnitude if d < best then best, near = d, q.car.Name end end end
	end
	call("update", dt, v, out)
	Hud.update(v, out, near)
end)

-- Studio only: lets tools/play.py read the live numbers (its command line has its own copy of every module)
if RunService:IsStudio() then
	local probe = Instance.new("BindableFunction")
	probe.Name, probe.Parent = "Probe", RS
	local frames, worst, since = 0, 0, os.clock()
	RunService.RenderStepped:Connect(function(dt) frames += 1 worst = math.max(worst, dt) end)
	probe.OnInvoke = function()
		local now = os.clock()
		local fps = ("%.0f fps, worst %.0f ms"):format(frames / (now - since), worst * 1000)
		frames, worst, since = 0, 0, now
		local v = mine()
		local o = v and Sim.out[v.root]
		if not (o and o.s) then return "on foot | " .. fps end
		local r, w = v.root, {}
		for n = 1, 4 do local q = o.con[n] table.insert(w, ("%s %.2f"):format(q.on and "on" or "AIR", q.slip)) end
		return ("%s at %.0f %.1f %.0f | %.0f km/h gear %d rpm %.0f slide %.0f up %.2f | %s | %s | %s"):format(v.car.Name, r.Position.X, r.Position.Y, r.Position.Z, o.vf * 3.6, o.s.gear, o.s.rpm, math.deg(o.beta), r.CFrame.UpVector.Y, table.concat(w, " "), tostring(RunService:GetPredictionStatus(r)):sub(23), fps)
	end
end
