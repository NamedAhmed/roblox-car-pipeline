-- The pretend world the offline tests drive in: require("./world")(car, style, steps per second) -> { car, run, flat, spec, ... }
local Build = require("../src/kit/Build")
return function(name, look, hz)
local row = require("../src/kit/styles/" .. look)
local facts = type(name) == "table" and name or require("../src/kit/vehicles/" .. name)
local function scaleOf(id) -- the size a car file asks for
	local ok, text = pcall(require("@lune/fs").readFile, "src/kit/cars/" .. id .. ".luau")
	return ok and tonumber(text:match("\n\tscale = ([%d%.]+)")) or nil
end
local spec = Build.spec(Build.car(facts, type(name) == "string" and scaleOf(name) or nil), row)
local Core = Build.models[row.model]
local style = table.clone(row.behaviour and require("../src/kit/behaviours/" .. row.behaviour) or {})
local V, dot, cross, mag = vector.create, vector.dot, vector.cross, vector.magnitude
local DRY = { grip = 1, drag = 1, rough = 0 }
local flat = function() return 0, V(0, 1, 0), DRY end
local DT = 1 / (hz or 60)

local function car(world, x, z, vf)
	local c = { s = Core.state(spec, style), pos = V(x or 0, (world(x or 0, z or 0)) + spec.cg, z or 0), R = V(1, 0, 0), U = V(0, 1, 0), vel = V(0, 0, -(vf or 0)), ang = V(0, 0, 0), out = {}, t = 0, vf = vf or 0, lat = 0, beta = 0, yaw = 0, roll = 0, pitch = 0, head = 0 }
	if vf and vf > 0 then
		for k = 1, 4 do c.s["w" .. k] = vf / spec.wheels.radius end
		while c.s.gear < #spec.gears.ratio and vf / spec.wheels.radius * spec.gears.ratio[c.s.gear] * spec.gears.final * 9.549 > spec.gears.up * .95 do c.s.gear += 1 end
	end
	return c
end
local function spin(c, w, dt)
	local a = mag(w) * dt
	if a < 1e-9 then return end
	local k = w / mag(w)
	local function r(p) return p * math.cos(a) + cross(k, p) * math.sin(a) + k * (dot(k, p) * (1 - math.cos(a))) end
	c.R, c.U = r(c.R), r(c.U)
	c.R /= mag(c.R) c.U -= c.R * dot(c.U, c.R) c.U /= mag(c.U)
end
local function step(c, world, inp)
	local I = { throttle = inp.t or 0, brake = inp.b or 0, steer = inp.s or 0, hand = inp.h or false, boost = inp.n or false, up = inp.up or false, down = inp.down or false, analog = inp.analog or false }
	c.look = cross(c.U, c.R)
	if spec.gears.manual and not inp.manual then -- a driver who shifts well
		local rr = math.max(dot(c.vel, c.look), 0) / spec.wheels.radius * spec.gears.final * 9.549
		local q = math.floor(c.t / DT + .5) % 2 == 0
		if c.s.gear > 0 and c.s.gear < #spec.gears.ratio and rr * spec.gears.ratio[c.s.gear] > spec.gears.up then I.up = q
		elseif c.s.gear > 1 and rr * spec.gears.ratio[c.s.gear - 1] < spec.gears.down then I.down = q end
	end
	local function cast(o, d, len)
		local y, n, surf = world(o.x, o.z)
		if d.y > -.05 then return end
		local t = (o.y - y) / -d.y
		if t < 0 or t > len then return end
		return t, n, surf
	end
	local dv, dw = Core.step(spec, style, c.s, { right = c.R, up = c.U, look = c.look, pos = c.pos, vel = c.vel, ang = c.ang }, I, cast, DT, c.out)
	for _, k in Core.FIELDS do c.s[k] = V(c.s[k], 0, 0).x end -- attributes hold 32 bit numbers
	c.acc = dv / DT
	c.vel += dv c.ang += dw
	for _ = 1, 4 do
		c.pos += c.vel * (DT / 4) spin(c, c.ang, DT / 4)
		c.look = cross(c.U, c.R)
		-- body corners against the ground, for landings and roll-overs
		for _, x in { -.85, .85 } do for _, y in { -spec.cg + .16, 1.35 - spec.cg } do for _, z in { -2.05, 2.05 } do
			local r = c.R * x + c.U * y + c.look * z
			local q = c.pos + r
			local gy, n = world(q.x, q.z)
			local pen = gy - q.y
			if pen > 0 then
				c.scrape = true
				local vc = c.vel + cross(c.ang, r)
				local vn = dot(vc, n)
				local J = math.max(0, -vn * .25 + pen * 4) * spec.mass * .25
				local vt = vc - n * vn
				local imp = n * J
				if mag(vt) > .01 then imp -= vt / mag(vt) * math.min(J * .5, mag(vt) * spec.mass * .1) end
				c.vel += imp / spec.mass
				local T, I3 = cross(r, imp), spec.inertia
				c.ang += c.R * (dot(T, c.R) / I3[1]) + c.U * (dot(T, c.U) / I3[2]) + c.look * (dot(T, c.look) / I3[3])
			end
		end end end
	end
	c.t += DT
	c.look = cross(c.U, c.R)
	c.vf = dot(c.vel, c.look)
	c.lat = dot(c.acc, c.R) / 9.81
	c.beta = math.deg(c.out.beta) c.yaw = -math.deg(dot(c.ang, c.U))
	c.roll = -math.deg(math.asin(math.clamp(c.R.y, -1, 1))) c.pitch = math.deg(math.asin(math.clamp(c.look.y, -1, 1)))
	c.head = math.deg(math.atan2(c.look.x, -c.look.z))
	if c.U.y < .4 then c.flipped = true end
	if c.vf ~= c.vf then error("blew up at " .. c.t) end
end
local rules = { trace = false }
local function run(c, world, secs, drive)
	local last = -1
	for _ = 1, math.floor(secs / DT + .5) do
		local i = drive
		if type(drive) == "function" then i = drive(c) end
		if i == false then return c end
		step(c, world, i)
		if rules.trace and c.t - last > .099 then
			last = c.t
			print(string.format("  t%5.2f %4.0fkmh gear %d rpm %5.0f steer %5.2f wheel %5.1f beta %6.1f yaw %6.1f lat %5.2fg roll %5.1f slipF %.2f slipR %.2f on %d", c.t, c.vf * 3.6, c.s.gear, c.s.rpm, c.s.steer, math.deg(c.s.delta), c.beta, c.yaw, c.lat, c.roll, c.out.con[1].slip, c.out.con[3].slip, c.out.count))
		end
	end
	return c
end
rules.car, rules.run, rules.step, rules.flat, rules.spec, rules.style, rules.DRY, rules.DT, rules.Core = car, run, step, flat, spec, style, DRY, DT, Core
return rules
end
