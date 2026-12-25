--!native
--!optimize 2
-- Draws damage: real dents in the panels of close cars, panels that flap, hang and lie in the road, broken glass and lamps, engine smoke.
-- Everything comes from the attributes the server sets (see server/systems/Damage), so every player sees the same car, late joiners too.
local AssetService, RS, Input = game:GetService("AssetService"), game:GetService("ReplicatedStorage"), game:GetService("UserInputService")
local Harm = require(RS:WaitForChild("CarKit"):WaitForChild("Harm"))
local Damage = {}
local S, api, pile
Damage.CRACK = "rbxassetid://101166136711480"
local RunStudio = game:GetService("RunService"):IsStudio()
local V, clamp = Vector3.new, math.clamp
local phone = Input.TouchEnabled and not Input.MouseEnabled
local NEAR = phone and 45 or 90 -- studs from the camera where metal is really bent
local MESHES = phone and 12 or 70 -- how many panels may be bendable at once
local AHEAD = phone and 6 or 40 -- how many of them may be loaded before anything is hit
local SLICE = phone and .001 or .0015 -- seconds of bending work a frame
local SKIP = { Steer = true, Glass = true } -- mesh names that never dent
local RANK = { Paint = 1, Chrome = 2, Trim = 3, Head = 4, Tail = 4, Under = 6, Inside = 7 } -- memory for bendable metal is short: what you see most comes first
local LAMPS = { Head = { "HeadL", "HeadR" }, Tail = { "TailL", "TailR" } } -- a lamp mesh without a part name stands for both sides
local WHITE = Color3.new(1, 1, 1)
local GRIME = Color3.new(.38, .35, .32) -- what scraped paint fades to
local cars, base, used, plain = {}, {}, 0, false
local worker, job
Damage.stats = { bent = 0, slice = 0, wait = 0 } -- longest slice in ms, for tests

local function make(class, props, parent) local o = Instance.new(class) for k, x in props do o[k] = x end o.Parent = parent return o end

local function drop(q) q.em:Destroy() if q.part then q.part:Destroy() end q.em, q.part, q.pos, q.done = nil, nil, nil, 0 used -= 1 end
-- room is short: let go of a panel that is only loaded in case it gets hit
local function spareOne()
	for _, c in cars do for n = #c.panels, 1, -1 do local q = c.panels[n] if q.em and not q.worn and not (job and job[2] == q) and not q.due then drop(q) return true end end end
	return false
end
-- loads one panel so its points can move. Slow parts are spread over frames. hit: it must bend now, so it may push out one that is only waiting
local function load(c, q, hit)
	q.due = hit or q.due -- it will be bent: keep it
	if q.busy or q.em or q.failed or plain then return end
	if used >= MESHES and not (hit and spareOne()) then return end
	q.busy = true
	used += 1
	local ok, e
	for _ = 1, hit and 8 or 1 do -- out of memory: make room and try again
		ok, e = pcall(function() return AssetService:CreateEditableMeshAsync(q.p.MeshContent) end)
		if ok and e or plain or not hit or not spareOne() then break end
		task.wait()
	end
	if not ok or not e then
		used -= 1
		q.failed, q.busy = hit, nil
		if hit and q.p.Name == "Inside" and not q.p:GetAttribute("Part") then q.lost = q.lost or q.p.Transparency q.p.Transparency = 1 end -- better no engine bay than one sticking out of the crushed nose
		if tostring(e):find("not accessible") then plain = true end
		Damage.stats.error = tostring(e):sub(1, 120)
		return
	end
	local b = base[q.id]
	if not b then
		b = { v = e:GetVertices(), n = {}, nv = {}, c = {}, cv = {} }
		b.pos = e:BatchGetValues(b.v)
		task.wait()
		for i, list in e:BatchGetVertexAttributes(Enum.MeshAttribute.Normal, b.v) do for _, id in list do table.insert(b.n, id) table.insert(b.nv, i) end end
		task.wait()
		for i, list in e:BatchGetVertexAttributes(Enum.MeshAttribute.Color, b.v) do for _, id in list do table.insert(b.c, id) table.insert(b.cv, i) end end
		b.nor = e:BatchGetValues(b.n)
		b.col = #b.c > 0 and e:BatchGetValues(b.c) or {} -- shade and dirt painted on the mesh
		task.wait()
		base[q.id] = b
	end
	local good, part = pcall(function() return AssetService:CreateMeshPartAsync(Content.fromObject(e), { CollisionFidelity = Enum.CollisionFidelity.Box }) end)
	if not good or c.gone then e:Destroy() used -= 1 q.failed, q.busy = not good, nil return end
	q.part, q.em, q.b, q.busy = part, e, b, nil
	q.scale = q.p.Size / q.p.MeshSize
end
local function fresh(q) q.pos, q.nor, q.grime, q.done = table.clone(q.b.pos), table.clone(q.b.nor), table.create(#q.b.pos, 0), 0 end

local clock = os.clock
local stop = 0
local function rest() if clock() > stop then coroutine.yield() end end
local ZERO = Vector3.zero
-- moves the points of one panel by every hit it has not had yet
local function bend(c, q)
	local b, scale = q.b, q.scale
	local rel, back = q.rel, q.rel:Inverse()
	if not q.pos then fresh(q) end
	local pos, nor, grime = q.pos, q.nor, q.grime
	local moved, any = {}, false
	for k = q.done + 1, #c.hits do
		local h = c.hits[k]
		local f, reach = Harm.field(h)
		if Harm.gap(h.p, q.box) > reach then continue end
		local p0, r2 = back * (h.p * S), reach * S
		local shift, from = {}, {}
		for i, p in pos do
			if i % 128 == 0 then rest() end
			local l = p * scale
			if (l - p0).Magnitude < r2 then
				local at = rel * l / S
				local m, g = f(at)
				if m then
					shift[i], from[i] = m, at
					pos[i] = back * ((at + m) * S) / scale
					grime[i] = math.min(1, grime[i] + g)
					moved[i], any = true, true
				end
			end
		end
		-- turn each normal with the metal: bend two tiny steps along the surface and see where they point
		local E = .012
		for j, i in b.nv do
			if j % 64 == 0 then rest() end
			local m = shift[i]
			if m then
				local n, at = rel:VectorToWorldSpace(nor[j]), from[i]
				local x = n:Cross(math.abs(n.Y) < .9 and Vector3.yAxis or Vector3.xAxis).Unit
				local y = n:Cross(x)
				local w = (x * E + (f(at + x * E) or ZERO) - m):Cross(y * E + (f(at + y * E) or ZERO) - m)
				if w.Magnitude > 1e-9 then nor[j] = back:VectorToWorldSpace(w.Unit) end
			end
		end
	end
	if any then
		local ids, out = {}, {}
		for i in moved do table.insert(ids, b.v[i]) table.insert(out, pos[i]) end
		rest()
		local nids, nout, cids, cout = {}, {}, {}, {}
		for j, i in b.nv do if moved[i] then table.insert(nids, b.n[j]) table.insert(nout, nor[j]) end end
		rest()
		for j, i in b.cv do if moved[i] then table.insert(cids, b.c[j]) local was, bare = b.col[j] or WHITE, WHITE:Lerp(GRIME, grime[i] * .8) table.insert(cout, Color3.new(was.R * bare.R, was.G * bare.G, was.B * bare.B)) end end
		rest()
		q.em:BatchSetValues(ids, out)
		q.em:BatchSetValues(nids, nout)
		if #cids > 0 then q.em:BatchSetValues(cids, cout) end
		if not q.worn then q.worn = true q.p:ApplyMesh(q.part) Damage.stats.bent += 1 end
	end
	q.done = #c.hits
end
local function work()
	local t = clock()
	stop = t + SLICE
	while clock() < stop do
		if not worker then
			job = nil
			for _, c in cars do
				if not c.near then continue end
				for _, q in c.panels do if q.em and q.done < #c.hits then job = { c, q } break end end
				if job then break end
			end
			if not job then break end
			worker = coroutine.create(bend)
		end
		local c, q = job[1], job[2]
		if c.gone or not q.em then worker = nil continue end
		local ok, e = coroutine.resume(worker, c, q)
		if not ok then q.failed = true q.done = 1e9 warn("dent: " .. tostring(e)) end
		if coroutine.status(worker) == "dead" then worker = nil else break end
	end
	local ms = (clock() - t) * 1000
	if ms > Damage.stats.slice then Damage.stats.slice = ms end
end
local function wanted(c, all) -- load what the hits reach, or everything for the car you drive
	if plain or c.loading then return end
	c.loading = true
	task.spawn(function()
		local function reached(q) for k = 1, #c.hits do local h = c.hits[k] local _, reach = Harm.field(h) if Harm.gap(h.p, q.box) <= reach then return true end end return false end
		local seen = -1
		while seen ~= #c.hits and not c.gone do -- what was hit first, and again when another hit came in meanwhile
			seen = #c.hits
			for _, q in c.panels do if c.gone then break end if not q.failed and reached(q) then q.due = true if not q.em then load(c, q, true) task.wait() end end end
		end
		for _, q in all and c.panels or {} do -- cabin and engine bay only when a hit reaches them
			if c.gone or used >= AHEAD then break end
			if q.p.Name ~= "Inside" and not q.em and not q.failed then load(c, q, false) task.wait() end
		end
		c.loading = nil
	end)
end

-- small pools: glass and paint bits that fall and lie on the road, and marks of bullets
local bits, nextBit = {}, 1
local ground = RaycastParams.new()
ground.CollisionGroup = "WheelRay"
local bitFolder
local function shatter(at, speed, count, color, size, see)
	local stuff = see > 0 and Enum.Material.Glass or Enum.Material.Metal
	for _ = 1, count do
		local b = bits[nextBit]
		if not b then b = { p = make("WedgePart", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.Glass }, bitFolder) } bits[nextBit] = b end
		nextBit = nextBit % (phone and 40 or 160) + 1
		local r = math.random
		b.p.Size = V(.03, r() * size + .05, r() * size + .05)
		b.p.Color, b.p.Transparency, b.p.Material = color, see, stuff
		b.at = at + V(r() - .5, r() - .5, r() - .5) * 1.4
		b.v = speed * (.5 + r() * .5) + V(r() - .5, r() * .8, r() - .5) * 16
		b.spin, b.t, b.turn = V(r(), r(), r()) * 14, 0, CFrame.Angles(r() * 6, r() * 6, 0)
		local hit = workspace:Raycast(b.at, V(0, -40, 0), ground)
		b.floor = hit and hit.Position.Y + .04 or b.at.Y - 6
	end
end
local function fall(dt)
	for _, b in bits do
		if not b.t then continue end
		b.t += dt
		if b.t > 14 then b.t = nil b.p.CFrame = CFrame.new(0, -500, 0) continue end
		if b.lie == b.t then continue end
		if b.v.Magnitude > 0 then
			b.v -= V(0, 100 * dt, 0)
			b.at += b.v * dt
			b.turn *= CFrame.Angles(b.spin.X * dt, b.spin.Y * dt, b.spin.Z * dt)
			if b.at.Y < b.floor then
				b.at = V(b.at.X, b.floor, b.at.Z)
				b.v = V(b.v.X * .5, -b.v.Y * .25, b.v.Z * .5)
				if b.v.Magnitude < 4 then b.v = ZERO b.turn = CFrame.Angles(0, b.spin.X, math.pi / 2) end
			end
			b.p.CFrame = CFrame.new(b.at) * b.turn
		end
	end
end
local function sound(name, at, s) local m = api.systems.Sound if m and m.play then m.play(name, at, s) end end
local spark, sparkAt, hot
local function burst(c, h)
	local at = c.v.shown and c.v.shown * (h.p * S) or c.v.root.CFrame * (h.p * S)
	if (at - workspace.CurrentCamera.CFrame.Position).Magnitude > 300 then return end
	sound("crash", at, h.s)
	if not spark then
		sparkAt = make("Attachment", {}, make("Part", { Name = "HitFx", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one * .1, CFrame = CFrame.identity }, bitFolder))
		spark = make("ParticleEmitter", { Texture = "rbxasset://textures/particles/smoke_main.dds", Rate = 0, Lifetime = NumberRange.new(.4, 1.3), Speed = NumberRange.new(2, 9), SpreadAngle = Vector2.new(180, 180), Drag = 3, Acceleration = V(0, -2, 0),
			Color = ColorSequence.new(Color3.fromRGB(120, 112, 100)), Size = NumberSequence.new(.6, 3), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, .7), NumberSequenceKeypoint.new(1, 1) }), LightInfluence = 1 }, sparkAt)
	end
	if not hot then -- burning flecks of metal: thin streaks that fall and skip
		hot = make("ParticleEmitter", { Texture = "rbxasset://textures/particles/sparkles_main.dds", Rate = 0, Lifetime = NumberRange.new(.15, .55), Speed = NumberRange.new(14, 46), SpreadAngle = Vector2.new(70, 70), Drag = 1.5, Acceleration = V(0, -70, 0), LightEmission = 1, LightInfluence = 0, Brightness = 4,
			Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = NumberSequence.new(1.6), Color = ColorSequence.new(Color3.fromRGB(255, 226, 170), Color3.fromRGB(255, 120, 30)), Size = NumberSequence.new(.16, .03), Transparency = NumberSequence.new(0, .3) }, sparkAt)
	end
	if h.s > 2 then hot:Emit(math.floor(clamp(h.s * 2.2, 5, phone and 14 or 36))) end
	sparkAt.WorldPosition = at
	spark:Emit(math.floor(clamp(h.s * .8, 1, 14)))
	if h.s > 2 then -- flakes of paint, and on a hard hit torn bits of trim with them
		local go = c.v.root.AssemblyLinearVelocity * .4
		shatter(at, go, math.floor(clamp(h.s * 1.3, 4, phone and 10 or 26)), c.v.car:GetAttribute("Paint") or c.v.look.paint or GRIME, .13, 0)
		if h.s > 6 then shatter(at, go, math.floor(clamp(h.s * .5, 3, 9)), Color3.fromRGB(28, 28, 30), .42, 0) end
	end
end

-- a stage changed: loose, off, cracked, dark
local function hide(p, on) p:SetAttribute("Gone", on or nil) p.Transparency = on and 1 or p:GetAttribute("Was") or p.Transparency end
local function stage(c, name, old, now, loud)
	local v, b = c.v, c.parts[name]
	local rule = b and b.rule or Harm.rule(v.look, name)
	if not rule then return end
	c.stage[name] = now
	local list = c.byPart[name] or {}
	if now < 4 then for _, q in list do if q.off then q.off = nil q.weld.Part0, q.weld.C0, q.p.Parent = q.on, q.c0, v.model end end end -- back on after a repair
	if rule.glass or rule.lamp then
		if #list == 0 then for _, q in c.extra[name] or {} do table.insert(list, q) end end
		local whole = true
		for _, q in list do
			for _, other in q.shares or {} do if math.abs(v.car:GetAttribute("Harm_" .. other) or 0) < 4 then whole = false end end
			local p = q.p
			if p:GetAttribute("Was") == nil then p:SetAttribute("Was", p.Transparency) end
			if rule.glass then
				if now == 4 and whole then hide(p, true) if q.crack then q.crack:Destroy() q.crack = nil end
				elseif now >= 2 and not q.crack then q.crack = make("Decal", { Texture = Damage.CRACK, Transparency = .15 }, p)
				elseif now == 0 then hide(p, false) if q.crack then q.crack:Destroy() q.crack = nil end end
			else
				if now >= 2 and whole then
					q.color = q.color or p.Color
					p.Color = now == 4 and Color3.new(.09, .09, .1) or q.color:Lerp(Color3.new(.3, .3, .3), .5)
					local sa = p:FindFirstChildOfClass("SurfaceAppearance")
					if sa then q.sa = q.sa or sa.Color sa.Color = p.Color end
				elseif now == 0 and q.color then
					p.Color = q.color
					local sa = p:FindFirstChildOfClass("SurfaceAppearance")
					if sa and q.sa then sa.Color = q.sa end
					q.color = nil
				end
			end
		end
		if loud and now == 4 and b then
			local at = v.shown and v.shown * (b.c * S) or v.root.CFrame * (b.c * S)
			sound("glass", at, rule.lamp and 3 or 7)
			shatter(at, v.root.AssemblyLinearVelocity * .6, rule.lamp and 8 or 26, Color3.fromRGB(190, 205, 205), .16, .45)
		end
		return
	end
	if now >= 2 or old and old >= 2 then -- a pane set in a bonnet or roof breaks as soon as the panel folds
		for _, p in v.glass do
			if p:GetAttribute("Part") ~= name then continue end
			if p:GetAttribute("Was") == nil then p:SetAttribute("Was", p.Transparency) end
			if loud and now >= 2 and p.Transparency < 1 then shatter(p.Position, v.root.AssemblyLinearVelocity * .6, 26, Color3.fromRGB(190, 205, 205), .2, .45) sound("glass", p.Position, 7) end
			hide(p, now >= 2)
		end
	end
	if now == 4 and rule.heavy then
		c.hang[name] = nil
		for _, q in list do q.off = true if q.p.Parent ~= pile then q.p.Parent = nil end end
	elseif now >= 2 and #list > 0 and b then
		local h = c.hang[name] or { a = 0, w = 0 }
		c.hang[name] = h
		local move = v.look.moving and v.look.moving[name]
		local side = rule.by == "part" and Harm.sideOf(name) or 1
		h.free = now == 3
		h.pop = math.rad(rule.pop or 0)
		if rule.by == "hit" then side = v.car:GetAttribute("Harm_" .. name) == -3 and -1 or 1 end
		if move and move.pivot and move.axis then
			h.pivot, h.axis = v.offset * (move.pivot * v.k), v.offset:VectorToWorldSpace(move.axis.Unit) * math.sign((move.open or 1) + .001)
		elseif rule.hinge then
			local e = rule.hinge
			h.pivot, h.axis = (b.c + b.h * V(rule.by == "hit" and e.X * side or e.X, e.Y, e.Z)) * S, rule.axis * side
		else c.hang[name] = nil return end
		h.low, h.high = math.rad(rule.swing and rule.swing[1] or 0), math.rad(rule.swing and rule.swing[2] or 0)
		if rule.ground then h.high = math.min(h.high, math.asin(clamp((v.spec.cg + b.c.Y - b.h.Y - .03) / (b.h.X * 2), .02, .9))) end
		h.arm = b.c * S - h.pivot
		h.wind = rule.wind or .5
		h.list = {}
		for _, q in list do table.insert(h.list, q) end
		for n, d in v.look.moving or {} do if d.on == name then for _, q in c.byPart[n] or {} do table.insert(h.list, q) end end end
		if #h.list == 0 then c.hang[name] = nil end
	elseif now < 2 then
		if c.hang[name] then for _, q in c.hang[name].list do q.weld.C0 = q.c0 end c.hang[name] = nil end
	end
end
local function swing(c, dt)
	local v = c.v
	local root = v.root
	local cf = v.shown or root.CFrame
	local vel = root.AssemblyLinearVelocity
	local push = c.vel and (vel - c.vel) / dt or ZERO
	c.vel = vel
	c.push = (c.push or ZERO):Lerp(push.Magnitude > 500 and push.Unit * 500 or push, .3)
	local g = cf:VectorToObjectSpace(V(0, -35, 0) - c.push)
	local air = cf:VectorToObjectSpace(-vel)
	for name, h in c.hang do
		local rot = CFrame.fromAxisAngle(h.axis, h.a)
		if h.free then
			local r = rot * h.arm
			local n = h.axis:Cross(r).Unit
			local gust = 1 + .5 * math.noise(clock() * 5, h.arm.X, h.arm.Z)
			local pull = g:Dot(n) + n:Dot(air) * air.Magnitude * .022 * h.wind * gust + air.Magnitude * .12 * h.wind * math.noise(clock() * 9, h.arm.Z)
			h.w = (h.w + pull / r.Magnitude * 1.4 * dt) * math.exp(-1.6 * dt)
			h.a += h.w * dt
			local low = h.low
			if h.a < low then h.a = low h.w = math.abs(h.w) > .4 and -h.w * .35 or 0 elseif h.a > h.high then h.a = h.high h.w *= -.3 end
		else h.a = h.pop end
		if h.a ~= h.shown then
			h.shown = h.a
			local move = CFrame.new(h.pivot) * CFrame.fromAxisAngle(h.axis, h.a) * CFrame.new(-h.pivot)
			for _, q in h.list do if not q.off then q.weld.C0 = q.hub:Inverse() * move * q.rel end end
		end
	end
end

local function listed(car, name) -- all hits as one string
	local o = {}
	while true do local t = car:GetAttribute(name .. #o + 1) if not t then break end table.insert(o, t) end
	return table.concat(o, ";")
end
local function reread(c, loud)
	local text = listed(c.v.car, "Dents")
	if text == c.text then return end
	local grown = c.text ~= "" and text:sub(1, #c.text) == c.text or c.text == ""
	local list = {}
	if text ~= "" then for _, t in text:split(";") do table.insert(list, Harm.unpack(t)) end end
	local before = #c.hits
	c.text, c.hits = text, list
	if not grown then -- repaired, or an old dent was dropped: start again from the smooth panel
		for _, q in c.panels do
			if q.lost then q.p.Transparency, q.lost, q.failed = q.lost, nil, nil end
			if q.em and q.pos then
				if worker and job[2] == q then worker = nil end
				fresh(q)
				q.em:BatchSetValues(q.b.v, q.pos) q.em:BatchSetValues(q.b.n, q.nor)
				if #q.b.c > 0 then q.em:BatchSetValues(q.b.c, q.b.col) end
			end
		end
	elseif loud then for k = before + 1, #list do burst(c, list[k]) end end
	wanted(c)
end
local function holes(c)
	local text = listed(c.v.car, "Holes")
	for _, p in c.holes do p:Destroy() end
	c.holes = {}
	if text == "" then return end
	for _, t in text:split(";") do
		local h = Harm.unpack(t)
		local p = make("Part", { Shape = Enum.PartType.Cylinder, Size = V(.03, .1, .1), Color = Color3.new(.03, .03, .03), Material = Enum.Material.SmoothPlastic, CanCollide = false, CanQuery = false, CanTouch = false, Massless = true, CastShadow = false }, bitFolder)
		make("Weld", { Part0 = c.v.body, Part1 = p, C0 = c.v.offset:Inverse() * CFrame.lookAlong(h.p * S, h.d) * CFrame.Angles(0, math.pi / 2, 0) }, p)
		table.insert(c.holes, p)
	end
end
local function smoke(c)
	local x = c.v.car:GetAttribute("Smoke") or 0
	local b = c.parts.Engine
	if x > 0 and not c.smoke and b then
		c.smoke = make("ParticleEmitter", { Texture = "rbxasset://textures/particles/smoke_main.dds", Lifetime = NumberRange.new(1.4, 3), Speed = NumberRange.new(2, 5), SpreadAngle = Vector2.new(22, 22), Acceleration = V(1, 5, 0), Drag = .8, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-30, 30), LightInfluence = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 8) }) }, make("Attachment", { CFrame = c.v.offset:Inverse() * CFrame.new((b.c + V(0, b.h.Y, 0)) * S) }, c.v.body))
	end
	if c.smoke then
		c.smoke.Rate = x * (phone and 9 or 20)
		c.smoke.Color = ColorSequence.new(Color3.new(.6, .6, .6):Lerp(Color3.new(.1, .1, .1), x))
		c.smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(.1, .82 - .35 * x), NumberSequenceKeypoint.new(1, 1) })
	end
end

function Damage.add(v)
	local bodies = RS:WaitForChild("CarBodies")
	local parts, all = Harm.boxes(bodies:WaitForChild(v.look.body), v.look, v.spec)
	local c = { v = v, parts = parts, all = all, panels = {}, byPart = {}, extra = {}, hits = {}, text = "", stage = {}, hang = {}, holes = {}, links = {} }
	for _, p in v.model:GetChildren() do
		local weld = p:IsA("MeshPart") and not p.Name:find("^Wheel_") and p:FindFirstChildOfClass("Weld")
		if not weld then continue end
		local name = p:GetAttribute("Part")
		local move = name and v.moving[name] and v.look.moving[name]
		local hub = move and v.offset * CFrame.new(move.pivot * v.k) or v.offset
		local rel = hub * weld.C0
		local s = p.Size / 2
		local h = ((rel.XVector * s.X):Abs() + (rel.YVector * s.Y):Abs() + (rel.ZVector * s.Z):Abs()) / S
		local q = { p = p, id = p.MeshId, weld = weld, on = weld.Part0, c0 = weld.C0, hub = hub, rel = rel, box = { c = rel.Position / S, h = h }, done = 0 }
		if name then c.byPart[name] = c.byPart[name] or {} table.insert(c.byPart[name], q)
		else
			q.shares = LAMPS[p.Name]
			if p.Name == "Glass" then -- unnamed glass stands for whatever glass is inside its box
				q.shares = {}
				for n, b in parts do if b.rule.glass and not b.mesh and Harm.gap(b.c, q.box) < .6 then table.insert(q.shares, n) end end
			end
			for _, n in q.shares or {} do c.extra[n] = c.extra[n] or {} table.insert(c.extra[n], q) end
		end
		if not SKIP[p.Name] then table.insert(c.panels, q) end
	end
	table.sort(c.panels, function(a, b) -- whole body before single parts, big before small
		local x, y = RANK[a.p.Name] or 5, RANK[b.p.Name] or 5
		if x ~= y then return x < y end
		return a.p.Size.Magnitude > b.p.Size.Magnitude
	end)
	cars[v] = c
	local car = v.car
	for name in parts do
		local function read(loud)
			local now, old = math.abs(car:GetAttribute("Harm_" .. name) or 0), c.stage[name] or 0
			if now ~= old then stage(c, name, old, now, loud) end
		end
		read(false)
		table.insert(c.links, car:GetAttributeChangedSignal("Harm_" .. name):Connect(function() read(true) end))
	end
	reread(c, false) holes(c) smoke(c)
	table.insert(c.links, car:GetAttributeChangedSignal("Dents"):Connect(function() task.defer(reread, c, true) end))
	table.insert(c.links, car:GetAttributeChangedSignal("Holes"):Connect(function() task.defer(holes, c) end))
	table.insert(c.links, car:GetAttributeChangedSignal("Smoke"):Connect(function() smoke(c) end))
end
local function free(c) for _, q in c.panels do if q.em then q.em:Destroy() q.em = nil used -= 1 end end end
function Damage.remove(v)
	local c = cars[v]
	if not c then return end
	c.gone = true
	for _, l in c.links do l:Disconnect() end
	for _, p in c.holes do p:Destroy() end
	for _, q in c.panels do if q.p.Parent == nil then q.p:Destroy() end end
	free(c)
	cars[v] = nil
end
function Damage.enter(v) if cars[v] then wanted(cars[v], true) end end

-- a piece lies in the road: give it the car's own bent panel
local function dress(piece)
	local of = piece:WaitForChild("Of", 5)
	local car = of and of.Value
	local c
	for _ = 1, 50 do for _, q in cars do if q.v.car == car then c = q end end if c or not piece.Parent then break end task.wait(.1) end
	local b = c and c.parts[piece.Name]
	if not b then return end
	local names = { piece.Name }
	for n, d in c.v.look.moving or {} do if d.on == piece.Name then table.insert(names, n) end end
	local mine = {}
	for _, n in names do for _, q in c.byPart[n] or {} do
		q.off = true
		q.weld.Part0, q.weld.C0 = piece, CFrame.new(-b.c * S) * q.rel
		q.p.DoubleSided = true
		q.p.Parent = pile
		table.insert(mine, q)
	end end
	piece.Destroying:Connect(function() for _, q in mine do if q.off then q.p.Parent = nil end end end)
end
function Damage.start(a)
	api, S = a, a.Config.S
	if RunStudio then make("BindableFunction", { Name = "DamageStats" }, RS).OnInvoke = function(clear) local s = Damage.stats if clear then s.slice = 0 end return ("bent panels %d, bendable %d, longest slice %.1f ms, plain %s %s"):format(s.bent, used, s.slice, tostring(plain), s.error or "") end end -- for tools/play.py
	bitFolder = make("Folder", { Name = "DamageBits" }, workspace)
	pile = make("Folder", { Name = "LoosePanels" }, workspace)
	local loose = workspace:WaitForChild("LooseParts", 20)
	if not loose then return end
	loose.ChildAdded:Connect(function(p) task.spawn(dress, p) end)
	for _, p in loose:GetChildren() do task.spawn(dress, p) end
end
function Damage.update(dt)
	local eye = workspace.CurrentCamera.CFrame.Position
	for v, c in cars do
		local far = (v.root.Position - eye).Magnitude
		local near = far < NEAR
		if near and not c.near and #c.hits > 0 then c.near = true wanted(c) end
		c.near = near
		if far < 260 and next(c.hang) then swing(c, dt) end
	end
	work()
	fall(dt)
end
return Damage
