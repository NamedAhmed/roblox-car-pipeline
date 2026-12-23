-- The gun in the hands of whoever leans out: shape, flash, sound, dust and marks. The server decides what was hit.
local Players, RS = game:GetService("Players"), game:GetService("ReplicatedStorage")
local List = require(RS:WaitForChild("CarKit"):WaitForChild("Guns"))
local Guns = {}
local V = Vector3.new
local api, dot, remote, holder, dust, sparks
local held, marks, used = {}, {}, 0 -- held[player]: a gun model and its sound
local ready, shots, down = 0, 0, false
local ray = RaycastParams.new()
ray.CollisionGroup = "Shot"
local function make(class, props, parent) local o = Instance.new(class) for k, v in props do o[k] = v end o.Parent = parent return o end
local GHOST = { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false }
local function part(props, parent) local p = make("Part", GHOST, nil) for k, v in props do p[k] = v end p.Parent = parent return p end

local function build(gun)
	local g = { gun = gun, parts = {}, at = {}, folder = make("Folder", { Name = gun.name }, holder) }
	for _, d in gun.parts do
		local round = d[4] == "Cylinder"
		local p = part({ Size = round and V(d[1].Z, d[1].X, d[1].Y) or d[1], Color = d[3], Material = Enum.Material.Metal, Shape = round and Enum.PartType.Cylinder or Enum.PartType.Block }, g.folder)
		table.insert(g.parts, p)
		table.insert(g.at, CFrame.new(d[2]) * (round and CFrame.Angles(0, math.pi / 2, 0) or CFrame.identity))
	end
	local tip = part({ Size = Vector3.one * .05, Transparency = 1 }, g.folder)
	table.insert(g.parts, tip) table.insert(g.at, CFrame.new(gun.muzzle))
	g.tip = tip
	g.light = make("PointLight", { Color = Color3.fromRGB(255, 196, 130), Range = 9, Brightness = 2, Enabled = false }, tip)
	g.flash = make("ParticleEmitter", { Texture = "rbxasset://textures/particles/fire_main.dds", Rate = 0, Lifetime = NumberRange.new(.04), Speed = NumberRange.new(2), Size = NumberSequence.new(.35, .5), LightEmission = 1, Color = ColorSequence.new(Color3.fromRGB(255, 220, 170)), EmissionDirection = Enum.NormalId.Front, Rotation = NumberRange.new(0, 360), LockedToPart = true }, tip)
	g.smoke = make("ParticleEmitter", { Texture = "rbxasset://textures/particles/smoke_main.dds", Rate = 0, Lifetime = NumberRange.new(.3, .7), Speed = NumberRange.new(2, 5), Size = NumberSequence.new(.2, 1.1), Transparency = NumberSequence.new(.8, 1), EmissionDirection = Enum.NormalId.Front }, tip)
	local out = make("AudioEmitter", {}, tip)
	g.sounds = {}
	for n = 1, 4 do
		local a = make("AudioPlayer", { Asset = "rbxassetid://" .. (n < 4 and gun.sound or gun.reloadSound), Volume = n < 4 and gun.volume or gun.volume * .5 }, tip)
		make("Wire", { SourceInstance = a, TargetInstance = out }, a)
		g.sounds[n] = a
	end
	g.n = 0
	return g
end
local function bang(g)
	g.n = g.n % 3 + 1
	g.sounds[g.n].TimePosition = 0
	g.sounds[g.n]:Play()
	g.flash:Emit(1) g.smoke:Emit(2)
	g.light.Enabled = true
	task.delay(.04, function() g.light.Enabled = false end)
end
local function impact(from, to) -- every client looks for the surface itself, so only one point is sent
	local d = to - from
	if d.Magnitude < .1 then return end
	local hit = workspace:Raycast(from, d + d.Unit * 2, ray)
	if not hit then return end
	local p = hit.Instance
	local car = p:IsDescendantOf(workspace.Cars)
	local flesh = p.Parent and p.Parent:FindFirstChildOfClass("Humanoid")
	local at = CFrame.lookAlong(hit.Position, hit.Normal)
	dust.Parent.WorldCFrame = at
	if car or hit.Material == Enum.Material.Metal then sparks:Emit(4) end
	dust.Color = ColorSequence.new((car or flesh) and Color3.fromRGB(120, 118, 114) or p:IsA("BasePart") and p.Color:Lerp(Color3.fromRGB(150, 142, 128), .5) or Color3.fromRGB(130, 118, 98))
	dust:Emit(flesh and 2 or 6)
	if car or flesh or not p.Anchored then return end
	used = used % 60 + 1
	local m = marks[used] or part({ Shape = Enum.PartType.Cylinder, Size = V(.02, .17, .17), Color = Color3.fromRGB(28, 26, 25), Material = Enum.Material.Slate }, holder)
	marks[used] = m
	m.CFrame = at * CFrame.Angles(0, math.pi / 2, 0)
end
function Guns.start(a)
	api, remote = a, RS:WaitForChild("Shot")
	holder = make("Folder", { Name = "Guns" }, workspace)
	local spot = make("Attachment", {}, part({ Transparency = 1, Size = Vector3.one * .1, CFrame = CFrame.identity }, holder))
	dust = make("ParticleEmitter", { Texture = "rbxasset://textures/particles/smoke_main.dds", Rate = 0, Lifetime = NumberRange.new(.4, .9), Speed = NumberRange.new(2, 7), SpreadAngle = Vector2.new(28, 28), Drag = 4, EmissionDirection = Enum.NormalId.Front, Size = NumberSequence.new(.25, 1.6), Transparency = NumberSequence.new(.55, 1) }, spot)
	sparks = make("ParticleEmitter", { Texture = "rbxasset://textures/particles/sparkles_main.dds", Rate = 0, Lifetime = NumberRange.new(.08, .2), Speed = NumberRange.new(10, 22), SpreadAngle = Vector2.new(40, 40), Acceleration = V(0, -60, 0), EmissionDirection = Enum.NormalId.Front, Size = NumberSequence.new(.09, .02), LightEmission = .8, Color = ColorSequence.new(Color3.fromRGB(255, 205, 140)) }, spot)
	local gui = make("ScreenGui", { Name = "Aim", ResetOnSpawn = false, IgnoreGuiInset = true }, a.me:WaitForChild("PlayerGui"))
	dot = make("Frame", { AnchorPoint = Vector2.new(.5, .5), Position = UDim2.fromScale(.5, .5), Size = UDim2.fromOffset(4, 4), BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, Visible = false }, gui)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, dot)
	remote.OnClientEvent:Connect(function(p, to)
		local g, R = held[p], a.systems.People.riders[p]
		if not g or not R then return end
		R.kick = g.gun.kick * 6
		bang(g)
		ray.FilterDescendantsInstances = { R.v.car, p.Character }
		impact(g.tip.Position, to)
	end)
end
function Guns.fire() -- one shot from my own gun, where the camera looks. true when it went off
	local people = api.systems.People
	local R, g = people.mine(), held[api.me]
	local now = os.clock()
	if not (R and g and R.gunAt and R.lean > .9) or now < ready then return end
	local gun, cam = g.gun, workspace.CurrentCamera.CFrame
	local from = (R.v.shown * R.gunAt * CFrame.new(gun.muzzle)).Position
	local skip = { R.v.car }
	for p in people.riders do if p.Character and people.riders[p].v == R.v then table.insert(skip, p.Character) end end
	ray.FilterDescendantsInstances = skip
	local start = cam.Position + cam.LookVector * math.max((from - cam.Position):Dot(cam.LookVector), 0)
	local seen = workspace:Raycast(start, cam.LookVector * gun.range, ray)
	local to = seen and seen.Position or start + cam.LookVector * gun.range
	local dir = ((to - from).Unit + V(math.random() - .5, math.random() - .5, math.random() - .5) * gun.spread * 2).Unit
	if R.s.window and R.v.shown:VectorToObjectSpace(dir).X * R.s.side < -.3 then return end
	ready = now + gun.gap
	shots += 1
	if shots >= gun.mag then shots, ready = 0, now + gun.reload task.delay(.25, function() g.sounds[4].TimePosition = 0 g.sounds[4]:Play() end) end
	remote:FireServer(from, dir)
	bang(g)
	impact(from, from + dir * gun.range)
	R.kick = gun.kick * 6
	api.Chase.tilt += gun.kick
	api.Chase.orbit += (math.random() - .5) * gun.kick * .6
	return true
end
local moved, where = {}, {}
function Guns.update()
	local people = api.systems.People
	if not people then return end
	table.clear(moved) table.clear(where)
	local on = workspace:GetAttribute("Guns") ~= false
	for p, R in people.riders do
		local g = held[p]
		if on and R.lean > .3 and R.gunAt and R.s.gun then
			if not g then g = build(List[1]) held[p] = g end
			local cf = R.v.shown * R.gunAt
			if p == api.me and ready - os.clock() > g.gun.gap then cf *= CFrame.Angles(-.5, 0, 0) end -- muzzle down while reloading
			for n, q in g.parts do table.insert(moved, q) table.insert(where, cf * g.at[n]) end
		end
	end
	for p, g in held do local R = people.riders[p] if not (on and R and R.lean > .3 and R.gunAt) then g.folder:Destroy() held[p] = nil end end
	if #moved > 0 then workspace:BulkMoveTo(moved, where, Enum.BulkMoveMode.FireCFrameChanged) end
	local R = people.mine()
	dot.Visible = on and R ~= nil and R.lean > .9 and held[api.me] ~= nil
	local use = api.ctx:FindFirstChild("Use")
	local press = use ~= nil and use:GetState() == true
	if press and dot.Visible and (List[1].auto or not down) then Guns.fire() end
	down = press
end
return Guns
