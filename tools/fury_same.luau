-- tools/bin/lune.exe run tools/fury_same.luau native|drove|port [tests...]
-- Runs the Fury chassis' own rig (Fury/tools/rig.luau) on: native = the original by itself, drove = the original the way it ran in Studio
-- (Roblox moves the body with the speeds it is given), port = Fury One + Fury style in this kit.
local fs, luau, process = require("@lune/fs"), require("@lune/luau"), require("@lune/process")
local Build, Fury = require("../src/kit/Build"), require("../src/kit/Fury")
local V, dot, cross, mag = vector.create, vector.dot, vector.cross, vector.magnitude
local function bring(f) return luau.load(luau.compile(fs.readFile(f), { optimizationLevel = 2 }), { debugName = f, injectGlobals = true })() end
local P, T = bring("../Fury/src/kit/Physics.luau"), bring("../Fury/src/kit/Tune.luau")
local mode = process.args[1]
local ROAD = { grip = 1, drag = 1, rough = 0 }
local function move(car, v, w, dt) -- Roblox: four equal steps at a steady speed
	car.v, car.w = v, w
	for _ = 1, 4 do
		car.p += v * (dt / 4)
		local a = mag(w) * dt / 4
		if a > 1e-9 then
			local k = w / mag(w)
			local function r(q) return q * math.cos(a) + cross(k, q) * math.sin(a) + k * (dot(k, q) * (1 - math.cos(a))) end
			car.x, car.y = r(car.x), r(car.y)
			car.y /= mag(car.y) car.x -= car.y * dot(car.x, car.y) car.x /= mag(car.x)
			car.z = cross(car.x, car.y)
		end
	end
end
local A = { gearRatio = P.gearRatio }
if mode == "native" then A = P
elseif mode == "drove" then
	A.new = P.new
	function A.frame(car, i, ground, dt)
		local x, y, z, p = car.x, car.y, car.z, car.p
		local o = P.frame(car, i, ground, dt)
		car.x, car.y, car.z, car.p = x, y, z, p
		move(car, car.v, car.w, dt)
		return o
	end
else
	local row, style = Build.car(require("../src/kit/vehicles/FuryOne")), require("../src/kit/styles/Fury")
	function A.new(c)
		local spec = Build.spec(row, style)
		spec.cg = c.cgHeight
		for k, v in c do if type(v) == "number" and spec.fury[k] and T.base[k] ~= v then spec.fury[k] = (k == "gripFront" or k == "gripRear") and v / 1.3 or v end end
		local car = { c = c, spec = spec, s = Fury.state(spec), p = V(0, 0, 0), v = V(0, 0, 0), w = V(0, 0, 0), x = V(1, 0, 0), y = V(0, 1, 0), z = V(0, 0, 1), out = {}, info = {}, wheels = {} }
		for i, w in Fury.tune(spec).wh do car.wheels[i] = { spin = 0, x = w.x, zz = w.zz, over = 0, load = 0, slip = 0, angle = 0 } end
		return car
	end
	function A.frame(car, i, ground, dt)
		local s, out, before = car.s, car.info, car.v
		if not car.begun then car.begun = true for k = 1, 4 do s["w" .. k] = car.wheels[k].spin end if car.gear then s.gear, s.rpm, s.turbo = car.gear, car.rpm, car.boost end end
		local n = 0
		local function cast(o, d, len) n += 1 local g = ground[n] local t = dot(g.p - o, g.n) / dot(d, g.n) if t < 0 or t > len then return end return t, g.n, ROAD end
		local dv, dw = Fury.step(car.spec, nil, s, { right = car.x, up = car.y, look = -car.z, pos = car.p, vel = car.v, ang = car.w }, { throttle = i.throttle, brake = i.brake, steer = i.steer, hand = i.hand > .5 }, cast, dt, out)
		for _, k in Fury.FIELDS do s[k] = V(s[k], 0, 0).x end -- attributes hold 32 bit numbers
		move(car, car.v + dv, car.w + dw, dt)
		local x, y, z = car.x, car.y, car.z
		for k = 1, 4 do local q, w = out.con[k], car.wheels[k] w.spin, w.over, w.load, w.hit, w.slip, w.angle = q.spin, q.over, q.load, q.on, q.wheelspin, math.deg(math.atan(q.sy)) end
		local o, f = car.out, -z
		local acc = (car.v - before) / dt
		o.speed = mag(car.v) o.kmh = o.speed * 3.6
		o.forward, o.sideways, o.gForward, o.gSide, o.yawRate = dot(car.v, f), dot(car.v, x), dot(acc, f) / 9.81, dot(acc, x) / 9.81, -math.deg(dot(car.w, y))
		o.slide = o.forward > 3 and math.deg(math.atan2(o.sideways, o.forward)) or 0
		o.roll, o.pitch = math.deg(math.asin(math.clamp(car.x.y, -1, 1))), math.deg(math.asin(math.clamp(-car.z.y, -1, 1)))
		o.gear, o.rpm, o.tc = s.gear, s.rpm, s.cut
		car.gear, car.rpm = s.gear, s.rpm
		return o
	end
end
local src = fs.readFile("../Fury/tools/rig.luau"):gsub('local P, T = bring[^\n]+', "local P, T = PHYSICS, TUNE", 1)
local rest = table.move(process.args, 2, #process.args, 1, {})
luau.load(luau.compile(src, { optimizationLevel = 2 }), { debugName = "rig", injectGlobals = true, environment = { PHYSICS = A, TUNE = T, require = function(m) return m == "@lune/process" and { args = rest } or m == "@lune/fs" and fs or luau end } })()
