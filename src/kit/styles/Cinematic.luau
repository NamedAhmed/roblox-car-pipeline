-- Cinematic driving style. Hooks run inside the predicted simulation: anything that changes must live in `s`, never in a variable up here.
-- state: extra remembered numbers. input(spec, s, i, c): edit the driver's input `i`. assist(spec, s, i, c): return extra change in velocity, extra change in spin.
-- All numbers live in spec.cinematic (vehicles/Cinematic.luau).
local abs, clamp, sign, rad, max, min = math.abs, math.clamp, math.sign, math.rad, math.max, math.min
local Style = { state = {} }

-- Rear tyres that are already sliding lose some throttle, so power-on slides stay slow and catchable.
function Style.input(spec, s, i, c)
	local P = spec.cinematic
	if i.hand == 1 or c.vf < 3 then return end
	i.throttle *= 1 - P.cut * clamp((abs(c.rearSlip) - rad(P.cutFrom)) / rad(P.cutRange), 0, 1)
end

-- Helpers that keep the big soft car from spinning: the slide governor swings a tail that has come out back toward the velocity,
-- the turn-rate cap damps a car that rotates faster than its tyres can turn it, and the settle damper stops a sway at speed.
-- The handbrake lifts the first two so a deliberate 180 still works, and kicks the tail the way you steer.
function Style.assist(spec, s, i, c)
	local P = spec.cinematic
	if c.count < 2 then return end
	local U = c.body.up
	local dw, roll = 0, nil
	if abs(c.vf) >= 3 then
		-- driving backwards after a spin: the tail is what should line up with the velocity. Flicking the wheel in reverse is a deliberate J-turn.
		local hand, dir = i.hand == 1, sign(c.vf)
		local free = hand or (c.vf < 0 and abs(i.steer) > .3)
		if hand and c.vf > 0 and c.speed > 6 and abs(c.yaw) < rad(P.kickMax) then dw -= i.steer * P.kick * clamp(c.speed / 12, 0, P.kickSpeed) * c.dt end
		local k = clamp((abs(c.beta) - rad(free and P.limitHand or P.limit)) / rad(P.range), 0, 1)
		dw -= dir * sign(c.beta) * k * P.pull * c.dt -- forward, beta>0 (sliding right) wants more right turn, and spin right is -up
		local over = abs(c.yaw) - P.yawG * 9.81 / max(c.speed, 6) * (free and P.handMul or 1)
		if over > 0 then dw += sign(c.yaw) * over * min(1, P.yawDamp * c.dt) end
		local err = c.yaw - c.vf * s.delta / (c.a + c.b + spec.under * c.vf * c.vf)
		if c.vf > 0 and c.yaw * err > 0 then
			local gate = 1 - clamp((abs(c.rearSlip) - rad(P.settleFrom)) / rad(P.settleRange), 0, 1)
			dw += err * min(1, P.settle * c.dt) * gate * clamp((c.vf - 8) / 10, 0, 1)
		end
	end
	-- tyres that dig in while the car slides sideways fast enough tip it over (tall soft saloon): only violent abuse gets here
	local fast = abs(c.vs) - P.trip
	if fast > 0 then roll = c.body.look * (sign(c.vs) * fast * P.tripGain * c.dt) end
	if dw ~= 0 or roll then return nil, U * dw + (roll or vector.create(0, 0, 0)) end
end

-- Extra tests, run like: tools/bin/lune.exe run tools/rig.luau Cinematic body potholes hslide jturn revturn limit floorit analog trail odd
local V, mag, dot = vector.create, vector.magnitude, vector.dot
local DRY = { grip = 1, drag = 1, rough = 0 }
local function wrap(a) return (a + 180) % 360 - 180 end
local function sec(x) return x and ("%.2f"):format(x) or "-" end

Style.tests = {
	-- squat on launch, dive and wallow when stopping hard
	body = function(car, run, flat, p)
		local c = car(flat) local hi = -9 run(c, flat, 3, function() hi = math.max(hi, c.pitch) return { t = 1 } end)
		p("body      launch squat %.1f deg nose up", hi)
		c = car(flat, 0, 0, 100 / 3.6) local lo, tStop, series = 0, nil, {}
		run(c, flat, 9, function()
			lo = math.min(lo, c.pitch)
			if c.vf < .3 and not tStop then tStop = c.t end
			if tStop then table.insert(series, c.pitch) end
			return tStop and {} or { b = 1 }
		end)
		local fin = series[#series] local swings, side, peak, last = 0, 0, 0, 0
		for k, v in series do -- a wallow is a swing past the final level of more than a third of a degree
			local d = v - fin
			if math.abs(d) > .3 then local sd = d > 0 and 1 or -1 if side ~= 0 and sd ~= side then swings += 1 end side = sd end
			if math.abs(d) > .3 then last = k / 60 end
		end
		p("          100-0 hard stop: nose dive %.1f deg, then %d soft wallows, steady %.1f s after stopping", lo, swings, last)
	end,
	-- handbrake + steering into a corner, let go, hold the throttle: should hold a lazy 25-45 degree slide
	hslide = function(car, run, flat, p)
		for _, v in { 50, 70, 90 } do for _, mode in { "hold", "centre" } do
			local c = car(flat, 0, 0, v / 3.6) run(c, flat, .4, { t = .5 })
			run(c, flat, .5, { s = 1, h = true, t = 0 })
			local lo, hi, inn, n, t0 = 999, 0, 0, 0, c.t
			run(c, flat, 3.5, function()
				local b = math.abs(c.beta) n += 1 lo = math.min(lo, b) hi = math.max(hi, b) if b >= 20 and b <= 50 then inn += 1 end
				return { s = mode == "hold" and 1 or 0, t = 1 }
			end)
			p("hslide    %2d km/h, hand .5 s + D, then W%s for 3.5 s: angle %.0f to %.0f, %.0f%% of time in 20-50, now %.0f km/h, heading %.0f%s", v, mode == "hold" and "+D" or " only", lo, hi, inn / n * 100, c.vf * 3.6, c.head, c.flipped and " FLIPPED" or "")
		end end
	end,
	-- handbrake 180: from speed, lift, steer + handbrake until the nose is round, release, floor it
	jturn = function(car, run, flat, p)
		for _, v in { 50, 60, 70 } do for _, sd in { 1, -1 } do
			local c = car(flat, 0, 0, v / 3.6) run(c, flat, .3, { t = .5 })
			local h0, turned, last, tHold, vsMax = c.head, 0, c.head, nil, 0
			local done = false
			run(c, flat, 1.8, function()
				turned += wrap(c.head - last) * sd last = c.head vsMax = math.max(vsMax, math.abs(dot(c.vel, c.R)))
				if turned > 110 then done = true end
				return done and { s = 0, t = 0 } or { s = sd, h = true, t = 0 }
			end)
			local release = c.t run(c, flat, 3, function() turned += wrap(c.head - last) * sd last = c.head return { s = -sd * .3, t = 1 } end)
			p("jturn     %2d km/h %s: turned %.0f deg, then %.0f km/h %s, heading %.0f off, peak sideways speed %.0f m/s", v, sd > 0 and "right" or "left", turned, math.abs(c.vf) * 3.6, c.vf > 0 and "forward" or "backward", math.abs(wrap(c.head - h0)), vsMax)
		end end
	end,
	-- potholes and kerbs: the body heaves but the car stays on its line
	potholes = function(car, run, flat, p)
		local S2 = .7071
		local worlds = {
			["12 cm pothole under the left wheels"] = function(x, z) if x < 0 and z < -30 and z > -31.6 then return -.12, V(0, 1, 0), DRY end return 0, V(0, 1, 0), DRY end,
			["10 cm kerb clipped by the right wheels"] = function(x, z)
				if x > .2 and z < -30 and z > -34 then
					if z > -30.1 then return (-30 - z) * 1, V(0, S2, S2), DRY end
					if z < -33.9 then return (z + 34) * 1, V(0, S2, -S2), DRY end
					return .1, V(0, 1, 0), DRY
				end
				return 0, V(0, 1, 0), DRY
			end,
		}
		for name, w in worlds do for _, v in { 50, 90, 130 } do
			local c = car(w, 0, 0, v / 3.6) run(c, w, .8, { t = .4 })
			local x0, lo, hi, rl, pt, t0 = c.pos.x, 9, -9, 0, 0, c.t
			run(c, w, 4, function() lo = math.min(lo, c.pos.y) hi = math.max(hi, c.pos.y) rl = math.max(rl, math.abs(c.roll)) pt = math.max(pt, math.abs(c.pitch)) return { t = .4 } end)
			p("potholes  %s at %3d: body heaves %.0f cm, rolls %.1f, pitches %.1f deg, ends %.1f m off line, heading %.1f deg off, %.1f deg/s", name, v, (hi - lo) * 100, rl, pt, c.pos.x - x0, c.head, c.yaw)
		end end
	end,
	-- the old complaint: full lock then floor it must give a slow slide, never a spin that ends up reversing
	floorit = function(car, run, flat, p)
		for _, v in { 25, 40, 60, 80 } do
			local c = car(flat, 0, 0, v / 3.6) local b, y, minVf = 0, 0, 99
			run(c, flat, 6, function() b = math.max(b, math.abs(c.beta)) y = math.max(y, math.abs(c.yaw)) minVf = math.min(minVf, c.vf) return { s = 1, t = 1 } end)
			p("floorit   full right + floor it from %2d km/h, 6 s: slide up to %.0f deg, fastest spin %.0f deg/s, ends %.0f km/h, lowest speed %.0f%s", v, b, y, c.vf * 3.6, minVf * 3.6, minVf < 0 and "  REVERSED" or "")
		end
	end,
	-- a gamepad stick instead of keys
	analog = function(car, run, flat, p)
		for _, v in { 50, 100, 150 } do for _, st in { .3, .6, 1 } do
			local c = car(flat, 0, 0, v / 3.6) local n, g, b = 0, 0, 0
			run(c, flat, 4, function() if c.t > 1.5 then n += 1 g += math.abs(c.lat) b = math.max(b, math.abs(c.beta)) end return { s = st, t = c.vf < v / 3.6 and .6 or .1, analog = true } end)
			p("analog    stick %.1f at %3d km/h: %.2f g, %.0f deg/s, lean %.1f, slide up to %.0f deg, %.0f km/h", st, v, g / n, c.yaw, c.roll, b, c.vf * 3.6)
		end end
	end,
	-- braking into a corner loads the nose and tightens the line
	trail = function(car, run, flat, p)
		for _, v in { 70, 110 } do for _, br in { 0, .3, .6 } do
			local c = car(flat, 0, 0, v / 3.6) run(c, flat, .3, { t = .3 })
			local b = 0 run(c, flat, 2, function() b = math.max(b, math.abs(c.beta)) return { s = .5, analog = true, b = br } end)
			p("trail     %3d km/h, half stick for 2 s with brake %.1f: turning %.1f deg/s, heading %.0f, %.0f km/h, slide up to %.0f", v, br, c.yaw, c.head, c.vf * 3.6, b)
		end end
	end,
	-- odd cases that must stay boring
	odd = function(car, run, flat, p)
		local c = car(flat, 0, 0, 190 / 3.6) local m = 0 run(c, flat, 4, function() m = math.max(m, math.abs(c.beta)) return { h = true } end)
		p("odd       handbrake alone at 190: slide up to %.0f deg, %.0f km/h after 4 s, turned %.0f deg%s", m, c.vf * 3.6, c.head, c.flipped and " FLIPPED" or "")
		c = car(flat) run(c, flat, 4, { s = 1, t = .6 }) p("          full lock + 60%% throttle from standstill, 4 s: moved %.1f m, turned %.0f deg, %.0f km/h", math.sqrt(c.pos.x ^ 2 + c.pos.z ^ 2), c.head, c.vf * 3.6)
		c = car(flat, 0, 0, 80 / 3.6) run(c, flat, 3, { t = 1, b = 1 }) p("          W and S together at 80, 3 s: %.0f km/h, heading %.1f", c.vf * 3.6, c.head)
		local ICE = { grip = .3, drag = 1, rough = 0 }
		local split = function(x) return 0, V(0, 1, 0), x < 0 and ICE or DRY end
		c = car(split, 0, 0, 100 / 3.6) run(c, split, 3, { b = 1 }) p("          full brake at 100 with the left wheels on ice: stops in %.0f m, heading %.0f deg, %.0f km/h left", -c.pos.z, c.head, c.vf * 3.6)
		c = car(split) run(c, split, 4, { t = 1 }) p("          floor it from standstill with the left wheels on ice: heading %.0f deg after %.0f m", c.head, -c.pos.z)
	end,
	-- reverse J-turn: reversing at speed, lift, flick the wheel, the nose swings round, then drive off
	revturn = function(car, run, flat, p, spec)
		for _, v in { 40, 55, 70 } do for _, sd in { 1, -1 } do
			local c = car(flat, 0, 0, 0) c.vel = V(0, 0, v / 3.6) c.s.gear = -1
			for k = 1, 4 do c.s["w" .. k] = -v / 3.6 / spec.wheels.radius end
			run(c, flat, 3, { b = 1 }) -- reverse up to speed (S is the throttle in reverse)
			c.vel = V(0, 0, v / 3.6) for k = 1, 4 do c.s["w" .. k] = -v / 3.6 / spec.wheels.radius end
			local h0, turned, last = c.head, 0, c.head
			run(c, flat, 2.5, function() turned -= wrap(c.head - last) * sd last = c.head return turned > 125 and { s = 0, b = 0 } or { s = sd, b = 0 } end)
			run(c, flat, 3, function() turned -= wrap(c.head - last) * sd last = c.head return { t = 1 } end)
			p("revturn   reversing at %2d km/h, flick %s: turned %.0f deg, then %.0f km/h %s, heading %.0f off", v, sd > 0 and "right" or "left", turned, math.abs(c.vf) * 3.6, c.vf > 0 and "forward" or "backward", math.abs(wrap(c.head - h0)))
		end end
	end,
	-- where does it roll over? hard flicks with the handbrake, and sideways landings. Normal hard driving must stay upright.
	limit = function(car, run, flat, p)
		local function flick(v, hand, t1, t2)
			local c = car(flat, 0, 0, v / 3.6) local m, sl = 0, 0
			run(c, flat, 5, function() m = math.max(m, math.abs(c.roll)) sl = math.max(sl, math.abs(dot(c.vel, c.R))) local k = c.t return { s = k < t1 and 1 or k < t1 + t2 and -1 or 0, h = hand and k > t1 and k < t1 + .4, t = .3 } end)
			return c.flipped and "FLIP" or ("%.0f(%.0f)"):format(m, sl)
		end
		local o = {}
		for _, v in { 80, 100, 120, 130, 140, 160 } do table.insert(o, ("%d: %s/%s"):format(v, flick(v, false, .5, .9), flick(v, true, .5, .9))) end
		p("limit     flick right-left, plain/with handbrake, lean in deg or FLIP: %s", table.concat(o, "  "))
		o = {}
		for _, vs in { 8, 12, 16, 20, 25, 30 } do
			local c = car(flat, 0, 0, 0) c.R, c.U = V(0, 0, 1), V(0, 1, 0) c.pos += V(0, .6, 0) c.vel = V(0, -1, vs)
			c.s.w1, c.s.w2, c.s.w3, c.s.w4 = 0, 0, 0, 0
			run(c, flat, 3, { t = 0 })
			table.insert(o, ("%d m/s: %s"):format(vs, c.flipped and "FLIP" or "ok"))
		end
		p("          sideways landing from .6 m drop (m/s sideways): %s", table.concat(o, "  "))
	end,
}

return Style
