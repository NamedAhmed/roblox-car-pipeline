-- Customisation, client side: dresses each drawn car from its attributes (Paint, Mod_*). What there is to wear is in kit/ModList.
local RS = game:GetService("ReplicatedStorage")
local Kit = RS:WaitForChild("CarKit")
local List, Slots = require(Kit:WaitForChild("ModList")), require(Kit:WaitForChild("ModSlots"))
local Mods = { List = List }
local V, rad = Vector3.new, math.rad
local FAR = 170 -- studs: past this only the big pieces are drawn
local DRAWN = 1.064 -- radius the wheels in CarMods were drawn at, 1 stud wide
local api, store
local cars = {} -- v -> what this file remembers about it

function Mods.read(car)
	local t = {}
	for _, r in List.rows do t[r.key] = car:GetAttribute(r.name) end
	return t
end

-- No measured spots for a body: feel its shape with rays. Once per body.
local felt = {}
local function feel(look)
	if felt[look.body] then return felt[look.body] end
	local up = V(0, 3000, 0)
	local m = Instance.new("Model")
	for _, p in RS.CarBodies[look.body]:GetChildren() do
		if p:IsA("BasePart") and (p.Name == "Paint" or p.Name == "Trim" or p.Name == "Chrome") then
			local c = p:Clone()
			c:ClearAllChildren()
			c.Anchored, c.CanQuery, c.CanCollide, c.CFrame = true, true, false, c.CFrame + up
			c.Parent = m
		end
	end
	m.Parent = workspace
	local size, ray = m:GetExtentsSize(), RaycastParams.new()
	ray.FilterType, ray.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { m }
	local mid = m:GetBoundingBox().Position - up
	local function cast(from, dir) local h = workspace:Raycast(from + up, dir, ray) return h and h.Position - up end
	local tall, front, back = mid.Y + size.Y / 2, mid.Z - size.Z / 2, mid.Z + size.Z / 2
	local function top(x, z) local h = cast(V(x, tall + 3, z), V(0, -tall - 3, 0)) return h and h.Y or 0 end
	local function low(x, z) local h = cast(V(x, -1, z), V(0, tall, 0)) return h and h.Y or tall * .25 end
	local function nose(x, y) local h = cast(V(x, y, front - 3), V(0, 0, size.Z / 2)) return h and h.Z or front end
	local function flank(y, z) local h = cast(V(size.X, y, z), V(-size.X, 0, 0)) return h and h.X or size.X / 2 - .3 end
	local a, b -- the roof from front to back
	for z = front, back, .1 do if top(.05, z) > tall - .3 then a = a or z b = z end end
	a, b = a or mid.Z - 1, b or mid.Z + 2
	local s = {}
	local z = back - .95
	while z > back - 2.2 and top(.05, back - .4) < 1 do z -= .1 end
	if top(.05, z - .8) - top(.05, z) > .6 or top(.05, z) > tall - .9 then z = b - .3 end -- hatchback or van: up on the end of the roof
	for _, p in m:GetChildren() do -- a flat boot lid beats every guess: the spoiler goes on its back edge
		if p:GetAttribute("Part") == "Boot" and p.Name == "Paint" and p.Size.Y < 1.35 then z = p.Position.Z + p.Size.Z / 2 - .5 end
	end
	local y0, y1 = top(1.3, z - .4), top(1.3, z + .4)
	s.Spoiler = { at = V(0, (y0 + y1) / 2, z), width = math.min(5.1, flank(math.max(y1 - .3, 1), z) * 1.85), pitch = math.clamp(math.deg(math.atan2(y1 - y0, .8)), -14, 14) }
	local fz = nose(.05, tall * .3)
	local ly = math.min(low(.05, fz + .35), low(1, fz + .35), low(1.8, fz + .5))
	s.Lip = { at = V(0, ly, math.min(nose(.05, ly + .06), nose(.8, ly + .06))), width = math.min(4.9, size.X * .85) }
	local sy = low(2.3, 0)
	local gap = look.front - look.rear - look.r * 2
	s.Skirts = { at = V(math.max(flank(sy + .04, 0), flank(sy + .2, 0)), sy, -(look.front + look.rear) / 2), length = gap * .88, tall = .45 }
	-- the rest: rear end, bonnet, roof
	local wide = math.min(size.X, 7)
	local function tail(x, y) local h = cast(V(x, y, back + 3), V(0, 0, -size.Z / 2)) return h and h.Z or back end
	local by = low(.05, back - .5)
	s.Diffuser = { at = V(0, by + .05, tail(.05, by + .15) - .25), width = wide * .5 }
	s.Tips = { at = V(wide * .27, by + .1, math.max(tail(wide * .27, by + .3), tail(.05, by + .3)) - .1) }
	local bz = -look.front - .1
	local b0, b1 = top(.05, bz - .5), top(.05, bz + .5)
	if tall - b1 > .7 and math.abs(b1 - b0) < .5 then s.Scoop = { at = V(0, (b0 + b1) / 2, bz), pitch = math.deg(math.atan2(b1 - b0, 1)) } end -- no bonnet, no scoop
	local rz = (a + b) / 2
	if b - a > 1 then
		s.Rack = { at = V(0, top(.05, rz) - .03, rz), width = wide * .5, length = math.clamp(b - a, 1.6, 3.4) }
		s.Lamps = { at = V(0, top(.05, a + .3) - .02, a + .3), width = wide * .42 }
	end
	s.Bull = { at = V(0, tall * .3, nose(.05, tall * .3)), width = math.min(3.9, wide * .6) }
	s.Hook = { at = V(wide * .2, tall * .22, nose(wide * .2, tall * .22)) }
	s.Plate = { at = V(0, tall * .42, tail(.05, tall * .42) + .03) }
	m:Destroy()
	felt[look.body] = s
	return s
end
local function spot(v, name)
	local own, known = v.look.slots, Slots[v.look.body]
	return own and own[name] or known and known[name] or feel(v.look)[name]
end

Mods.spot = spot
-- can this car show this row at all?
function Mods.has(v, row)
	store = store or RS:FindFirstChild("CarMods")
	if row.slot then return store ~= nil and store:FindFirstChild(row.choices[2].part) ~= nil and spot(v, row.slot) ~= nil end
	if row.wheel then return store ~= nil end
	if row.key == "Nitrous" then return v.spec.boost ~= nil end
	if row.tab == "Stripes" then local s = RS:FindFirstChild("CarSkins") s = s and s:FindFirstChild(v.look.body) return s ~= nil and s:FindFirstChild("Twin1") ~= nil end
	if row.tab == "Cabin" then return api.systems.Cockpit ~= nil and api.systems.Cockpit.fits(v) end
	if v.look.sound and v.look.sound.electric and (row.tab == "Exhaust" and row.key ~= "Horn" or row.key == "Turbo") then return false end
	return true
end

-- one mesh of a part, tied to `hub`, whose home in the car's own space is `home`
local function hang(m, mesh, hub, home, at, scale, small)
	local p = mesh:Clone()
	local mat = List.materials[mesh.Name] or List.materials.Paint
	p.Size = mesh.Size * scale
	p.Anchored, p.Massless, p.CanCollide, p.CanQuery, p.CanTouch = false, true, false, false, false
	local own = mat.surface and game:GetService("MaterialService"):FindFirstChild("CarSurfaces")
	own = own and own:FindFirstChild("Car_" .. mat.surface)
	if own then p.Material, p.MaterialVariant = own.BaseMaterial, own.Name elseif mat.material then p.Material = mat.material end
	p.Reflectance = mat.shine or 0
	p.CastShadow = mat.far == true
	local w = Instance.new("Weld")
	w.Part0, w.Part1, w.C0, w.Parent = hub, p, home:Inverse() * at * CFrame.new(mesh:GetAttribute("At") * scale), p
	p.CFrame = hub.CFrame * w.C0
	table.insert(m.made, p)
	if small and not mat.far then table.insert(m.small, p) end
	if m.hidden and not mat.far then p.Transparency = 1 end
	return p
end
local function fix(v, m, part, name, where, turned)
	local folder, rule = store:FindFirstChild(part), List.slots[name]
	if not folder or not where then return end
	local hub = v.moving[rule.on] or nil
	local k, s, r = v.k, Vector3.one, rule.ref
	if rule.even then s *= (where.width or r.width) / r.width
	else s = V(r.width and where.width and where.width / r.width or 1, r.tall and where.tall and where.tall / r.tall or 1, r.length and where.length and where.length / r.length or 1) end
	local p = where.at * k
	if turned then p = V(-p.X, p.Y, p.Z) end
	local at = CFrame.new(p) * CFrame.Angles(0, rad((where.yaw or 0) + (turned and not rule.mirror and 180 or 0)), 0) * CFrame.Angles(rad(-(where.pitch or 0)), 0, 0)
	local out = {}
	for _, mesh in folder:GetChildren() do table.insert(out, hang(m, mesh, hub and hub.hub or v.body, hub and hub.home or CFrame.identity, at, s * k, true)) end
	return out
end

local function wheels(v, m, set)
	local row = List.byKey.Rims
	local part = set.Rims and store and store:FindFirstChild(row.byId[set.Rims].part)
	for n, list in v.wheels do
		for _, p in list do
			m.wheel[p] = true
			p.Parent = if part then nil else v.model
		end
	end
	v.knuckles = nil
	if not part then return end
	v.knuckles = m.knuckles
	local rear = 0
	for _, p in v.wheels[4] do rear = math.max(rear, p.Size.X) end
	local r = v.spec.wheels.radius * api.Config.S / DRAWN
	for n = 1, 4 do
		local wide = rear
		if not v.look.frontYaw and n < 3 then wide = 0 for _, p in v.wheels[n] do wide = math.max(wide, p.Size.X) end end
		local turn = n % 2 == 1 and CFrame.Angles(0, math.pi, 0) or CFrame.identity
		local full = V(wide, r, r)
		for _, q in store.Tyre:GetChildren() do hang(m, q, v.hubs[n], CFrame.identity, turn, full) end
		for _, q in part:GetChildren() do hang(m, q, v.hubs[n], CFrame.identity, turn, full, true) end
		for _, q in store.Disc:GetChildren() do hang(m, q, v.hubs[n], CFrame.identity, turn, full, true) end
		local lean = CFrame.Angles(rad(n < 3 and 80 or -80), 0, 0) -- calipers sit behind the front axle and ahead of the rear one
		for _, q in store.Caliper:GetChildren() do hang(m, q, m.knuckles[n], CFrame.identity, lean * turn, full, true) end
	end
end

local function build(v, m, set) -- everything that is not just a colour
	for _, p in m.made do p:Destroy() end
	table.clear(m.made) table.clear(m.small)
	for name in m.names do v.parts[name] = nil end
	table.clear(m.names)
	local function named(name, list) if list and #list > 0 then v.parts[name] = v.parts[name] or {} m.names[name] = true for _, p in list do p:SetAttribute("Part", name) table.insert(v.parts[name], p) end end end
	if store then
		for _, row in List.rows do
			local x = set[row.key]
			local pick = x ~= nil and row.byId and row.byId[x]
			if row.slot and pick and pick.part and not v.car:GetAttribute("Broken_" .. row.key) then
				local where = spot(v, row.slot)
				if where and where.at then
					named(row.key, fix(v, m, pick.part, row.slot, where))
					if List.slots[row.slot].two then named(row.key, fix(v, m, pick.part, row.slot, where, true)) end
				else for _, one in where or {} do named(row.key, fix(v, m, pick.part, row.slot, one)) end end
			end
		end
	end
	wheels(v, m, set)
	local t = List.tune(set)
	local lean = rad(set.Camber or 0)
	v.stance = (t.ride ~= 0 or lean ~= 0) and { ride = t.ride, camber = lean, lift = math.sin(lean) * .3 } or nil
	for _, p in m.made do p.Parent = v.model end
	v.redo = true
end

local kit = game:GetService("MaterialService"):FindFirstChild("CarSurfaces")
local function surface(name) return kit and kit:FindFirstChild("Car_" .. name) end
local function colours(v, m, set)
	local finish = List.finishes[set.Finish or "Metallic"]
	local body = set.Paint or v.look.paint
	local function coat(p, c, was)
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if sa then sa.Color = c return end -- its own maps decide the shine
		local own = finish.surface and surface(finish.surface)
		p.Color, p.Reflectance = c, finish.shine or was.shine
		p.Material, p.MaterialVariant = own and own.BaseMaterial or was.material, own and own.Name or was.variant or ""
	end
	for part, list in v.parts do
		for _, p in list do
			if p.Name == "Paint" and not m.names[part] then
				local was = m.paint[p]
				if not was then was = { material = p.Material, variant = p.MaterialVariant, shine = p.Reflectance } m.paint[p] = was m.coat = was end
				coat(p, body, was)
			end
		end
	end
	local plain = m.coat
	if not plain or (plain.variant or "") == "" then plain = { material = Enum.Material.Metal, shine = .16 } end -- a body with painted maps: new parts wear normal car paint
	for _, p in m.made do
		local mat = List.materials[p.Name]
		if mat and mat.paint then coat(p, body, plain) elseif mat then p.Color = mat.from and set[mat.from] or mat.colour end
	end
	local glass = set.Tint and List.byKey.Tint.byId[set.Tint].glass
	for _, p in v.glass do
		local was = m.glass[p]
		if not was then was = p:GetAttribute("Gone") and p:GetAttribute("Was") or p.Transparency m.glass[p] = was end
		if glass or m.tinted then
			local front = p:GetAttribute("Part") == "Windscreen" or p.Size.X > p.Size.Z * 1.2 and v.body.CFrame:PointToObjectSpace(p.Position).Z < 0
			local want = if not glass then was elseif front then math.min(was, .78) elseif #v.glass == 1 then math.max(glass, .4) else math.min(was, glass)
			p:SetAttribute("Was", want) -- what a repair brings back
			if not p:GetAttribute("Gone") then p.Transparency = want end
		end
	end
	m.tinted = glass ~= nil
end

local COLOUR = {} -- attributes that only recolour
for _, r in List.rows do if r.key == "Finish" or r.key == "Tint" or r.kind == "colour" or r.tab == "Lights" or r.tab == "Exhaust" and not r.slot or r.tab == "Stripes" or r.tab == "Cabin" then COLOUR[r.name] = true end end
local function dress(v, m)
	store = store or RS:FindFirstChild("CarMods")
	local set = Mods.read(v.car)
	if m.shape then m.shape = false build(v, m, set) end
	m.dirty = false
	colours(v, m, set)
end

function Mods.start(a) api = a store = RS:FindFirstChild("CarMods") end
function Mods.add(v)
	local m = { made = {}, small = {}, names = {}, wheel = {}, paint = {}, glass = {}, knuckles = {}, shape = false, dirty = false }
	cars[v] = m
	for n = 1, 4 do
		local k = Instance.new("Part")
		k.Name, k.Size, k.Transparency, k.Anchored, k.CanCollide, k.CanQuery, k.CanTouch, k.CastShadow = "Knuckle", Vector3.one * .2, 1, true, false, false, false, false
		k.CFrame, k.Parent = v.hubs[n].CFrame, v.model
		m.knuckles[n] = k
	end
	m.event = v.car.AttributeChanged:Connect(function(name)
		if name == "Paint" or name:sub(1, 4) == "Mod_" then
			m.dirty = true
			if not COLOUR[name] then m.shape = true end
		end
	end)
	local set = Mods.read(v.car)
	if next(set) then
		m.dirty = true
		for k in set do if not COLOUR[List.byKey[k].name] then m.shape = true end end
	end
end
function Mods.remove(v)
	local m = cars[v]
	if not m then return end
	m.event:Disconnect()
	for p in m.wheel do p:Destroy() end
	cars[v] = nil
end
local clock = 0
function Mods.update(dt)
	for v, m in cars do if m.dirty then dress(v, m) end end
	clock += dt
	if clock < .2 then return end
	clock = 0
	local eye = workspace.CurrentCamera.CFrame.Position
	for v, m in cars do
		if v.root.Parent then
			local hide = (v.root.Position - eye).Magnitude > FAR
			if hide ~= m.hidden then m.hidden = hide for _, p in m.small do p.Transparency = hide and 1 or 0 end end
		end
	end
end
return Mods
