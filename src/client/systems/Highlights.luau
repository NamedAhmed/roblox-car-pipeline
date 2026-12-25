-- Shows what a press will act on. On foot: the door, lid or whole car in reach. In the driver's view: a small dot on every switch, a ring on the one you point at.
-- What is in reach is decided in systems/People (People.spot) and systems/Cabin (Cabin.spots). This file only draws it.
local Light = {}
local api, shown, key, gui
local pool, dots, last, again = {}, {}, {}, 0
local DARK = Color3.fromRGB(20, 18, 16)
local WARM = Color3.fromRGB(255, 214, 140)

local function pieces(v, what, from)
	local on
	if what == "Boot" then on = v.look.trunk and v.look.trunk.lid
	elseif what ~= "Push" then
		local best = 12
		for name, list in v.parts do
			if name:find("^Door") and list[1] and v.moving[name] then
				local d = (v.moving[name].hub.Position - from).Magnitude
				if d < best then best, on = d, name end
			end
		end
	end
	local out = {}
	for _, p in on and v.parts[on] or {} do if p.Parent then table.insert(out, p) end end
	if on and what ~= "Boot" then for _, p in v.parts["Window" .. on:sub(5)] or {} do table.insert(out, p) end end
	if #out == 0 then table.insert(out, v.model) end -- nothing to single out: the whole car
	return out
end
local function clear() for _, h in pool do h.Enabled, h.Adornee = false, nil end shown, key = nil, nil last = {} end
local function show(list)
	local big, size = 1, 0
	for n, p in list do local s = p:IsA("BasePart") and p.Size.Magnitude or 1e9 if s > size then big, size = n, s end end
	for n, p in list do
		local h = pool[n]
		if not h then
			h = Instance.new("Highlight")
			h.DepthMode, h.FillColor, h.OutlineColor = Enum.HighlightDepthMode.Occluded, WARM, WARM
			h.Parent = gui
			pool[n] = h
		end
		h.Adornee, h.Enabled = p, true
		h:SetAttribute("Line", n == big) -- one outline, or every seam between two meshes gets a line
	end
	for n = #list + 1, #pool do pool[n].Enabled, pool[n].Adornee = false, nil end
	shown = 0
end
function Light.start(a)
	api = a
	gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder = "Highlights", false, true, 1
	gui.Parent = a.me:WaitForChild("PlayerGui")
end
local function dot(n)
	local d = dots[n]
	if d then return d end
	d = Instance.new("Frame")
	d.AnchorPoint, d.BorderSizePixel, d.BackgroundColor3 = Vector2.new(.5, .5), 0, WARM
	local c = Instance.new("UICorner") c.CornerRadius = UDim.new(.5, 0) c.Parent = d
	local s = Instance.new("UIStroke") s.Color, s.Thickness, s.Transparency = WARM, 2, 1 s.Parent = d
	d.Parent = gui
	dots[n] = d
	return d
end
function Light.update(dt, v)
	-- on foot
	local spot = not v and api.systems.People and api.systems.People.spot
	local mine = spot and api.Visual.cars[spot.car.PrimaryPart]
	if mine then
		if key ~= spot.car or os.clock() > again then -- looked up a few times a second: parts can be swapped or fall off
			again = os.clock() + .15
			local me = api.me.Character and api.me.Character:FindFirstChild("HumanoidRootPart")
			local list = me and pieces(mine, spot.what, me.Position) or {}
			local same = #list == #last
			for n, p in list do if last[n] ~= p then same = false break end end
			if not same or key ~= spot.car then show(list) last, key = list, spot.car end
		end
	elseif key then clear() end
	if shown and shown < 1 then
		shown = math.min(1, shown + dt / .14)
		for _, h in pool do if h.Enabled then
			local whole = h.Adornee and h.Adornee:IsA("Model")
			h.FillTransparency = 1 - (whole and .06 or .20) * shown
			h.OutlineTransparency = h:GetAttribute("Line") and 1 - .85 * shown or 1
		end end
	end
	-- in the seat
	local cabin, used = api.systems.Cabin, 0
	if v and v.shown and cabin and cabin.spots and api.Chase.inside() then
		local cam = workspace.CurrentCamera
		for _, s in cabin.spots do
			local p = cabin.seen(v, s)
			if p then
				used += 1
				local d, hot = dot(used), s == cabin.aimed
				local size = math.max(8, cam.ViewportSize.Y * .0095) * (hot and 2.4 or 1)
				d.Visible, d.Position, d.Size = true, UDim2.fromOffset(p.X, p.Y), UDim2.fromOffset(size, size)
				d.BackgroundTransparency = hot and 1 or .2
				d.UIStroke.Color, d.UIStroke.Transparency = hot and WARM or DARK, hot and 0 or .55 -- the dark rim keeps it readable on cream leather
			end
		end
	end
	for n = used + 1, #dots do dots[n].Visible = false end
end
return Light
