-- Look at a real switch from the seat and click, tap or press to use it. Scroll turns levers, dials and windows.
local RS, UIS = game:GetService("ReplicatedStorage"), game:GetService("UserInputService")
local Seats = require(game:GetService("ReplicatedStorage"):WaitForChild("CarKit"):WaitForChild("Seats"))
local Acts = require(RS:WaitForChild("CarKit"):WaitForChild("CabinActs"))
local NEAR = math.rad(3.2) -- how close to a switch you must look
local Cabin = {}
local api, remote, label, target, holding
local spots: { any }, shownUntil, was = {}, 0, false

-- how: press, step, set, hold. car: only needed from outside
function Cabin.use(name, how, amount, car) remote:FireServer(name, how or "press", amount, car) end
function Cabin.state(car, name) -- the word shown next to a control
	local a = Acts[name]
	if a.kind == "part" then return (car:GetAttribute("Open_" .. name) or 0) > .5 and "open" or "closed" end
	local x = car:GetAttribute(a.attr) or a.start or 0
	if a.states then return a.states[x + 1] or "" end
	if a.kind == "dial" then return ("%d%%"):format(math.round(x / a.max * 100)) end
	return a.kind == "toggle" and (x == a.value and "on" or "off") or ""
end
function Cabin.has(v, name) return not Acts[name].hide and (Acts[name].kind ~= "part" or v.moving[name] ~= nil) end
local function busy() local m = api.systems.CabinMenu return m ~= nil and m.open end
local function touching() return UIS.PreferredInput == Enum.PreferredInput.Touch end
local function press(t)
	if not t or busy() then return end
	if Acts[t.name].kind == "hold" then holding = { t.name, os.clock() } Cabin.use(t.name, "hold", true)
	elseif t.set then Cabin.use(t.name, "set", t.set)
	else Cabin.use(t.name) end
end
local function letGo() if holding then Cabin.use(holding[1], "hold", false) holding = nil end end
function Cabin.seen(v, s) -- where a switch is on the screen, nil when it is behind you, too far or not for your seat
	if Acts[s.name].driver and api.Hud.passenger then return nil end
	local p, on = workspace.CurrentCamera:WorldToViewportPoint(v.shown * s.at)
	return on and p.Z < 6 and p or nil
end
local function find(v, look, limit)
	local eye = workspace.CurrentCamera.CFrame.Position
	local best, off = nil, limit
	for _, s in spots do
		local a = look:Angle(v.shown * s.at - eye)
		if a < off and Cabin.seen(v, s) then best, off = s, a end
	end
	return best
end
function Cabin.start(a)
	api = a
	remote = RS:WaitForChild("Cabin")
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset = "CabinLabel", false, true
	label = Instance.new("TextLabel")
	label.AnchorPoint, label.Size, label.BackgroundTransparency, label.TextSize, label.Visible = Vector2.new(.5, 1), UDim2.fromOffset(240, 22), 1, 18, false
	label.FontFace, label.TextColor3, label.TextStrokeTransparency = Font.fromName("BuilderSans", Enum.FontWeight.Bold), Color3.fromRGB(245, 246, 247), .6
	label.Parent = gui
	gui.Parent = a.me:WaitForChild("PlayerGui")
	UIS.InputChanged:Connect(function(i, used)
		if used or not target or i.UserInputType ~= Enum.UserInputType.MouseWheel then return end
		local kind = Acts[target.name].kind
		if kind ~= "toggle" and kind ~= "hold" then Cabin.use(target.name, "step", i.Position.Z > 0 and 1 or -1) end
	end)
	UIS.TouchTap:Connect(function(at, used)
		local v = a.current
		if used or not v or not v.shown or not a.Chase.inside() then return end
		target = find(v, workspace.CurrentCamera:ScreenPointToRay(at[1].X, at[1].Y).Direction, NEAR * 1.6)
		shownUntil = os.clock() + 1.5
		press(target)
	end)
	task.defer(function() -- every system is loaded by now
		local menu = a.systems.CabinMenu
		if not menu then return end
		for name, act in Acts do
			if act.menu then
				menu.entry({ name = act.label, order = act.menu, outside = act.outside, shown = function(v, seat) return Cabin.has(v, name) and (not act.driver or seat == "DriverSeat") end,
					state = function(v) return Cabin.state(v.car, name) end, use = function(v) Cabin.use(name, "press", nil, v.car) end })
			end
		end
	end)
end
local KIT = {
	Horn = { "driver", 0, 2, -2.05 }, Left = { "driver", -.92, 2.12, -2.3 }, Right = { "driver", -.66, 2.12, -2.3 }, Lights = { "driver", .8, 2.12, -2.3 },
	Bonnet = { "driver", -.72, 1.52, -2.62 }, Boot = { "driver", -.46, 1.52, -2.62 },
	Radio = { "middle", 0, 1.86, -2.36 }, Volume = { "middle", .3, 1.62, -2.34 }, Hazard = { "middle", 0, 1.16, -2.28 },
	WindowFL = { "door", -.92, 1.32, -1.75 }, WindowFR = { "door", .92, 1.32, -1.75 }, WindowRL = { "door", -.92, 1.32, -1.45 }, WindowRR = { "door", .92, 1.32, -1.45 },
}
function Cabin.enter(v)
	table.clear(spots)
	local k, done = v.k, {}
	local function put(name, at, set)
		done[name] = true
		if Acts[name] and Cabin.has(v, name) and not (set and set >= #(Acts[name].states or {})) then table.insert(spots, { name = name, at = v.offset * at, set = set }) end
	end
	for _, s in v.look.spots and v.look.spots.switches or {} do put(s[1], s[2] * k, s.set) end
	local kit = api.systems.Cockpit
	if kit and kit.fits(v) then -- the kit interior: every switch has its place, measured from the floor under the driver's seat
		local s = Seats.list(v.look, api.Sim.specs[v.look.spec])[1].at
		local side = kit.half(v, s.X)
		for name, p in KIT do put(name, s * Vector3.new(0, 1, 1) - v.offset.Position + Vector3.new(p[1] == "driver" and s.X + p[2] or p[1] == "door" and p[2] * side or p[2], p[3], p[4])) end
	end
	-- no spot given: spread the rest along the dash, measured from the driver's eye. Windows go on their door
	local eye = (v.look.eye or v.look.seat + Vector3.new(0, 3.05, -.2)) * k
	local rest = {}
	for name in Acts do if not done[name] then table.insert(rest, name) end end
	table.sort(rest)
	local x = 0
	for _, name in rest do
		local side = name:match("^Window.([LR])$")
		if name == "Horn" then put(name, v.look.steer and v.look.steer[1] * k or eye + Vector3.new(0, -.9, -1.9))
		elseif side then put(name, Vector3.new((side == "L" and -1 or 1) * v.spec.wheels.track[1] * 1.6, eye.Y - 1.1, name:find("^WindowR") and eye.Z + 1.5 or eye.Z - .9))
		elseif Cabin.has(v, name) then put(name, eye + Vector3.new(-math.sign(eye.X) * (.55 + x * .22), -1.05, -2)) x += 1 end
	end
end
function Cabin.leave() target = nil label.Visible = false letGo() table.clear(spots) end
function Cabin.update(_, v)
	local touch = touching()
	if holding and (touch and os.clock() - holding[2] > .5 or not touch and api.ctx.Use:GetState() ~= true) then letGo() end
	if not v or not v.shown or not api.Chase.inside() or busy() then target = nil
	elseif touch then if os.clock() > shownUntil then target = nil end
	else
		local cam = workspace.CurrentCamera
		local look = cam.CFrame.LookVector
		if api.Chase.cursor then local m = UIS:GetMouseLocation() look = cam:ViewportPointToRay(m.X, m.Y).Direction end
		target = find(v, look, NEAR)
	end
	Cabin.spots, Cabin.aimed = not busy() and spots or nil, target -- for systems/Highlights
	local down = not touch and api.ctx.Use:GetState() == true
	if down and not was then press(target) end
	was = down
	label.Visible = target ~= nil
	if target then
		local p = workspace.CurrentCamera:WorldToViewportPoint(v.shown * target.at)
		label.Position = UDim2.fromOffset(p.X, p.Y - 14)
		local a = Acts[target.name]
		local text = a.label .. "  " .. (target.set and a.states[target.set + 1] or Cabin.state(v.car, target.name))
		if label.Text ~= text then label.Text = text end
	end
end
return Cabin
