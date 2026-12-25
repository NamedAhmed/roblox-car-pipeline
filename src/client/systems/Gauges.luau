-- The rev counter cluster: boost, nitrous, revs, gear, speed, throttle and brake. Art and layout from an earlier street racer screen, driven by the real car.
local UIS = game:GetService("UserInputService")
local Gauges = {}
local V2, clamp = Vector2.new, math.clamp
local ID = { dial = 86441742351288, n2o = 133008345300995, n2ored = 107913816769094, thr = 110560675322863, brk = 97116753506007, needle = 140721678808283, needle2 = 72454986052218, digits = 82362945197391 }
local gui, holder, scale, tach, boost, nos, n2o, n2oRed, thr, brk, gear
local speed, parts = {}, {}
local z = 0
local function img(name, x, y, w, h)
	z += 1
	local l = Instance.new("ImageLabel")
	l.Name, l.BackgroundTransparency, l.Image, l.Position, l.Size, l.ZIndex = name, 1, "rbxassetid://" .. ID[name], UDim2.fromOffset(x, y), UDim2.fromOffset(w, h), z
	l.Parent = holder
	return l
end
local function sheet(name, x, y, w, h, cw, ch, cols) -- 21 pictures of an arc filling up
	local l, was = img(name, x, y, w, h), -1
	l.ImageRectSize = V2(cw, ch)
	return function(t)
		local i = math.round(clamp(t, 0, 1) * 20)
		if i ~= was then was = i l.ImageRectOffset = V2(i % cols * cw, i // cols * ch) end
	end, l
end
local function needle(name, cx, cy, size)
	local l = img(name, cx - size / 2, cy - size / 2, size, size)
	return function(a) l.Rotation = a end, l
end
local function digit(x, y, col, row) -- cells are 64 x 96. Row 0 lit, 1 red gear, 2 unlit
	local l = img("digits", x, y, 64, 96)
	l.ImageRectSize, l.ImageRectOffset = V2(64, 96), V2(col * 64, row * 96)
	return l
end
function Gauges.start(api)
	gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn, gui.ScreenInsets, gui.Enabled = "CarGauges", false, Enum.ScreenInsets.DeviceSafeInsets, false
	holder = Instance.new("Frame")
	holder.BackgroundTransparency, holder.AnchorPoint, holder.Position, holder.Size = 1, V2(1, 1), UDim2.new(1, -14, 1, -10), UDim2.fromOffset(900, 636)
	holder.Parent = gui
	scale = Instance.new("UIScale")
	scale.Parent = holder
	img("dial", 0, 0, 900, 636)
	thr = sheet("thr", 648, 180, 180, 410, 142, 325, 7)
	brk = sheet("brk", 240, 180, 180, 410, 142, 325, 7)
	n2o = sheet("n2o", 30, 355, 214, 180, 200, 168, 5)
	n2oRed = img("n2ored", 30, 355, 214, 180)
	tach = needle("needle", 534, 326, 528)
	boost = needle("needle2", 137, 231, 236)
	nos = needle("needle2", 137, 465, 236)
	digit(502, 357, 1, 2)
	gear = digit(502, 357, 10, 1)
	for i = 1, 3 do digit(442 + (i - 1) * 60, 457, 0, 2) speed[i] = digit(442 + (i - 1) * 60, 457, 0, 0) end
	gui.Parent = api.me:WaitForChild("PlayerGui")
	Gauges.hud, Gauges.systems = api.Hud, api.systems
end
local rev, press, gas, stop = 0, 0, 0, 0
function Gauges.update(dt, v, out)
	local s = out and out.s
	local on = v ~= nil and s ~= nil and not Gauges.hud.passenger and not Gauges.hud.quiet and not (Gauges.systems.Cockpit and Gauges.systems.Cockpit.dials(v)) -- the dash has its own dials
	if gui.Enabled ~= on then gui.Enabled = on end
	if not on then return end
	local touch = UIS.PreferredInput == Enum.PreferredInput.Touch
	local view = workspace.CurrentCamera.ViewportSize
	scale.Scale = (touch and .36 or .5) * clamp(view.Y / 720, .7, 1.6)
	holder.AnchorPoint = touch and V2(.5, 0) or V2(1, 1)
	holder.Position = touch and UDim2.new(.5, 0, 0, 4) or UDim2.new(1, -14, 1, -10)
	local e = v.spec.engine
	local r = clamp(s.rpm / e.redline, 0, 1.04)
	rev += (r - rev) * (1 - math.exp(-22 * dt))
	gas += ((s.gas or 0) - gas) * (1 - math.exp(-14 * dt))
	stop += ((out.brake or 0) - stop) * (1 - math.exp(-16 * dt))
	press += (gas * clamp(rev * 1.3, 0, 1) - press) * (1 - math.exp(-(gas > press and 3 or 9) * dt))
	tach(-120 + rev * 216) -- the red starts at 0.9 of the dial. The speed below is in mph, as the art says
	boost(-120 + press * 200)
	local tank = v.spec.boost and clamp(s.boost or 0, 0, 1) or 0
	nos(-120 + tank * 240)
	n2o(tank) n2oRed.Visible = tank > .02
	thr(gas) brk(stop)
	gear.ImageRectOffset = V2((s.gear >= 1 and math.min(math.floor(s.gear), 9) or 10) * 64, 96)
	local text = tostring(math.min(999, math.floor(math.abs(out.vf) * 2.237 + .5)))
	for i, l in speed do
		local at = #text - 3 + i
		l.Visible = at >= 1
		if at >= 1 then l.ImageRectOffset = V2(tonumber(text:sub(at, at)) * 64, 0) end
	end
end
return Gauges
