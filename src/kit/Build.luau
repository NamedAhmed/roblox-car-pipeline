-- Car row + style row = everything the physics needs. Neither knows about the other, so any car can wear any style.
-- Build.car(row): fills in what a car row leaves out, from its weight and size.
-- Build.spec(car, style): lays the style over the car. Order: style.set (plain values), style.scale (times the car's own number),
-- style.perKg (times the car's weight), then car.styles[name] (this car's own touch-ups for that style).
local Build = {}
local function copy(t) local o = {} for k, v in t do o[k] = type(v) == "table" and copy(v) or v end return o end
local function lay(t, n) for k, v in type(n) == "table" and n or {} do if type(v) == "table" and type(t[k]) == "table" and #v == 0 then lay(t[k], v) else t[k] = type(v) == "table" and copy(v) or v end end return t end
local function times(t, n, by)
	for k, v in n do
		if type(v) == "table" then t[k] = t[k] or {} times(t[k], v, by)
		elseif type(t[k]) == "table" then for i in t[k] do t[k][i] *= v end
		else t[k] = by and v * by or (t[k] or 0) * v end
	end
end
Build.copy = copy

-- needed: name, mass, wheels { radius, base }, engine { redline, curve }, gears { ratio, final }, drive (0 rear, 1 front, between = all). The rest has a sensible size.
-- by: makes the whole car bigger or smaller, 1.05 = five percent longer, wider and taller (weight stays)
function Build.car(row, by)
	local c = copy(row)
	if by and by ~= 1 then
		c.cg = (c.cg or .48) * by
		c.wheels.radius *= by c.wheels.base *= by
		if c.wheels.track then for n in c.wheels.track do c.wheels.track[n] *= by end end
		if c.camera then for k in c.camera do c.camera[k] *= by end end
	end
	local function fill(key, t) local own = c[key] c[key] = t if own then lay(t, own) end return t end
	local m, k = c.mass, c.mass / 1450 -- the numbers below are the coupe's
	c.cg = c.cg or .48
	local W = fill("wheels", { front = .53, track = { 1.52, 1.52 } })
	W.inertia = W.inertia or 1.3 * (W.radius / .33) ^ 2 * k ^ .5
	local long, wide = (W.base / 2.55) ^ 2, (W.track[1] / 1.52) ^ 2
	c.inertia = c.inertia or { 2100 * k * long, 2300 * k * long, 620 * k * wide }
	local top, red = 0, c.engine.redline
	for _, p in c.engine.curve do top = math.max(top, p[2]) end
	fill("engine", { idle = 850, launch = red * .56, up = 9, lift = 12, drag = top * .14, inertia = .1 + top * .0002 })
	local g = fill("gears", { up = red * .945, down = red * .57, time = .14 })
	g.reverse = g.reverse or g.ratio[1] * .94
	fill("brakes", { torque = 5700 * k * W.radius / .33, hand = 9000 * k * W.radius / .33 })
	fill("tyres", { grip = 1.25 })
	local f, r = m * W.front / 384, m * (1 - W.front) / 341 -- load on each axle next to the coupe's, halved
	fill("susp", { spring = { 12000 * f, 13500 * r }, bump = 2600 * k, rebound = 3600 * k, bar = { 8000 * k, 6000 * k }, travel = .11, droop = .12, stop = 160000 * k })
	fill("aero", { drag = .52, down = .35 })
	if c.tracks then c.tracks = lay({ turn = 1.1, bite = 6 }, c.tracks) end
	fill("camera", { distance = 2.5 * W.base, height = 1.6 + c.cg })
	return c
end

function Build.spec(car, style)
	local c = copy(car)
	local extra = c.styles and c.styles[style.name]
	c.styles = nil
	c.style, c.model = style.name, style.model
	lay(c, style.set or {})
	if style.scale then times(c, style.scale) end
	if style.perKg then times(c, style.perKg, c.mass) end
	if extra then lay(c, extra) end
	if c.fury then -- the numbers sound, skids and smoke measure slip against
		c.tyres.peakX, c.tyres.peakF, c.tyres.peakR = c.fury.peakSlip, math.tan(math.rad(c.fury.peakFront)), math.tan(math.rad(c.fury.peakRear))
	end
	return c
end

-- models: how the sums are done. styles name one of these
Build.models = { Classic = require("./Core"), Fury = require("./Fury") }
return Build
