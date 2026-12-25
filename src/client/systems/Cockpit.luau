-- The view from the seat. Builds the kit interior (kit/CabinKit) round the driver of a sealed body, and puts live dials in every car that has none.
-- Only your own car, only in the cockpit view: a street of parked cars pays nothing for it.
local RS, Players = game:GetService("ReplicatedStorage"), game:GetService("Players")
local Kit = RS:WaitForChild("CarKit")
local Cabins, Seats = require(Kit:WaitForChild("CabinKit")), require(Kit:WaitForChild("Seats"))
local V, clamp = Vector3.new, math.clamp
local Cockpit = {}
local api
local now -- the one that is built: { v, parts, hidden, dials }
local KEEP = { Bonnet = true, BumperF = true, PlateFL = true, PlateFR = true, PlateNose = true, HeadL = true, HeadR = true, Scoop = true, Bull = true, Lip = true, Hook = true, MirrorL = true, MirrorR = true }
local REF = 2.6 -- half the width the kit was drawn at
local AXLE = V(0, .34, .94)

local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function modelled(v) return v.inside[1] ~= nil end -- a body with its own finished cabin
function Cockpit.fits(v) return v.look.closed == true and RS:FindFirstChild("CarCabins") ~= nil end

---- dials
local W, H = 432, 162
local function label(parent, props)
	local l = make("TextLabel", { BackgroundTransparency = 1, FontFace = Font.fromName("BuilderSans", Enum.FontWeight.Bold), TextColor3 = Color3.fromRGB(240, 241, 243) }, nil)
	for k, x in props do l[k] = x end
	l.Parent = parent
	return l
end
local function clock(parent, x, r, cream, top, red) -- a round dial with marks. returns the needle
	local back, ink = cream and Color3.fromRGB(226, 214, 184) or Color3.fromRGB(12, 13, 15), cream and Color3.fromRGB(34, 28, 24) or Color3.fromRGB(232, 234, 236)
	local d = make("Frame", { AnchorPoint = Vector2.new(.5, .5), Position = UDim2.fromOffset(x, H / 2), Size = UDim2.fromOffset(r * 2, r * 2), BackgroundColor3 = back, BorderSizePixel = 0 }, parent)
	make("UICorner", { CornerRadius = UDim.new(.5, 0) }, d)
	for n = 0, 20 do
		local a = math.rad(-130 + n * 13)
		local big = n % 4 == 0
		local len, far = big and 12 or 6, r - 6
		make("Frame", { AnchorPoint = Vector2.new(.5, .5), Position = UDim2.fromOffset(r + math.sin(a) * (far - len / 2), r - math.cos(a) * (far - len / 2)), Size = UDim2.fromOffset(big and 3 or 2, len), Rotation = math.deg(a), BackgroundColor3 = red and n >= 18 and Color3.fromRGB(214, 48, 34) or ink, BorderSizePixel = 0 }, d)
		if big then label(d, { AnchorPoint = Vector2.new(.5, .5), Position = UDim2.fromOffset(r + math.sin(a) * (far - 25), r - math.cos(a) * (far - 25)), Size = UDim2.fromOffset(30, 16), Text = tostring(math.round(top * n / 20)), TextSize = 15, TextColor3 = ink }) end
	end
	local hand = make("Frame", { AnchorPoint = Vector2.new(.5, .5), Position = UDim2.fromOffset(r, r), Size = UDim2.fromOffset(4, r * 1.62), BackgroundTransparency = 1 }, d)
	make("Frame", { Size = UDim2.fromScale(1, .58), BackgroundColor3 = cream and Color3.fromRGB(160, 30, 20) or Color3.fromRGB(255, 96, 40), BorderSizePixel = 0 }, hand)
	make("UICorner", { CornerRadius = UDim.new(.5, 0) }, make("Frame", { AnchorPoint = Vector2.new(.5, .5), Position = UDim2.fromOffset(r, r), Size = UDim2.fromOffset(16, 16), BackgroundColor3 = ink, BorderSizePixel = 0 }, d))
	return hand
end
local function dials(face, kind, spec)
	local g = make("SurfaceGui", { Face = Enum.NormalId.Back, CanvasSize = Vector2.new(W, H), LightInfluence = .25, Brightness = 1.4, MaxDistance = 12 }, face)
	local red = spec.engine.redline
	local top = clamp(math.ceil(red / 1000 / .9), 5, 12)
	local fast = math.ceil((spec.top or 260) / 1.6 / 20) * 20
	local d = { gui = g }
	if kind == "digital" then
		d.bar = {}
		for n = 1, 24 do d.bar[n] = make("Frame", { Position = UDim2.fromOffset(12 + (n - 1) * 17.1, 14), Size = UDim2.fromOffset(13, 34), BorderSizePixel = 0 }, g) end
		d.speed = label(g, { Position = UDim2.fromOffset(20, 60), Size = UDim2.fromOffset(200, 90), TextSize = 88, TextXAlignment = Enum.TextXAlignment.Left })
		label(g, { Position = UDim2.fromOffset(190, 112), Size = UDim2.fromOffset(60, 24), TextSize = 20, Text = "mph", TextColor3 = Color3.fromRGB(150, 154, 160) })
		d.gear = label(g, { Position = UDim2.fromOffset(330, 56), Size = UDim2.fromOffset(80, 96), TextSize = 96, TextColor3 = Color3.fromRGB(255, 176, 40) })
	else
		local cream = kind == "cream"
		d.rev, d.top = clock(g, 82, 74, cream, top, true), top * 1000
		d.kmh, d.fast = clock(g, W - 82, 74, cream, fast), fast
		d.gear = label(g, { AnchorPoint = Vector2.new(.5, .5), Position = UDim2.fromScale(.5, .5), Size = UDim2.fromOffset(70, 60), TextSize = 54 })
	end
	return d
end
local LIT, OFF, HOT = Color3.fromRGB(70, 220, 120), Color3.fromRGB(38, 40, 44), Color3.fromRGB(240, 60, 40)
local function read(d, v, s, vf)
	local kmh = math.abs(vf) * 2.237 -- miles an hour, like the cluster on screen
	if d.rev then
		d.rev.Rotation = -130 + clamp(s.rpm / d.top, 0, 1) * 260
		d.kmh.Rotation = -130 + clamp(kmh / d.fast, 0, 1) * 260
	else
		local lit = math.floor(clamp(s.rpm / v.spec.engine.redline, 0, 1) * 24 + .5)
		if lit ~= d.lit then d.lit = lit for n, b in d.bar do b.BackgroundColor3 = n > lit and OFF or n > 20 and HOT or LIT end end
		local text = tostring(math.floor(kmh + .5))
		if d.speed.Text ~= text then d.speed.Text = text end
	end
	local gear = s.gear < 0 and "R" or s.gear == 0 and "N" or tostring(math.floor(s.gear))
	if d.gear.Text ~= gear then d.gear.Text = gear end
end

---- building
local function piece(n, style, name, hub, at, wide, only)
	local folder = RS.CarCabins:FindFirstChild(name)
	local seats = n.v.car:GetAttribute("Mod_CabinColour")
	local face
	for _, q in folder and folder:GetChildren() or {} do
		if only and not only[q.Name] then continue end
		local p = q:Clone()
		p.Size *= V(wide, 1, 1)
		p.Anchored, p.Massless, p.CastShadow, p.CollisionGroup = false, true, false, "Ghost"
		Cabins.paint(p, style, seats)
		local w = make("Weld", { Part0 = hub, Part1 = p, C0 = at * CFrame.new(q:GetAttribute("At") * V(wide, 1, 1)) }, p)
		p.CFrame = hub.CFrame * w.C0
		p.Parent = n.folder
		if p.Name == "Face" then face = p end
	end
	return face
end
local function build(v)
	local look, k = v.look, v.k
	local n = { v = v, hidden = {}, folder = make("Folder", { Name = "Cockpit" }, v.model) }
	local picked = v.car:GetAttribute("Mod_Cabin")
	local style = Cabins.style(look, picked)
	local shift = v.offset.Position
	local list = Seats.list(look, api.Sim.specs[look.spec])
	local seat = list[1].at - shift
	local floor = CFrame.new(0, seat.Y, seat.Z)
	n.sealed = Cockpit.fits(v)
	local hub = seat + V(0, 3.05 - 1.05, -.2 - 1.9)
	if n.sealed then
		local door = look.box and (look.box.DoorFR or look.box.WindowFR)
		local half = clamp(door and math.abs(door[1].X) * k - .1 or v.spec.wheels.track[1] * 1.6, math.abs(seat.X) + .85, 2.9)
		n.half = half
		local wide = half / REF
		piece(n, style, "Shell", v.body, floor, wide)
		piece(n, style, "Mirror", v.body, floor, 1)
		piece(n, style, "Dash" .. style.dash, v.body, floor, wide)
		local middle = math.abs(seat.X) < .5
		for i, s in list do
			if s.kind ~= "ride" and s.kind ~= "stand" and s.at.Z - shift.Z < seat.Z + 1 then
				piece(n, style, "Seat" .. style.seat, v.body, CFrame.new(s.at - shift), 1)
				if math.abs(s.at.X) < .5 then middle = true end
			end
		end
		if not middle then piece(n, style, "Console", v.body, floor, 1) end
		piece(n, style, "Pedals", v.body, floor * CFrame.new(seat.X, 0, 0), 1)
	end
	if n.sealed or style.own == false then
		if not v.wheel then
			v.wheelAt = CFrame.lookAlong(hub, AXLE)
			v.wheel = make("Part", { Name = "SteerHub", Size = Vector3.one * .2, Transparency = 1, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, CFrame = v.body.CFrame * CFrame.lookAlong(hub, AXLE) }, v.model)
		end
	end
	if (n.sealed or style.own == false) and v.wheel then
		local turned = CFrame.Angles(0, math.pi, 0)
		piece(n, style, "Wheel" .. style.wheel, v.wheel, turned, 1)
		piece(n, style, "Column", v.body, v.wheelAt * turned, 1)
	end
	local at = look.dials and look.dials * k or V(seat.X, seat.Y + 2.36, seat.Z - 2.62)
	local face = piece(n, style, "Dials", v.body, CFrame.new(at) * CFrame.Angles(math.rad(-14), 0, 0), 1)
	if face then n.dials = dials(face, style.dials, v.spec) end
	return n
end
local function hide(n) -- the sealed body goes, its bonnet and front wings stay
	local v = n.v
	for _, p in v.model:GetChildren() do
		if not p:IsA("BasePart") or n.hidden[p] then continue end
		local on = p:GetAttribute("Part")
		local skin = p.Name:match("^%a+")
		if (n.sealed and not KEEP[on] and p.Name ~= "Wheel_FL" and p.Name ~= "Wheel_FR") or skin == "Snow" or skin == "Mud" then
			n.hidden[p] = true
			p.LocalTransparencyModifier = 1
		end
	end
end
local function ghosts(v, on) -- the people in a sealed car are only drawn for each other in here
	for _, r in v.riders do
		for q, was in r.ghost or {} do q.Transparency = on and was or 1 end
	end
end
local function clear()
	if not now then return end
	for p in now.hidden do if p.Parent then p.LocalTransparencyModifier = 0 end end
	if now.sealed then ghosts(now.v, false) end
	now.folder:Destroy()
	now = nil
end
function Cockpit.start(a) api = a end
function Cockpit.leave() clear() end
function Cockpit.remove(v) if now and now.v == v then clear() end end
local tick = 0
function Cockpit.update(dt, v, out)
	local want = v ~= nil and v.shown ~= nil and api.Chase.inside() and not modelled(v) and RS:FindFirstChild("CarCabins") ~= nil
	local key = want and tostring(v.car:GetAttribute("Mod_Cabin")) .. tostring(v.car:GetAttribute("Mod_CabinColour"))
	if now and (not want or now.v ~= v or now.key ~= key) then clear() end
	if not want then return end
	if not now then now = build(v) now.key = key tick = 1 end
	tick += dt
	if tick > .25 then tick = 0 hide(now) if now.sealed then ghosts(v, true) end end
	if now.dials and out and out.s then read(now.dials, v, out.s, out.vf) end
end
return Cockpit
