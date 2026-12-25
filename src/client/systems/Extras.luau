-- The parts of customising that are light, fire and colour: headlight colour, underglow, tyre smoke, exhaust flames, stripes and number plates.
-- What can be chosen is in kit/ModList. Nothing here runs for a car that has none of it.
local RS = game:GetService("ReplicatedStorage")
local List = require(RS:WaitForChild("CarKit"):WaitForChild("ModList"))
local Extras = {}
local api
local cars = {} -- v -> what it wears
local FAR = 200
local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local function pick(v, key) local r = List.byKey[key] local x = v.car:GetAttribute(r.name) return x and r.byId[x] end

local function under(v, m)
	local c = pick(v, "Under")
	if m.under then for _, a in m.under do a:Destroy() end m.under = nil end
	if not c then return end
	m.under = {}
	for _, z in { -v.look.front * .6 * v.k, -v.look.rear * .6 * v.k } do
		local a = make("Attachment", { CFrame = CFrame.new(0, .7, z) }, v.body)
		make("PointLight", { Color = c.light, Range = 8, Brightness = 5, Shadows = false }, a)
		table.insert(m.under, a)
	end
end
local function stripes(v, m)
	for _, p in m.stripes or {} do p:Destroy() end
	m.stripes = nil
	local c = pick(v, "Stripes")
	local folder = c and RS:FindFirstChild("CarSkins")
	folder = folder and folder:FindFirstChild(v.look.body)
	if not folder then return end
	m.stripes = {}
	for _, q in folder:GetChildren() do
		if q.Name:match("^%a+") == c.skin then
			local p = q:Clone()
			p.Size *= v.k
			p.Anchored, p.Color, p.Material, p.Reflectance = false, v.car:GetAttribute("Mod_StripeColour") or Color3.fromRGB(236, 236, 230), Enum.Material.SmoothPlastic, .06
			make("Weld", { Part0 = v.body, Part1 = p, C0 = CFrame.new(q:GetAttribute("At") * v.k) }, p)
			p.Parent = v.model
			table.insert(m.stripes, p)
		end
	end
end
local function plate(v, m)
	if m.plate then m.plate:Destroy() m.plate = nil end
	local list = v.car:GetAttribute("Mod_Plate") and v.parts.Plate
	for _, p in list or {} do
		if p.Name == "Plate" then
			m.plate = make("SurfaceGui", { Face = Enum.NormalId.Back, CanvasSize = Vector2.new(236, 118), LightInfluence = 1, MaxDistance = 60 }, p)
			make("TextLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = v.car.Name:upper():sub(1, 7), TextScaled = true, TextColor3 = Color3.fromRGB(24, 30, 60), FontFace = Font.fromName("BuilderSans", Enum.FontWeight.ExtraBold) }, m.plate)
			break
		end
	end
end
local function flames(v, m)
	local on = pick(v, "Backfire")
	if m.fire then for _, a in m.fire do a:Destroy() end m.fire = nil end
	if not (on and on.flame) then return end
	local s = api.systems.Mods.spot(v, "Tips")
	if not s then return end
	m.fire = {}
	for _, x in { -1, 1 } do
		local a = make("Attachment", { CFrame = CFrame.new(Vector3.new(s.at.X * x, s.at.Y, s.at.Z + .3) * v.k) }, v.body)
		make("ParticleEmitter", { Name = "Fire", Rate = 0, Texture = "rbxasset://textures/particles/fire_main.dds", EmissionDirection = Enum.NormalId.Back, Speed = NumberRange.new(9, 15), Lifetime = NumberRange.new(.07, .14), LightEmission = 1, LightInfluence = 0,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, .35), NumberSequenceKeypoint.new(.4, .75), NumberSequenceKeypoint.new(1, .1) }), Color = ColorSequence.new(Color3.fromRGB(120, 170, 255), Color3.fromRGB(255, 130, 30)), Transparency = NumberSequence.new(.1, 1), SpreadAngle = Vector2.new(7, 7), LockedToPart = true }, a)
		make("PointLight", { Name = "Flash", Color = Color3.fromRGB(255, 150, 60), Range = 12, Brightness = 0 }, a)
		table.insert(m.fire, a)
	end
end
local ROWS = { Mod_Under = under, Mod_Stripes = stripes, Mod_StripeColour = stripes, Mod_Backfire = flames }
function Extras.start(a)
	api = a
	task.defer(function() table.insert(a.systems.Sound.popped, function(v)
		local m = cars[v]
		if not (m and m.fire) then return end
		for _, at in m.fire do at.Fire:Emit(5) at.Flash.Brightness = 5 end
		m.flash = .06
	end) end)
end
function Extras.add(v)
	local m = {}
	cars[v] = m
	for name, fn in ROWS do if v.car:GetAttribute(name) ~= nil then fn(v, m) end end
	m.plateSoon = v.car:GetAttribute("Mod_Plate") ~= nil and .3 or nil
	v.smoke = pick(v, "Smoke") and pick(v, "Smoke").smoke
	v.lamp = pick(v, "Heads") and pick(v, "Heads").light
	m.event = v.car.AttributeChanged:Connect(function(name)
		if ROWS[name] then ROWS[name](v, m)
		elseif name == "Mod_Smoke" then local s = pick(v, "Smoke") v.smoke = s and s.smoke
		elseif name == "Mod_Heads" then local s = pick(v, "Heads") v.lamp = s and s.light
		elseif name:sub(1, 4) == "Mod_" and v.car:GetAttribute("Mod_Plate") then m.plateSoon = .1 end -- the parts are rebuilt on every change
	end)
end
function Extras.remove(v) if cars[v] then cars[v].event:Disconnect() cars[v] = nil end end
function Extras.update(dt)
	for v, m in cars do
		if m.flash then m.flash -= dt if m.flash <= 0 then m.flash = nil for _, a in m.fire or {} do a.Flash.Brightness = 0 end end end
		if m.plateSoon then m.plateSoon -= dt if m.plateSoon <= 0 then m.plateSoon = nil plate(v, m) end end
		if m.stripes then -- a stripe is one piece, so it leaves while the bonnet or boot is up
			local lid, boot = v.moving.Bonnet, v.moving.Boot
			local hide = lid and lid.now > .02 or boot and boot.now > .02 or false
			if hide ~= m.hide then m.hide = hide for _, p in m.stripes do p.LocalTransparencyModifier = hide and 1 or 0 end end
		end
	end
end
return Extras
