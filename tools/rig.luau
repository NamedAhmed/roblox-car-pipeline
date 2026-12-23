-- Offline test rig, no Studio needed. From CarPipeline: tools/bin/lune.exe run tools/rig.luau Simcade [test...]
-- Tests: rest launch top brake skid keys drift slalom lift weave ramp bumps roll reverse   (none named = all)
-- `trace=drift` also prints that test ten times a second. A style can add its own: Style.tests = { name = function(car, run, flat, p, spec) end }
local process = require("@lune/process")
local Core = require("../src/kit/Core")
local args = process.args
local name = args[1] or "Simcade"
local shelved = name == "Arcade" or name == "Sim" or name == "Cinematic"
local kit = shelved and "../archive/" or "../src/kit/"
local spec = require(kit .. "vehicles/" .. name)
local style = require(kit .. "styles/" .. spec.style)
local V, dot, cross, mag = vector.create, vector.dot, vector.cross, vector.magnitude
local want, trace = {}, nil
for k = 2, #args do
	local t = args[k]:match("^trace=(.+)")
	if t then trace = t want[t] = true else want[args[k]] = true end
end
local DRY = { grip = 1, drag = 1, rough = 0 }
local flat = function() return 0, V(0, 1, 0), DRY end
local DT = 1 / 60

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
local tracing
local function run(c, world, secs, drive)
	local last = -1
	for _ = 1, math.floor(secs / DT + .5) do
		local i = drive
		if type(drive) == "function" then i = drive(c) end
		if i == false then return c end
		step(c, world, i)
		if tracing and c.t - last > .099 then
			last = c.t
			print(string.format("  t%5.2f %4.0fkmh gear %d rpm %5.0f steer %5.2f wheel %5.1f beta %6.1f yaw %6.1f lat %5.2fg roll %5.1f slipF %.2f slipR %.2f on %d", c.t, c.vf * 3.6, c.s.gear, c.s.rpm, c.s.steer, math.deg(c.s.delta), c.beta, c.yaw, c.lat, c.roll, c.out.con[1].slip, c.out.con[3].slip, c.out.count))
		end
	end
	return c
end
local function p(...) print(string.format(...)) end
local function sec(x) return x and ("%.2f"):format(x) or "-" end
local T = {}
function T.rest()
	local c = car(flat) run(c, flat, 4, {})
	p("rest      drifts %.3f m in 4 s, sits %.1f cm off its design height, tilt %.2f deg", math.sqrt(c.pos.x ^ 2 + c.pos.z ^ 2), (c.pos.y - spec.cg) * 100, c.pitch)
	local s, k = math.sin(math.rad(12)), math.cos(math.rad(12))
	local hill = function(_, z) return -z * s / k, V(0, k, s), DRY end
	c = car(hill) run(c, hill, 1, { h = true }) local z0 = c.pos.z run(c, hill, 3, { h = true })
	p("          handbrake on a 12 degree hill: rolls %.3f m in 3 s", c.pos.z - z0)
end
function T.launch()
	local c, t60, t100, t200, d400, spinMax = car(flat), nil, nil, nil, nil, 0
	run(c, flat, 30, function()
		if not t60 and c.vf >= 60 / 3.6 then t60 = c.t end
		if not t100 and c.vf >= 100 / 3.6 then t100 = c.t end
		if not t200 and c.vf >= 200 / 3.6 then t200 = c.t end
		if not d400 and -c.pos.z > 400 then d400 = c.t end
		if c.out.con then for k = 1, 4 do spinMax = math.max(spinMax, c.out.con[k].kx) end end
		if t200 and d400 then return false end
		return { t = 1 }
	end)
	p("launch    0-60 %s s, 0-100 %s s, 0-200 %s s, 400 m %s s, worst wheelspin %.1fx peak, wandered %.1f m sideways", sec(t60), sec(t100), sec(t200), sec(d400), spinMax, c.pos.x)
end
function T.top()
	local c = car(flat, 0, 0, 30) run(c, flat, 80, { t = 1 }) p("top       %.0f km/h in gear %d at %.0f rpm", c.vf * 3.6, c.s.gear, c.s.rpm)
	if spec.boost then c = car(flat, 0, 0, 50) c.s.boost = 1 run(c, flat, 2.5, { t = 1, n = true }) p("          2.5 s of boost from 180: %.0f km/h, boost left %.2f", c.vf * 3.6, c.s.boost) end
end
function T.brake()
	for _, st in { 0, .35 } do
		local c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .2, {})
		local z0, x0, t0, dive, lock = c.pos.z, c.pos.x, c.t, 0, 0
		run(c, flat, 8, function() dive = math.min(dive, c.pitch) if c.vf > 5 then for k = 1, 4 do if c.s["w" .. k] == 0 then lock += 1 end end end if c.vf < .4 then return false end return { b = 1, s = st } end)
		p("brake     100-0%s in %.1f m, %.2f s, nose dive %.1f deg, wheel-lock frames %d, sideways %.1f m, end angle %.0f", st > 0 and " while steering" or "", z0 - c.pos.z, c.t - t0, dive, lock, c.pos.x - x0, c.head)
	end
end
function T.skid()
	for _, v in { 40, 80, 140 } do
		local c = car(flat, 0, 0, v / 3.6) local n, sum, roll, beta = 0, 0, 0, 0
		run(c, flat, 5, function() if c.t > 1.2 then n += 1 sum += math.abs(c.lat) roll = math.max(roll, math.abs(c.roll)) beta = math.max(beta, math.abs(c.beta)) end return { s = 1, t = c.vf < v / 3.6 and .75 or .1 } end)
		p("skid      full right at %3d km/h: %.2f g, %.0f deg/s, radius %.0f m, lean %.1f deg, slide angle up to %.0f, ended at %.0f km/h%s", v, sum / n, c.yaw, c.vf / math.max(.01, math.rad(math.abs(c.yaw))), roll, beta, c.vf * 3.6, c.flipped and "  FLIPPED" or "")
	end
end
function T.keys()
	for _, v in { 60, 120, 200 } do
		local c = car(flat, 0, 0, v / 3.6) run(c, flat, .3, { t = .4 })
		local h0, t0 = c.head, c.t
		run(c, flat, .35, { s = 1, t = .4 }) local held = c.yaw
		local over, settle = 0, nil
		run(c, flat, 2, function() if math.abs(c.yaw) < 1.5 and not settle then settle = c.t - t0 - .35 elseif math.abs(c.yaw) > 3 then settle = nil end over = math.min(over, c.yaw) return { t = .4 } end)
		p("keys      tap D for .35 s at %3d: turning %.0f deg/s, heading changed %.1f deg, swings back %.1f deg/s, straight again after %s s", v, held, c.head - h0, over, settle and sec(settle) or "NEVER")
	end
end
function T.drift()
	for _, hold in { 1, 0 } do
		local c = car(flat, 0, 0, 80 / 3.6) run(c, flat, .3, { t = 1 })
		run(c, flat, .35, { s = 1, h = true, t = 1 })
		local lo, hi, n, inn, sum = 999, 0, 0, 0, 0
		run(c, flat, 4, function() if c.t > 1.6 then local b = math.abs(c.beta) n += 1 sum += b lo = math.min(lo, b) hi = math.max(hi, b) if b > 12 and b < 65 then inn += 1 end end return { s = hold, t = 1 } end)
		local v1 = c.vf
		run(c, flat, 1.5, { t = .6 })
		p("drift     .35 s handbrake + D at 80, then W%s for 4 s: angle %.0f to %.0f (average %.0f), %.0f%% of time drifting, %.0f km/h; let go: angle %.0f, turning %.0f deg/s", hold == 1 and "+D" or " only", lo, hi, sum / n, inn / n * 100, v1 * 3.6, c.beta, c.yaw)
	end
	local c = car(flat, 0, 0, 90 / 3.6) run(c, flat, .35, { s = 1, h = true, t = 1 }) run(c, flat, 1.4, { s = 1, t = 1 }) local b1 = c.beta
	run(c, flat, .3, { s = -1, h = true, t = 1 }) run(c, flat, 1.2, { s = -1, t = 1 })
	p("          switch sides: %.0f degrees to %.0f, %.0f km/h", b1, c.beta, c.vf * 3.6)
end
function T.slalom()
	for _, v in { 70, 110 } do
		local c = car(flat, 0, 0, v / 3.6) local b, y = 0, 0
		run(c, flat, 8, function() b = math.max(b, math.abs(c.beta)) y = math.max(y, math.abs(c.yaw)) return { s = math.sin(c.t * math.pi * 2 / 1.6) > 0 and 1 or -1, t = .5 } end)
		run(c, flat, 1.5, { t = .3 })
		p("slalom    left-right keys every .8 s at %d: worst slide %.0f deg, peak turn %.0f deg/s, speed left %.0f; after letting go slide %.1f, turn %.1f", v, b, y, c.vf * 3.6, c.beta, c.yaw)
	end
end
function T.lift()
	local c = car(flat, 0, 0, 110 / 3.6) run(c, flat, 2, { s = .6, t = .7, analog = true }) local b0, m = c.beta, 0
	run(c, flat, 1.5, function() m = math.max(m, math.abs(c.beta)) return { s = .6, analog = true } end) p("lift      mid-corner at 110, let off the gas: slide %.1f grows to %.1f deg", b0, m)
	c = car(flat, 0, 0, 60 / 3.6) run(c, flat, 1, { s = 1, t = .3 }) m = 0 run(c, flat, 2.5, function() m = math.max(m, math.abs(c.beta)) return { s = 1, t = 1 } end) p("          floor it mid-corner at 60: slides to %.0f deg", m)
end
function T.weave()
	local c = car(flat, 0, 0, 200 / 3.6) run(c, flat, .25, { s = 1, t = 1 }) run(c, flat, .4, { s = -1, t = 1 }) local m = 0 run(c, flat, 2.5, function() m = math.max(m, math.abs(c.beta)) return { t = 1 } end)
	p("weave     lane change at 200: worst slide %.1f deg, ends turning %.1f deg/s", m, c.yaw)
end
function T.ramp()
	local up = V(0, 1, .22) / mag(V(0, 1, .22))
	local world = function(_, z) if z < -30 and z > -40 then return (-30 - z) * .22, up, DRY end return 0, V(0, 1, 0), DRY end
	for _, v in { 60, 110 } do
		local c = car(world, 0, 0, v / 3.6) local air, top = 0, 0
		run(c, world, 5, function() if c.out.count == 0 then air += DT end top = math.max(top, c.pos.y) return { t = .5 } end)
		p("ramp      2.2 m ramp at %d: %.2f s in the air, top %.1f m, body touched ground: %s, then %.0f km/h, pitch %.0f, %s", v, air, top, tostring(c.scrape or false), c.vf * 3.6, c.pitch, c.flipped and "FLIPPED" or "upright")
	end
end
function T.bumps()
	local world = function(_, z) local on = z < -10 and 1 or 0 local n = V(0, 1, -.088 * math.cos(z * 2.2) * on) return .04 * math.sin(z * 2.2) * on, n / mag(n), DRY end
	local c = car(world, 0, 0, 90 / 3.6) local lo, hi, off, n = 9, -9, 0, 0
	run(c, world, 4, function() if c.t > 1 then lo, hi = math.min(lo, c.pos.y), math.max(hi, c.pos.y) n += 1 if c.out.count < 4 then off += 1 end end return { t = .5 } end)
	p("bumps     8 cm bumps at 90: body moves %.1f cm, a wheel is off the ground %.0f%% of the time, wandered %.1f m", (hi - lo) * 100, off / n * 100, c.pos.x)
end
function T.roll()
	local o = {}
	for _, v in { 60, 90, 120, 160 } do
		local c = car(flat, 0, 0, v / 3.6) local m = 0
		run(c, flat, 6, function() m = math.max(m, math.abs(c.roll)) local k = c.t return { s = k < .7 and 1 or k < 1.5 and -1 or k < 2.4 and 1 or 0, h = k > .7 and k < .9, t = .3 } end)
		table.insert(o, ("%d: lean %.0f%s"):format(v, m, c.flipped and " FLIPPED" or ""))
	end
	p("roll      violent left-right flick. %s", table.concat(o, " | "))
end
function T.reverse()
	local man = spec.gears.manual
	local c = car(flat, 0, 0, 30 / 3.6) run(c, flat, 1.5, { b = 1 })
	if man then for _ = 1, 3 do run(c, flat, .1, { b = 1, down = true, manual = true }) run(c, flat, .25, { b = 1, manual = true }) end end
	run(c, flat, 3, man and { t = 1, manual = true } or { b = 1 })
	local g, v = c.s.gear, c.vf * 3.6
	run(c, flat, .6, man and { t = 1, s = 1, manual = true } or { b = 1, s = 1 })
	p("reverse   brake to stop then reverse 3 s: gear %d, %.0f km/h; steering right turns the nose %s", g, v, c.yaw < 0 and "left (correct)" or "right (WRONG)")
end
local order = { "rest", "launch", "top", "brake", "skid", "keys", "drift", "slalom", "lift", "weave", "ramp", "bumps", "roll", "reverse" }
for k, f in style.tests or {} do T[k] = function() f(car, run, flat, p, spec) end table.insert(order, k) end
print("== " .. spec.name)
for _, k in order do
	if next(want) == nil or want[k] then
		tracing = trace == k
		local ok, e = pcall(T[k])
		if not ok then print(k .. " FAILED " .. tostring(e)) end
	end
end
