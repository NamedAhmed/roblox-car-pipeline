-- Cars against breakable things. Runs inside the car simulation on server and client, so the driver feels and sees a hit at once and nobody is pulled back.
-- Breakables never touch a car through Roblox physics. The car pays for the hit here: momentum from the mass, plus the push it takes to break it.
-- The last things a car hit are numbers in the attributes hitA and hitB on its Root. World (server) and World (client) read those to break the thing.
local CS, RunService = game:GetService("CollectionService"), game:GetService("RunService")
local B, S = require(script.Parent.Breakables), require(script.Parent.Config).S
local Smash = { byId = {}, byPart = {}, added = {}, removed = {} } -- added / removed: functions called with each record
local CELL, grid = 16, {}
local TAG = "Breakable"

local function cellsOf(rec, fn)
	local r = Vector2.new(rec.size.X, rec.size.Z).Magnitude / 2
	for x = (rec.cf.X - r) // CELL, (rec.cf.X + r) // CELL do for z = (rec.cf.Z - r) // CELL, (rec.cf.Z + r) // CELL do fn(x * 8192 + z) end end
end
local function add(inst)
	local id = inst:GetAttribute("Id") -- given by the server, so both sides mean the same thing
	if not id or Smash.byPart[inst] or not inst:IsDescendantOf(workspace) then return end
	local cf, size
	if inst:IsA("Model") then cf, size = inst:GetBoundingBox() else cf, size = inst.CFrame, inst.Size end
	local row = B.kinds[inst:GetAttribute("Kind")] or B.fallback
	local rec = { id = id, inst = inst, kind = inst:GetAttribute("Kind"), row = row, cf = cf, size = size, seen = 0 }
	Smash.byId[id], Smash.byPart[inst] = rec, rec
	if not row.heavy then
		local flat = Vector3.new(cf.RightVector.X, 0, cf.RightVector.Z)
		rec.ax = flat.Magnitude > .1 and flat.Unit or Vector3.xAxis
		rec.az = rec.ax:Cross(Vector3.yAxis)
		rec.hx, rec.hy, rec.hz = size.X / 2, size.Y / 2, size.Z / 2
		cellsOf(rec, function(k) grid[k] = grid[k] or {} table.insert(grid[k], rec) end)
	end
	for _, fn in Smash.added do task.spawn(fn, rec) end
end
local function remove(inst)
	local rec = Smash.byPart[inst]
	if not rec then return end
	Smash.byPart[inst], Smash.byId[rec.id] = nil, nil
	if rec.hx then cellsOf(rec, function(k) local n = table.find(grid[k], rec) if n then table.remove(grid[k], n) end end) end
	for _, fn in Smash.removed do task.spawn(fn, rec) end
end
Smash.add, Smash.remove = add, remove
function Smash.start(prepare) -- prepare: the server gives each thing its Id here
	local function on(inst)
		if prepare then prepare(inst) end
		add(inst)
		if not Smash.byPart[inst] then inst:GetAttributeChangedSignal("Id"):Once(function() add(inst) end) end
	end
	CS:GetInstanceAddedSignal(TAG):Connect(on)
	CS:GetInstanceRemovedSignal(TAG):Connect(remove)
	for _, i in CS:GetTagged(TAG) do on(i) end
end
function Smash.find(part) -- the record a part belongs to
	while part and part ~= workspace do
		if Smash.byPart[part] then return Smash.byPart[part] end
		part = part.Parent
	end
	return nil
end

-- How fast the car was before the hit, from how fast it is now, and whether it was slow enough to only bend the thing. m/s.
function Smash.before(row, mass, now)
	local need = row.snap / mass
	local was = (now + need) / (1 - row.mass / (mass + row.mass))
	return was, row.bend and was < need * 2.2 + 1 or false
end

local ids, list = table.create(6, 0), {}
local stamp = 0
local function ring(root)
	local a, b = root:GetAttribute("hitA"), root:GetAttribute("hitB")
	ids[1], ids[2], ids[3] = a and a.X or 0, a and a.Y or 0, a and a.Z or 0
	ids[4], ids[5], ids[6] = b and b.X or 0, b and b.Y or 0, b and b.Z or 0
	return a, b
end
function Smash.hits(root, into) -- ids this car is going through right now
	ring(root)
	table.clear(into)
	for n = 1, 6 do if ids[n] ~= 0 then into[ids[n]] = true end end
	return into
end
function Smash.step(root, spec)
	local pos = root.Position
	local ringA, ringB = ring(root)
	local W = spec.wheels
	local cf = root.CFrame
	local right, look = cf.RightVector, cf.LookVector
	right = Vector3.new(right.X, 0, right.Z).Unit
	look = Vector3.new(look.X, 0, look.Z)
	look = look.Magnitude > .01 and look.Unit or right
	local halfW, halfL = .86 * S, (W.base + 1.5) / 2 * S
	local mid = pos + look * (W.base * (.5 - W.front) * S) -- middle of the body
	local low, top = pos.Y + (.24 - spec.cg) * S, pos.Y + (1.2 - spec.cg) * S
	table.clear(list)
	stamp += 1
	for x = (mid.X - 9) // CELL, (mid.X + 9) // CELL do for z = (mid.Z - 9) // CELL, (mid.Z + 9) // CELL do
		local c = grid[x * 8192 + z]
		if c then for _, rec in c do if rec.seen ~= stamp then rec.seen = stamp table.insert(list, rec) end end end
	end end
	if #list == 0 and not (ringA and ringA ~= Vector3.zero or ringB and ringB ~= Vector3.zero) then return end
	local v, w = root.AssemblyLinearVelocity, root.AssemblyAngularVelocity
	local v0, w0 = v, w
	local touching = 0 -- bits of the ring that are still true
	local fresh = 0
	for _, rec in list do
		local dy = rec.cf.Y
		if dy + rec.hy < low or dy - rec.hy > top then continue end
		local d = mid - rec.cf.Position
		-- Two flat boxes: the side that was crossed last is the side that was hit
		local n, best, depth = nil, math.huge, 0
		local apart = false
		for i = 1, 4 do
			local a = i == 1 and right or i == 2 and look or i == 3 and rec.ax or rec.az
			local reach = halfW * math.abs(right:Dot(a)) + halfL * math.abs(look:Dot(a)) + rec.hx * math.abs(rec.ax:Dot(a)) + rec.hz * math.abs(rec.az:Dot(a))
			local off = d.X * a.X + d.Z * a.Z
			local deep = reach - math.abs(off)
			if deep <= 0 then apart = true break end
			if off < 0 then a = -a end
			local closing = -v:Dot(a)
			local t = closing > .5 and deep / closing or 1e3 + deep
			if t < best then n, best, depth = a, t, deep end
		end
		if apart then continue end
		local known = false
		for k = 1, 6 do if ids[k] == rec.id then known = true touching = bit32.bor(touching, bit32.lshift(1, k - 1)) end end
		if known or rec.inst:GetAttribute("Down") then continue end
		local row = rec.row
		local closing = -v:Dot(n) / S
		local need = row.snap / spec.mass
		local lose
		if closing >= need and (closing > .4 or row.snap == 0) then
			lose = math.min(need + row.mass / (spec.mass + row.mass) * closing, closing)
			fresh += 1
			table.insert(ids, 1, rec.id) -- newest first, the oldest of six drops off
			ids[7] = nil
			touching = bit32.bor(bit32.lshift(touching, 1), 1)
		else -- too slow to break it: it stands like a post, and pushes softly so nothing snaps
			lose = math.min(depth / S * 6, 1.5) + closing
			if lose <= 0 then continue end
		end
		v += n * (lose * S)
		-- an off-centre hit turns the car
		local at = rec.cf.Position - mid
		at = right * math.clamp(at:Dot(right), -halfW, halfW) + look * math.clamp(at:Dot(look), -halfL, halfL) + (mid - pos)
		local turn = (at / S):Cross(n * lose * spec.mass).Y / spec.inertia[2]
		w += Vector3.yAxis * math.clamp(turn * .45, -2.2, 2.2)
	end
	if v ~= v0 then root.AssemblyLinearVelocity = v end
	if w ~= w0 then root.AssemblyAngularVelocity = w end
	for k = 1, 6 do if not bit32.btest(touching, bit32.lshift(1, k - 1)) then ids[k] = 0 end end
	local a, b = Vector3.new(ids[1], ids[2], ids[3]), Vector3.new(ids[4], ids[5], ids[6])
	if a ~= (ringA or Vector3.zero) then root:SetAttribute("hitA", a) end
	if b ~= (ringB or Vector3.zero) then root:SetAttribute("hitB", b) end
end
return Smash
