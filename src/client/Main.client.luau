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
local wasInside = false
local LEGS, seated = { "LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot" }, {}
local HELP = { Simcade = "WASD drive   Space handbrake   C camera   R flip   T tune   F get out", Arcade = "Tap Space while turning to drift   Shift boost   C camera   R flip   T tune", Sim = "Q and E change gear   Space handbrake   C camera   R flip   T tune", Cinematic = "WASD drive   Space handbrake   C camera   R flip   T tune   F get out" }
RunService:BindToRenderStep("Cars", Enum.RenderPriority.Camera.Value + 1, function(dt)
	dt = math.min(dt, .1)
	local v = mine()
	if v ~= current then
		current = v
		Chase.reset()
		jump(v == nil)
		Tuner.set(v and v.car:GetAttribute("Spec"))
		if v then
			local note = HELP[v.car:GetAttribute("Spec")]
			Hud.note = note
			task.delay(7, function() if Hud.note == note then Hud.note = nil end end)
		else
			Hud.note = nil
			Fx.stop()
			workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
			workspace.CurrentCamera.FieldOfView = 70
			game:GetService("UserInputService").MouseBehavior = Enum.MouseBehavior.Default
		end
	end
	Visual.update(dt, v)
	local inside = v ~= nil and Chase.view == 4
	if (inside or wasInside) and me.Character then -- your own head must not fill the cockpit view
		for _, q in me.Character:GetDescendants() do if q:IsA("BasePart") then q.LocalTransparencyModifier = inside and 1 or 0 end end
	end
	wasInside = inside
	for _, p in Players:GetPlayers() do -- seated legs hang through a real car floor, so they are not drawn
		local h = p.Character and p.Character:FindFirstChildOfClass("Humanoid")
		if h and h.SeatPart then
			for _, n in LEGS do local l = p.Character:FindFirstChild(n) if l then l.LocalTransparencyModifier = 1 end end
			seated[p] = true
		elseif seated[p] then
			seated[p] = nil
			for _, n in LEGS do local l = p.Character and p.Character:FindFirstChild(n) if l then l.LocalTransparencyModifier = 0 end end
		end
	end
	local out = v and Sim.out[v.root]
	local near
	if v then
		if not workspace:GetAttribute("FreeCam") then Chase.update(dt, v, out) end -- set by tools/play.py pictures
		Fx.update(dt, v, out)
	else
		local r = me.Character and me.Character:FindFirstChild("HumanoidRootPart")
		local best = 16
		if r then for root, q in Visual.cars do local d = (root.Position - r.Position).Magnitude if d < best then best, near = d, q.spec.name end end end
	end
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
