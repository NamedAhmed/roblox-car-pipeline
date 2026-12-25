-- Client start: shows the cars, follows the one you are in, and reads the keys that only matter on this device.
local Players, RunService, RS = game:GetService("Players"), game:GetService("RunService"), game:GetService("ReplicatedStorage")
local me = Players.LocalPlayer
local Sim = require(RS:WaitForChild("Simulation"))
local Visual, Chase, Hud, Tuner = require(script.Parent:WaitForChild("Visual")), require(script.Parent:WaitForChild("Chase")), require(script.Parent:WaitForChild("Hud")), require(script.Parent:WaitForChild("Tuner"))
local Seats = require(RS:WaitForChild("CarKit"):WaitForChild("Seats"))
local folder = workspace:WaitForChild("Cars")
RunService.PreRender:Connect(function() Seats.mend(folder) end)
folder.ChildAdded:Connect(function(c) task.spawn(Visual.add, c) end)
for _, c in folder:GetChildren() do task.spawn(Visual.add, c) end
local ctx = me:WaitForChild(Sim.CONTEXT)
Hud.setContext(ctx)

local current -- the car I am sitting in
-- One file per feature in systems/. Each may have: start(api), add(v), remove(v), enter(v), leave(v), update(dt, v, out). v is a car from Visual.cars, nil when on foot.
local api = { Sim = Sim, Visual = Visual, Chase = Chase, Hud = Hud, ctx = ctx, me = me, Config = require(RS.CarKit.Config) }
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
tap("Tune", function() Tuner.toggle(current and Sim.key(current.root)) end)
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
	local seat = Seats.of(h)
	if h and not seat and current and h.Parent:GetAttribute("Swap") then return current end -- between two seats
	local root = seat and seat.Parent and seat.Parent:FindFirstChild("Root")
	return root and Visual.cars[root]
end
local HELP = "WASD drive   Space handbrake   Mouse look, scroll to zoom   C camera   M customise   N style   F get out"
local blendFrom, blend = CFrame.identity, 1
RunService:BindToRenderStep("Cars", Enum.RenderPriority.Camera.Value + 1, function(dt)
	dt = math.min(dt, .1)
	local v = mine()
	if v ~= current then
		if current then call("leave", current) end
		if v then call("enter", v) blendFrom, blend = workspace.CurrentCamera.CFrame, 0 end
		current = v
		api.current = v
		Chase.reset()
		jump(v == nil)
		game:GetService("GuiService").TouchControlsEnabled = v == nil -- the walking stick lies on top of the steering buttons
		Tuner.set(v and Sim.key(v.root))
		if v then
			local note = systems.People and systems.People.help() or HELP
			Hud.note = note
			task.delay(7, function() if Hud.note == note then Hud.note = nil end end)
		else
			Hud.note = nil
			workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
			workspace.CurrentCamera.FieldOfView = 70
			Chase.free()
		end
	end
	Visual.update(dt, v)
	local inside = v ~= nil and Chase.inside()
	for _, c in Visual.cars do local clear = inside and c == v if c.clear ~= clear then c.clear = clear for _, g in c.glass do g.LocalTransparencyModifier = clear and 1 or 0 end end end -- a real windscreen is invisible from the seat
	local out = v and Sim.out[v.root]
	local near
	if v then
		Chase.cursor = Tuner.open() or api.cursor == true or (systems.ModsPanel ~= nil and systems.ModsPanel.cursor())
		if not workspace:GetAttribute("FreeCam") then Chase.update(dt, v, out)
			if blend < 1 then -- the camera glides from behind your head to behind the car
				blend = math.min(blend + dt / .8, 1)
				local c, e = workspace.CurrentCamera, blend * blend * (3 - 2 * blend)
				c.CFrame = blendFrom:Lerp(c.CFrame, e)
			end
		end -- set by tools/play.py pictures
	else
		near = systems.People and systems.People.near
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
