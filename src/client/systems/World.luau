-- Draws breaking things: hides the whole one, throws its prepared pieces, dust and sound. Every screen gets the same hit from the server; your own hits show at once.
-- Pieces are moved here by a small body solver, not by Roblox physics, so they can never disturb the predicted car and cost nothing once they lie still.
local RS = game:GetService("ReplicatedStorage")
local Kit = RS:WaitForChild("CarKit")
local B, Smash = require(Kit:WaitForChild("Breakables")), require(Kit:WaitForChild("Smash"))
local S = require(Kit.Config).S
local World = {}
local api, store, templates
local bodies, pools, broken, leaning = {}, {}, {}, {}
local G = 9.81 * S
local ray = RaycastParams.new()
ray.CollisionGroup = "WheelRay"

-- effects ------------------------------------------------------------
local NS, K, NR = NumberSequence.new, NumberSequenceKeypoint.new, NumberRange.new
local puffs, turn = {}, 0
local function dust(at, name, power)
	local d = B.dust[name]
	if not d then return end
	turn = turn % 8 + 1
	local p = puffs[turn]
	if not p then
		local a = Instance.new("Attachment")
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Enabled, e.Drag, e.LightInfluence = "rbxasset://textures/particles/smoke_main.dds", false, 2.5, 1
		e.Lifetime, e.Rotation, e.RotSpeed, e.SpreadAngle, e.Acceleration = NR(.6, 1.7), NR(0, 360), NR(-30, 30), Vector2.new(180, 180), Vector3.new(0, -1, 0)
		e.Parent, a.Parent = a, store.Holder
		p = { a, e }
		puffs[turn] = p
	end
	p[1].WorldPosition = at
	local e = p[2]
	e.Color, e.Size, e.Transparency, e.Speed = ColorSequence.new(d[1]), NS({ K(0, d[2] * .2), K(1, d[2]) }), NS({ K(0, d[3]), K(1, 1) }), NR(1, 4 + 8 * power)
	e:Emit(math.floor(4 + 12 * power))
end
local voices = {}
local function sound(at, name, power)
	local s = B.sounds[name]
	if not s or (at - workspace.CurrentCamera.CFrame.Position).Magnitude > 350 then return end
	local id = s[1][math.random(#s[1])]
	local v = voices[id]
	if not v then
		local a, e, p, w = Instance.new("Attachment"), Instance.new("AudioEmitter"), Instance.new("AudioPlayer"), Instance.new("Wire")
		p.Asset = "rbxassetid://" .. id
		w.SourceInstance, w.TargetInstance = p, e
		e.Parent, p.Parent, w.Parent = a, a, a
		a.Parent = store.Holder
		v = { a, p }
		voices[id] = v
	end
	v[1].WorldPosition = at
	v[2].Volume, v[2].PlaybackSpeed, v[2].TimePosition = s[2] * math.clamp(.35 + power, .2, 1.2), s[3] * (.92 + math.random() * .16), 0
	v[2]:Play()
end

-- loose pieces -------------------------------------------------------
local function release(b)
	b.p.Parent = nil
	local pool = pools[b.from] or {}
	pools[b.from] = pool
	table.insert(pool, b.p)
end
local function drop(test) for n = #bodies, 1, -1 do if test(bodies[n]) then release(bodies[n]) table.remove(bodies, n) end end end
local function throw(from, cf, v, w, rec)
	if #bodies >= B.pieces then release(table.remove(bodies, 1)) end
	local pool = pools[from]
	local p = pool and table.remove(pool) or from:Clone()
	p.CanCollide, p.CanQuery, p.CFrame = false, false, cf
	p:RemoveTag("Breakable")
	p.Parent = store
	local h = p.Size / 2
	table.insert(bodies, { p = p, from = from, pos = cf.Position, rot = cf.Rotation, v = v, w = w, h = h, i = Vector3.new(h.Y ^ 2 + h.Z ^ 2, h.X ^ 2 + h.Z ^ 2, h.X ^ 2 + h.Y ^ 2) / 3 + Vector3.one * .02, rec = rec, calm = 0, look = 0, age = 0, kick = .4 })
end
local function push(b, r, n, j) b.v += n * j b.w += b.rot:VectorToWorldSpace(b.rot:VectorToObjectSpace(r:Cross(n * j)) / b.i) end
local function give(b, r, n) local c = b.rot:VectorToWorldSpace(b.rot:VectorToObjectSpace(r:Cross(n)) / b.i):Cross(r) return 1 + c:Dot(n) end
local function step(b, dt)
	b.age += dt
	b.kick -= dt
	b.v -= Vector3.yAxis * (G * dt)
	b.look -= dt
	if b.look <= 0 then
		b.look = .07
		local hit = workspace:Raycast(b.pos + Vector3.yAxis * 2, Vector3.yAxis * -60, ray)
		b.n, b.at = hit and hit.Normal or Vector3.yAxis, hit and hit.Position or Vector3.new(0, -50, 0)
		if b.v.Magnitude > 12 then
			local wall = workspace:Raycast(b.pos, b.v * .09, ray)
			if wall and wall.Normal.Y < .5 then b.v -= wall.Normal * (b.v:Dot(wall.Normal) * 1.25) b.w *= .6 end
		end
	end
	b.pos += b.v * dt
	local spin = b.w.Magnitude
	if spin > 16 then b.w *= 16 / spin spin = 16 end
	if spin > .01 then b.rot = (CFrame.fromAxisAngle(b.w / spin, spin * dt) * b.rot):Orthonormalize() end
	local sum, count, deep = Vector3.zero, 0, 0
	local n = b.n
	if (b.pos - b.at):Dot(n) < b.h.Magnitude then
		for x = -1, 1, 2 do for y = -1, 1, 2 do for z = -1, 1, 2 do
			local r = b.rot:VectorToWorldSpace(b.h * Vector3.new(x, y, z))
			local d = (b.pos + r - b.at):Dot(n)
			if d < .02 then sum += r count += 1 deep = math.max(deep, -d) end
		end end end
	end
	if count > 0 then
		local r = sum / count
		local c = b.v + b.w:Cross(r)
		local vn = c:Dot(n)
		if vn < 0 then
			local j = -vn * (vn < -5 and 1.28 or 1) / give(b, r, n)
			push(b, r, n, j)
			local t = c - n * vn
			if t.Magnitude > .01 then local u = t.Unit push(b, r, -u, math.min(t.Magnitude / give(b, r, u), j * .55)) end
		end
		b.pos += n * deep * .7
		b.w *= math.exp(-3 * dt)
		b.v *= math.exp(-.8 * dt)
	end
	b.calm = count > 0 and b.v.Magnitude < 1.6 and b.w.Magnitude < .8 and b.calm + dt or 0
	if b.calm > .35 or b.age > 9 then b.still = true end
end
-- a moving car shoves loose pieces that are tall enough to meet its bumper
local function shove(b, v)
	local u = v.root.AssemblyLinearVelocity
	if u.Magnitude < 4 then return end
	local d = v.shown:PointToObjectSpace(b.pos)
	if math.abs(d.X) > 3.4 or math.abs(d.Z) > 8 or d.Y > 4 or b.kick > 0 then return end
	local up = b.rot:VectorToObjectSpace(Vector3.yAxis)
	if math.abs(up.X) * b.h.X + math.abs(up.Y) * b.h.Y + math.abs(up.Z) * b.h.Z < .5 then return end
	b.kick, b.still, b.calm, b.age = .3, nil, 0, 0
	b.v = u * 1.1 + v.shown.RightVector * (d.X * 1.6) + Vector3.yAxis * 3
	b.w = Vector3.new(u.Z, 0, -u.X) * .12
end

-- whole things -------------------------------------------------------
local function parts(rec) local l = rec.inst:GetDescendants() table.insert(l, rec.inst) return l end
local function show(rec, on) for _, p in parts(rec) do if p:IsA("BasePart") then p.LocalTransparencyModifier = on and 0 or 1 elseif p:IsA("Light") then p.Enabled = on end end end
local function kitOf(rec) return templates and templates:FindFirstChild(rec.row.model or rec.kind or "") end
local function foot(rec) return rec.inst:IsA("Model") and rec.cf * CFrame.new(0, -rec.size.Y / 2, 0) or rec.cf * CFrame.new(0, -rec.size.Y / 2, 0) end
local function stump(rec) -- what stays in the ground
	local k = kitOf(rec)
	if not k then return end
	local base = foot(rec)
	for _, t in k:GetChildren() do
		if t.Name:sub(-1) == "s" then
			local p = t:Clone()
			p.CFrame = base * CFrame.new(-k.Whole.Position.X, 0, -k.Whole.Position.Z) * t.CFrame
			p.Parent = store
			table.insert(rec.left, p)
		end
	end
end
local function restore(rec)
	broken[rec.id] = nil
	if rec.left then for _, p in rec.left do p:Destroy() end rec.left = nil end
	if leaning[rec] then leaning[rec] = nil if rec.inst.Parent then rec.inst:PivotTo(rec.home) end end
	drop(function(b) return b.rec == rec end)
	show(rec, true)
end
local function lean(rec, v, now)
	rec.home = rec.home or rec.inst:GetPivot()
	local flat = Vector3.new(v.X, 0, v.Z)
	leaning[rec] = { axis = Vector3.yAxis:Cross(flat.Magnitude > .1 and flat.Unit or Vector3.xAxis), to = math.rad(math.clamp(12 + flat.Magnitude * 1.6, 15, 62)), t = now and 9 or 0, base = foot(rec).Position }
end
local function smash(rec, v, at, bend, seed, mine)
	if broken[rec.id] then broken[rec.id].sure = broken[rec.id].sure or not mine return end
	broken[rec.id] = { at = os.clock(), sure = not mine }
	rec.left = {}
	local power = math.clamp(v.Magnitude / 90, .1, 1)
	sound(at, rec.row.sound, power)
	if (at - workspace.CurrentCamera.CFrame.Position).Magnitude > 600 then show(rec, false) stump(rec) return end
	if rec.row.dust then dust(rec.cf.Position:Lerp(at, .5), rec.row.dust, power) end
	if bend then lean(rec, v) return end
	show(rec, false)
	stump(rec)
	local rng = Random.new(rec.id * 97)
	local k, base = kitOf(rec), foot(rec)
	local function fly(t, cf)
		local r = at - cf.Position
		local far = r.Magnitude / S
		local half = t.Size.Magnitude / 2
		if r.Magnitude > half then r = r.Unit * half end
		local round = half * half / 3 + .1 -- hit away from its middle, a piece turns more and flies less
		local share = math.exp(-far * .45) * 1.12 / (1 + r:Dot(r) / round * .5)
		local out = cf.Position - at
		local spin = r:Cross(v) / (round * 3) * (.8 + rng:NextNumber() * .5)
		throw(t, cf, v * share + Vector3.new(out.X, math.abs(out.Y), out.Z) * (.5 + 1.2 * power) * rng:NextNumber(.6, 1.4) + Vector3.yAxis * rng:NextNumber(3, 6 + 10 * power), spin + rng:NextUnitVector() * (1 + 3 * power), rec)
	end
	if k then
		local shift = base * CFrame.new(-k.Whole.Position.X, 0, -k.Whole.Position.Z)
		for _, t in k:GetChildren() do if t.Name ~= "Whole" and t.Name:sub(-1) ~= "s" then fly(t, shift * t.CFrame) end end
	elseif rec.inst:IsA("BasePart") then fly(rec.inst, rec.cf) end
	local c = rec.row.chips
	local set = c and templates and templates:FindFirstChild(c[1])
	if set then local l = set:GetChildren() for _ = 1, c[2] do
		local from = at + rng:NextUnitVector() * .8
		throw(l[rng:NextInteger(1, #l)], CFrame.new(from) * CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0), v * rng:NextNumber(.4, 1) + (rng:NextUnitVector() + Vector3.yAxis) * (5 + 14 * power), rng:NextUnitVector() * 12, rec)
	end end
end
local function already(rec) -- broken before I came, or before it streamed in
	if not rec.inst:GetAttribute("Down") or broken[rec.id] then return end
	broken[rec.id] = { at = os.clock(), sure = true }
	rec.left = {}
	local l = rec.inst:GetAttribute("Lean")
	if l then lean(rec, l, true) else show(rec, false) stump(rec) end
end

function World.start(a)
	api = a
	store = Instance.new("Folder")
	store.Name = "WorldPieces"
	local h = Instance.new("Part")
	h.Name, h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Transparency, h.Size, h.CFrame, h.Parent = "Holder", true, false, false, false, 1, Vector3.one * .1, CFrame.identity, store
	store.Parent = workspace
	task.spawn(function() templates = RS:WaitForChild("Breakables", 30)
		local list = { templates } -- load pieces and sounds now, or the first crash stops the picture
		for _, q in B.sounds do for _, id in q[1] do local a = Instance.new("Sound") a.SoundId = "rbxassetid://" .. id table.insert(list, a) end end
		game:GetService("ContentProvider"):PreloadAsync(list)
	end)
	table.insert(Smash.added, function(rec)
		if rec.row.heavy then return end
		rec.watch = rec.inst:GetAttributeChangedSignal("Down"):Connect(function()
			if rec.inst:GetAttribute("Down") then task.delay(.6, already, rec) elseif broken[rec.id] then restore(rec) end
		end)
		if rec.row.light then
			local hour = game.Lighting.ClockTime
			if hour < 6.5 or hour > 18 then
				local l = Instance.new("PointLight")
				l.Brightness, l.Range, l.Color, l.Parent = rec.row.light, 45, Color3.fromRGB(255, 214, 160), rec.inst
			end
		end
		already(rec)
	end)
	table.insert(Smash.removed, function(rec) if rec.watch then rec.watch:Disconnect() end if broken[rec.id] then restore(rec) end end)
	Smash.start()
	task.spawn(function()
		RS:WaitForChild("Smash").OnClientEvent:Connect(function(id, v, at, how, seed)
			if how == "body" then sound(at, "body", math.clamp(v.Magnitude / 80, .2, 1)) return end
			local rec = Smash.byId[id]
			if not rec then return end
			if how == "chip" then sound(at, rec.row.sound, .1) dust(at, rec.row.dust or "dirt", .1) return end
			smash(rec, v, at, how, seed)
		end)
	end)
end
local mine, now = {}, {}
local moving, frames = {}, {}
function World.update(dt, v)
	if v then
		Smash.hits(v.root, now)
		for id in now do
			local rec = not mine[id] and Smash.byId[id]
			if rec and not rec.inst:GetAttribute("Down") then
				local u = v.root.AssemblyLinearVelocity
				local speed, bend = Smash.before(rec.row, v.spec.mass, u.Magnitude / S)
				smash(rec, (u.Magnitude > 1 and u.Unit or v.root.CFrame.LookVector) * speed * S, rec.cf.Position:Lerp(v.root.Position, .25), bend, 0, true)
			end
		end
		table.clear(mine)
		for id in now do mine[id] = true end
	end
	local t = os.clock()
	for id, d in broken do -- I thought I hit it, the server did not agree
		if not d.sure and t - d.at > 1.5 then
			local rec = Smash.byId[id]
			if rec and not rec.inst:GetAttribute("Down") then restore(rec) else d.sure = true end
		end
	end
	for rec, l in leaning do
		if l.t < 3 or l.t == 9 then
			l.t = l.t == 9 and 4 or l.t + dt
			local a = l.to * (l.t > 3 and 1 or 1 - math.exp(-6 * l.t) * math.cos(17 * l.t))
			rec.inst:PivotTo(CFrame.new(l.base) * CFrame.fromAxisAngle(l.axis, a) * CFrame.new(-l.base) * rec.home)
		end
	end
	if #bodies == 0 then return end
	table.clear(moving) table.clear(frames)
	local n = math.clamp(math.ceil(dt * 90), 1, 4)
	for _, b in bodies do
		for _, c in api.Visual.cars do if c.shown then shove(b, c) end end
		if not b.still then
			for _ = 1, n do step(b, dt / n) end
			table.insert(moving, b.p) table.insert(frames, b.rot + b.pos)
		end
	end
	if #moving > 0 then workspace:BulkMoveTo(moving, frames, Enum.BulkMoveMode.FireCFrameChanged) end
end
return World
