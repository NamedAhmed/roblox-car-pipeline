-- Headlights, tail, brake, reverse and indicators. Lamp meshes glow by themselves; the nearest lit cars also borrow a set of real lights.
local FAR, RIGS = 220, 6
local BLINK = .7 -- seconds for one on and off
local AMBER, WHITE, RED = Color3.fromRGB(255, 120, 10), Color3.fromRGB(255, 246, 228), Color3.fromRGB(255, 30, 16)
local ON = { head = 9, tail = 6, turn = 6, rev = 5 } -- how strongly a lit lamp mesh glows
local KIND = { Head = "head", Tail = "tail", Turn = "turn", Rev = "rev" } -- mesh name to lamp
local Lights = {}
local api
local cars, pool, made = {}, {}, 0

local function new(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function rig()
	local r = table.remove(pool)
	if r then return r end
	if made >= RIGS then return end
	made += 1
	r = { at = {} }
	local function spot(name, range, angle)
		local a = new("Attachment", { Name = name })
		r.at[name] = a
		r[name] = new("SpotLight", { Range = range, Angle = angle, Color = WHITE, Face = Enum.NormalId.Front, Shadows = false }, a)
	end
	spot("headL", 60, 62) spot("headR", 60, 62)
	spot("ahead", 60, 75) -- one light only reaches 17 m, so a second starts where the first fades
	spot("back", 16, 120)
	return r
end
local function drop(c)
	if not c.rig then return end
	for _, a in c.rig.at do a.Parent = nil end
	table.insert(pool, c.rig)
	c.rig = nil
end
local function lens(v, at, size, face, colour) -- a lamp the model has no mesh for: a flat lens on the real one, seen only while lit
	local p = new("Part", { Name = "Lens", Size = Vector3.new(size.X, size.Y, .05), Transparency = 1, CastShadow = false, CanCollide = false, CanQuery = false, CanTouch = false, Massless = true })
	local home = CFrame.lookAlong(at, face)
	p.CFrame = v.body.CFrame * home
	new("Weld", { Part0 = v.body, Part1 = p, C0 = home }, p)
	local g = new("SurfaceGui", { Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 100, LightInfluence = 0, Brightness = 2, MaxDistance = 400, Enabled = false }, p)
	local f = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = colour, BorderSizePixel = 0 }, g)
	new("UICorner", { CornerRadius = UDim.new(.3, 0) }, f)
	p.Parent = v.model
	return { gui = g, frame = f }
end
function Lights.start(a) api = a end
function Lights.add(v)
	local c = { roles = {} }
	local function role(n) c.roles[n] = c.roles[n] or { now = 0, want = 0, sa = {}, bare = {}, gui = {} } return c.roles[n] end
	local lo, hi = Vector3.one * 1e3, Vector3.one * -1e3
	local head, has = nil, {}
	for _, p in v.model:GetChildren() do
		if not p:IsA("MeshPart") then continue end
		local at = v.body.CFrame:PointToObjectSpace(p.Position)
		lo, hi = lo:Min(at - p.Size / 2), hi:Max(at + p.Size / 2)
		local kind = KIND[p.Name]
		local side = tostring(p:GetAttribute("Part") or ""):match("([LR])$")
		if kind == "head" then head = { x = side and math.abs(at.X) or p.Size.X * .4, y = at.Y, z = at.Z - p.Size.Z / 2, h = p.Size.Y } end
		local sa = kind and p:FindFirstChildOfClass("SurfaceAppearance")
		if sa and (kind ~= "turn" or side) then -- one mesh for both sides cannot blink on one side
			has[kind == "turn" and (at.Z < 0 and "turnF" or "turnR") or kind] = true
			local r = role(kind == "turn" and "turn" .. side or kind)
			local ok, mask = pcall(function() return sa.EmissiveMaskContent.Uri end)
			if ok and mask and mask ~= "" then table.insert(r.sa, { sa, sa.EmissiveStrength * (kind == "tail" and .5 or 1), ON[kind] })
			else table.insert(r.bare, { p, sa, p.Material, p.Color, kind == "tail" and RED or kind == "turn" and AMBER or WHITE }) end
		end
	end
	v.brake = {} -- the brake glow is done here, not in Visual
	local k, w, h = v.k, (hi.X - lo.X) / 2, hi.Y - lo.Y
	c.head = head or { x = w * .72, y = lo.Y + h * .45, z = lo.Z, h = .4 }
	c.back = hi.Z
	local rows = {}
	for _, l in v.look.spots and v.look.spots.lamps or {} do rows[l[1]] = { l[2] * k, l[3] * k, l[4] } end
	rows.turnF = rows.turnF or { Vector3.new(w * .85, c.head.y - c.head.h * .5 - .15, c.head.z), Vector2.new(.4, .13), -Vector3.zAxis }
	rows.turnR = rows.turnR or { Vector3.new(w * .8, lo.Y + h * .5, hi.Z), Vector2.new(.3, .2), Vector3.zAxis }
	rows.rev = rows.rev or { Vector3.new(w * .6, lo.Y + h * .42, hi.Z), Vector2.new(.25, .13), Vector3.zAxis }
	for n, l in rows do
		if has[n] then continue end
		for _, x in { -1, 1 } do
			local flip = Vector3.new(x, 1, 1)
			table.insert(role(n == "rev" and n or x < 0 and "turnL" or "turnR").gui, lens(v, l[1] * flip, l[2], l[3] * flip, n == "rev" and WHITE or AMBER))
		end
	end
	c.gear, c.axis = api.Sim.slot(api.Sim.style(v.root), "gear") -- the same place in every style
	cars[v] = c
end
function Lights.remove(v) if cars[v] then drop(cars[v]) cars[v] = nil end end
local function want(c, name, x) local r = c.roles[name] if r then r.want = x end end
function Lights.update(dt, mine, out)
	local eye, now = workspace.CurrentCamera.CFrame.Position, workspace:GetServerTimeNow()
	local ease = 1 - math.exp(-22 * dt) -- a bulb warms up and cools down
	for v, c in cars do
		local car, root = v.car, v.root
		local far = (root.Position - eye).Magnitude
		if far > 900 then drop(c) continue end
		local on, blink = car:GetAttribute("Lights") or 0, car:GetAttribute("Blink") or 0
		local gear = root:GetAttribute(c.gear)
		gear = gear and gear[c.axis] or 1
		local pedals = root:GetAttribute("i1") or Vector3.zero
		local seat = car:FindFirstChild("DriverSeat")
		local driven = seat and seat.Occupant ~= nil or root:GetAttribute("bot") == true
		local stop = driven and (v == mine and out and out.brake or (gear < 0 and pedals.X or pedals.Y)) or 0
		local braking, back = stop > .05, driven and gear < 0
		local flash = blink > 0 and ((now - (car:GetAttribute("BlinkAt") or 0)) % BLINK) < BLINK / 2
		want(c, "head", on == 0 and 0 or on == 1 and .55 or 1)
		want(c, "tail", braking and 1 or on > 0 and .35 or 0)
		want(c, "rev", back and 1 or 0)
		want(c, "turnL", flash and blink ~= 2 and 1 or 0)
		want(c, "turnR", flash and blink ~= 1 and 1 or 0)
		for _, r in c.roles do
			if r.now ~= r.want then
				r.now = math.abs(r.want - r.now) < .02 and r.want or r.now + (r.want - r.now) * ease
				for _, s in r.sa do s[1].EmissiveStrength = s[2] + (s[3] - s[2]) * r.now end
				for _, b in r.bare do -- no glow map: the whole lens lights up instead
					local lit = r.now > .08
					b[2].Parent = not lit and b[1] or nil
					b[1].Material = lit and Enum.Material.Neon or b[3]
					b[1].Color = lit and Color3.new():Lerp(b[5] == WHITE and v.lamp or b[5], .35 + .65 * r.now) or b[4]
				end
				for _, g in r.gui do g.gui.Enabled = r.now > .03 g.frame.BackgroundTransparency = 1 - r.now * .85 end
			end
		end
		if far > FAR or not (on > 0 or braking or back) then drop(c) continue end
		local r = c.rig
		if not r then
			r = rig()
			if not r then continue end
			c.rig = r
			local h, down = c.head, CFrame.Angles(-.07, 0, 0)
			r.at.headL.CFrame, r.at.headR.CFrame = CFrame.new(-h.x, h.y, h.z - .3) * down, CFrame.new(h.x, h.y, h.z - .3) * down
			r.at.ahead.CFrame = CFrame.new(0, h.y + 1, h.z - 38) * down
			r.at.back.CFrame = CFrame.new(0, h.y, c.back + .3) * CFrame.Angles(0, math.pi, 0) * CFrame.Angles(-.3, 0, 0)
			for _, a in r.at do a.Parent = v.body end
		end
		for _, n in { "headL", "headR" } do r[n].Color = v.lamp or WHITE r[n].Enabled, r[n].Brightness, r[n].Shadows = on > 0, on == 2 and 6 or 3, v == mine end
		r.ahead.Enabled, r.ahead.Brightness = on > 0 and far < 120, on == 2 and 4 or 1.2
		r.back.Color, r.back.Brightness = back and WHITE or RED, back and 1.6 or braking and 1.4 or .4
	end
end
return Lights
