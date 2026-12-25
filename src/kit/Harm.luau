--!native
--!optimize 2
-- What a car can break into, and how metal bends. Shared by the server (what breaks) and every client (what it looks like), so both agree.
-- Everything here is in metres in the car's own space: origin at Root, right +X, up +Y, front -Z.
local Config = require(script.Parent:WaitForChild("Config"))
local S = Config.S
local V, clamp, max, min, abs, noise = Vector3.new, math.clamp, math.max, math.min, math.abs, math.noise
local Harm = {}

-- One row per kind of part. A mesh with the attribute Part = "DoorFL" uses the row whose name it starts with (the longest one wins).
-- A car changes any of it in its Config row: damage = { Door = { off = 40 }, BumperR = { hang = 5 } }.
-- scuff, bent, hang, off: how much it has taken when that stage starts (15 = one straight 50 km/h crash, 3 = a parking bump at 10). Leave a stage out and it never happens.
-- hinge: the edge it swings on when loose, -1 to 1 across the part. axis: what it turns about, so that a positive angle opens it.
-- by: "part" mirrors hinge and axis for the left side, "hit" hangs it from the side that was not hit. swing: degrees it can move, ground = until it touches the road.
-- pop: degrees it stands open once it is bent. heavy: kg when it lies in the road. wind: how much the air grabs it. shock: also feels a very hard crash from anywhere.
-- glass: bent = cracked, off = in bits. lamp: off = smashed. bullet: how much one bullet counts. at / size: where to look for it on a car that has no such mesh.
Harm.kinds = {
	Door = { scuff = .4, bent = 3.5, hang = 9.5, off = 18, hinge = V(0, 0, -1), axis = V(0, 1, 0), by = "part", swing = { 0, 68 }, heavy = 24, wind = 1 },
	Bonnet = { scuff = .4, bent = 3.5, hang = 8, off = 17, hinge = V(0, -1, 1), axis = V(1, 0, 0), swing = { 0, 74 }, pop = 5, heavy = 16, wind = 1 },
	Boot = { scuff = .4, bent = 3.5, hang = 8, off = 18, hinge = V(0, 1, -1), axis = V(-1, 0, 0), swing = { 0, 66 }, pop = 5, heavy = 14, wind = .6 },
	Bumper = { scuff = .4, bent = 2, hang = 5.5, off = 12, hinge = V(-1, 0, 0), axis = V(0, 0, -1), by = "hit", swing = { 0, 22 }, ground = true, heavy = 7, wind = .3 },
	-- armour, wings, sills, splitters: bolted on, so they hang from one corner and then go
	Plate = { scuff = .4, bent = 3, hang = 7, off = 13, hinge = V(0, 1, 0), axis = V(0, 0, 1), by = "part", swing = { 0, 34 }, heavy = 9, wind = .5 },
	Mirror = { scuff = .5, off = 3, heavy = 1.5, bullet = 1.6 },
	Wiper = { off = 9, heavy = .4 },
	Window = { glass = true, bent = 3, off = 6, shock = 1, bullet = 4 },
	Windscreen = { glass = true, bent = 2.5, off = 14, shock = 1, bullet = 2.2, at = V(0, .62, -.28), size = V(.7, .2, .1) },
	Head = { lamp = true, bent = 1.5, off = 3, bullet = 5, at = V(.68, 0, -.95), size = V(.2, .08, .04) },
	Tail = { lamp = true, bent = 1.5, off = 3, bullet = 5, at = V(.68, .1, .95), size = V(.2, .08, .04) },
	Wheel = { bent = 5, off = 13, bullet = 13 }, -- off = the tyre goes flat
	Engine = { bent = 6, off = 34, bullet = 1, inner = true, at = V(0, -.1, -.66), size = V(.5, .3, .18) }, -- bent = it starts to smoke. off = dead, only a huge crash does that
}
local ALWAYS = { "Windscreen", "HeadL", "HeadR", "TailL", "TailR", "Engine" } -- parts that matter even when no mesh carries their name

local function sideOf(name) -- which side of the car a name is on
	local tail = name:sub(-1)
	return tail == "L" and -1 or tail == "R" and name ~= "BumperR" and 1 or 0
end
Harm.sideOf = sideOf
function Harm.kindOf(name)
	local best
	for k in Harm.kinds do if name:sub(1, #k) == k and (not best or #k > #best) then best = k end end
	return best
end
-- the row for one part of one car, with that car's own changes on top
function Harm.rule(look, name)
	local kind = Harm.kindOf(name)
	if not kind then return end
	local r = table.clone(Harm.kinds[kind])
	r.kind = kind
	for _, key in { kind, name } do for k, v in look.damage and look.damage[key] or {} do r[k] = v end end
	return r
end

-- Every part of a car as a box: { name = { c, h, rule, mesh = bool } }, and the box of the whole body as the second answer
local kept = {}
function Harm.boxes(body, look, spec)
	if kept[look.id] and kept[look.id].body == body then return kept[look.id].parts, kept[look.id].all end
	local k, shift = Config.fit(spec, look)
	k /= body:GetScale()
	local pivot = body:GetPivot()
	local parts, lo, hi = {}, Vector3.one * 1e3, Vector3.one * -1e3
	local spans = {}
	for _, p in body:GetChildren() do
		if not p:IsA("BasePart") then continue end
		local cf, s = pivot:ToObjectSpace(p.CFrame), p.Size / 2
		local x, y, z = cf.XVector * s.X, cf.YVector * s.Y, cf.ZVector * s.Z
		local h = (x:Abs() + y:Abs() + z:Abs()) * k / S
		local c = (cf.Position * k + shift) / S
		local wheel = p.Name:match("^Wheel_(%a+)")
		local name = wheel and "Wheel" .. wheel or p:GetAttribute("Part")
		if name then
			local q = spans[name] or { c - h, c + h }
			spans[name] = { q[1]:Min(c - h), q[2]:Max(c + h) }
		end
		if not wheel then lo, hi = lo:Min(c - h), hi:Max(c + h) end
	end
	local all = { c = (lo + hi) / 2, h = (hi - lo) / 2 }
	for name, q in spans do
		local rule = Harm.rule(look, name)
		if rule then parts[name] = { c = (q[1] + q[2]) / 2, h = (q[2] - q[1]) / 2, rule = rule, mesh = true } end
	end
	for _, name in ALWAYS do
		local rule = Harm.rule(look, name)
		if rule and not parts[name] and rule.at then
			local side = sideOf(name)
			parts[name] = { c = all.c + all.h * V(rule.at.X * side, rule.at.Y, rule.at.Z), h = all.h * rule.size, rule = rule }
		end
	end
	kept[look.id] = { body = body, parts = parts, all = all }
	return parts, all
end
-- how far a point is from a box, 0 inside it
function Harm.gap(p, b)
	local d = (p - b.c):Abs() - b.h
	return V(max(d.X, 0), max(d.Y, 0), max(d.Z, 0)).Magnitude
end

-- A hit: p where, d which way it pushed, s how hard, w and h half the width and height of what it met, seed for its crumple.
local I = math.round
function Harm.pack(h)
	return ("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d"):format(I(h.p.X * 100), I(h.p.Y * 100), I(h.p.Z * 100), I(h.d.X * 100), I(h.d.Y * 100), I(h.d.Z * 100), I(h.s * 10), I(h.w * 100), I(h.h * 100), h.seed)
end
function Harm.unpack(text)
	local n = text:split(",")
	for i = 1, 10 do n[i] = tonumber(n[i]) or 0 end
	local d = V(n[4], n[5], n[6])
	return { p = V(n[1], n[2], n[3]) / 100, d = d.Magnitude > 1 and d.Unit or V(0, 0, 1), s = n[7] / 10, w = n[8] / 100, h = n[9] / 100, seed = n[10] }
end

-- how deep a hit bends metal
function Harm.depth(h)
	return h.s < .6 and 0 or min(.6, .046 * (h.s - .5) ^ .76 * (1.25 - .35 * min(1, h.w / .6)))
end
-- The bend one hit makes, as a function of a point: how far that point moves, and how scraped it is (0 to 1). Same answer on every device.
-- Points in front of the dent plane are pushed back onto it, the metal behind is squashed up, and it folds in ridges as it goes.
function Harm.field(h)
	local p0, d, seed = h.p, h.d, h.seed * .137
	local side = d:Cross(Vector3.yAxis)
	side = side.Magnitude > .1 and side.Unit or Vector3.xAxis
	local up = side:Cross(d)
	local depth = Harm.depth(h)
	local long, fall = depth * 2.6 + .3, .16 + depth * 1.15
	local w, tall = h.w, h.h
	local ridge = min(depth, .34)
	local reach = V(w + fall * 1.3, tall + fall * 1.3, 0).Magnitude + long
	local function f(p)
		local q = p - p0
		local t = q:Dot(d)
		if t > long or t < -.6 then return nil, 0 end
		local a, b = abs(q:Dot(side)) - w, abs(q:Dot(up)) - tall
		a, b = max(a, 0), max(b, 0)
		local r = math.sqrt(a * a + b * b)
		if r > fall * 1.3 then return nil, 0 end
		local n = noise(p.X * 2.7 + seed, p.Y * 2.7, p.Z * 2.7 - seed)
		r /= fall * (1 + .3 * n)
		if r >= 1 then return nil, 0 end
		local l = 1 - r
		l = l * l * (3 - 2 * l)
		local e = clamp(1 - t / long, 0, 1)
		local n2 = noise(p.X * 6.3 - seed, p.Y * 6.3 + seed, p.Z * 6.3)
		local n3 = noise(p.X * 15, p.Y * 15 + seed, p.Z * 15 - seed)
		local fold = 1 - 3.2 * abs(n) -- sharp crests where the noise crosses zero, as in creased sheet
		local crease = 1 - 3.6 * abs(n2)
		local push = depth * e * e + (t < 0 and min(-t, .3) * .85 or 0)
		local band = l * e * ridge
		return d * (push * l + band * (.2 * crease + .12 * n3)) + up * (band * (.34 * fold + .16 * n3) * (1 - .5 * e)) + side * (band * .28 * n2), l * clamp(e * 1.4 - .15 + n2, 0, 1)
	end
	return f, reach, depth
end
return Harm
