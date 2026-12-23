-- Sim driving style. Hooks run inside the predicted simulation: anything that changes must live in `s`, never in a variable up here.
-- Only keyboard smoothing lives here (ramps for brake, throttle and steering, and a wider wheel range for counter-steering a slide).
-- With `analog` true none of it applies: pedals and wheel go straight through. It never steers or brakes for the driver.
local Style = { state = { bk = 0, tp = 0, ks = 0 } }
local clamp, abs, rad = math.clamp, math.abs, math.rad
local function toward(a, b, d) return a + clamp(b - a, -d, d) end

-- brake pressure for a key held for `t` seconds: quick rise to just under lock-up, then a slow creep past it
local function press(K, t)
	local t1 = K.brakeSafe / K.brakeBuild
	return t < t1 and t * K.brakeBuild or math.min(1, K.brakeSafe + (t - t1) * K.brakeCreep)
end

function Style.input(spec, s, i, c)
	local K, dt = spec.Sim, c.dt
	if i.analog then
		s.bk, s.tp, s.ks = 0, i.throttle, i.steer
	else
		-- brake: hold time `bk` grows while held and drains 3x as fast when let go, so taps give partial pressure
		s.bk = i.brake > .05 and s.bk + dt or math.max(0, s.bk - dt * 3)
		i.brake = press(K, s.bk) * clamp(s.bk * 8, 0, 1)
		-- throttle: quick rise to the level this gear can put down, then a slow creep to full
		local safe = K.gasSafe[math.max(1, s.gear)]
		local up = s.tp < safe and K.gasBuild or K.gasCreep
		s.tp = toward(s.tp, i.throttle, dt * (i.throttle > s.tp and up or K.gasLift))
		i.throttle = s.tp
		-- steering: slower to build at speed, quick to unwind
		local f = clamp((c.vf - K.keySpeed[1]) / (K.keySpeed[2] - K.keySpeed[1]), 0, 1)
		local rate = abs(i.steer) < .02 and K.keyRelease or i.steer * s.ks < 0 and K.keyCross or K.keyAttack[1] + (K.keyAttack[2] - K.keyAttack[1]) * f
		if i.steer * c.rearSlip > 0 and abs(c.rearSlip) > rad(K.counterFrom) then rate *= K.counterRate end -- flick into a slide
		s.ks = toward(s.ks, i.steer, rate * dt)
		i.steer = s.ks
	end
	-- counter-steer (keys and analog alike): widen the wheel range toward a slide so there is enough angle to catch it
	local slip = c.rearSlip
	if i.steer * slip > 0 and abs(slip) > rad(K.counterFrom) then
		local S, T = spec.steer, spec.tyres
		local most = math.min(rad(S.lock), spec.wheels.base * T.grip * 9.81 / math.max(c.vf * c.vf, 1) + T.peakF * S.bite)
		local want = math.min(rad(S.lock), K.counter * abs(slip) + rad(K.counterAdd))
		if want > most then i.steer *= 1 + ((want / most) ^ (1 / S.curve) - 1) * clamp((abs(slip) - rad(K.counterFrom)) / rad(3), 0, 1) end -- fades in over 3 deg
	end
end

-- extra tests for the rig (not used in the game)
local function warm(c, h) for k = 1, 4 do c.s["h" .. k] = h end return c end
local function hold(v, c) return math.clamp((v - c.vf) * .5 + .08, 0, .6) end -- gas that holds a speed
local function lockCount(c, lock) if c.vf > 5 then for k = 1, 4 do if c.s["w" .. k] == 0 then lock[k < 3 and 1 or 2] += 1 end end end end
local function avg(c) local s = 0 for k = 1, 4 do s += c.s["h" .. k] end return s / 4 end
Style.tests = {
	-- peak braking by pedal pressure (analog, so the key ramp is out of the way), warm tyres
	pedal = function(car, run, flat, p, spec)
		local o = {}
		for _, b in { .5, .55, .6, .65, .7, 1 } do
			local c = warm(car(flat, 0, 0, 100 / 3.6), 1) run(c, flat, .2, {})
			local z0, lock = c.pos.z, { 0, 0 }
			run(c, flat, 8, function() lockCount(c, lock) if c.vf < .4 then return false end return { b = b, analog = true } end)
			table.insert(o, ("%.2f: %.1f m (lock F%d R%d)"):format(b, z0 - c.pos.z, lock[1] / 2, lock[2] / 2))
		end
		p("pedal     100-0 on warm tyres by pedal: %s", table.concat(o, " | "))
		local c = warm(car(flat, 0, 0, 100 / 3.6), 1) run(c, flat, .2, {})
		local z0, lock, b = c.pos.z, { 0, 0 }, 0
		run(c, flat, 8, function() lockCount(c, lock) if c.vf < .4 then return false end -- a driver who backs off when the fronts lock
			local kx = math.max(math.abs(c.out.con[1].kx), math.abs(c.out.con[2].kx))
			b = math.clamp(b + (kx > 1.2 and -3 or 1.5) * (1 / 60), 0, 1) return { b = b, analog = true } end)
		p("          skilled (backs off at lock-up): %.1f m (lock F%d R%d)", z0 - c.pos.z, lock[1] / 2, lock[2] / 2)
		c = warm(car(flat, 0, 0, 100 / 3.6), 1) run(c, flat, .2, {}) z0, lock = c.pos.z, { 0, 0 }
		run(c, flat, 8, function() lockCount(c, lock) if c.vf < .4 then return false end return { b = 1 } end)
		p("          key held all the way: %.1f m (lock F%d R%d); key gets to just under lock-up in %.2f s", z0 - c.pos.z, lock[1] / 2, lock[2] / 2, spec.Sim.brakeSafe / spec.Sim.brakeBuild)
		for _, tap in { { .3, .15 }, { .5, .12 } } do
			c = warm(car(flat, 0, 0, 100 / 3.6), 1) run(c, flat, .2, {}) z0, lock = c.pos.z, { 0, 0 }
			local t0 = c.t
			run(c, flat, 8, function() lockCount(c, lock) if c.vf < .4 then return false end return { b = (c.t - t0) % (tap[1] + tap[2]) < tap[1] and 1 or 0 } end)
			p("          key pulsed %.2f on, %.2f off: %.1f m (lock F%d R%d)", tap[1], tap[2], z0 - c.pos.z, lock[1] / 2, lock[2] / 2)
		end
	end,
	-- grip by temperature, steady full lock
	warm = function(car, run, flat, p, spec)
		for _, h in { .7, 1, 1.5, 2 } do
			local o = {}
			for _, v in { 50, 100, 150 } do
				local c = warm(car(flat, 0, 0, v / 3.6), h) local n, sum = 0, 0
				run(c, flat, 4, function() if c.t > 1.5 then n += 1 sum += math.abs(c.lat) end return { s = 1, t = hold(v / 3.6, c), analog = true } end)
				table.insert(o, ("%d km/h %.2f g"):format(v, sum / n))
			end
			p("warm      tyre heat %.2f: %s", h, table.concat(o, ", "))
		end
	end,
	-- tyres warming over a lap-like drive: full lock at 100 and a gentle 60% lock; then a long sideways slide
	heat = function(car, run, flat, p, spec)
		for _, st in { 1, .6 } do
			local c, o = car(flat, 0, 0, 100 / 3.6), {}
			for sec = 10, 90, 10 do
				run(c, flat, 10, function() return { s = st, t = hold(100 / 3.6, c), analog = true } end)
				if sec % 20 == 10 or sec == 90 then table.insert(o, ("%ds %.2f"):format(sec, avg(c))) end
			end
			p("heat      circle at 100 km/h, %d%% lock, tyre heat (1 = best, above 1.15 loses grip): %s", st * 100, table.concat(o, ", "))
		end
		local c = car(flat, 0, 0, 80 / 3.6) local o = {}
		run(c, flat, .3, { t = 1 }) run(c, flat, .35, { s = 1, h = true, t = 1 })
		for sec = 5, 30, 5 do
			run(c, flat, 5, function() return { s = c.beta > 0 and 1 or -.4, t = .8, analog = true } end)
			if sec % 10 == 5 or sec == 30 then table.insert(o, ("%ds %.2f"):format(sec, avg(c))) end
		end
		p("          long sideways slide: heat %s, speed %.0f km/h", table.concat(o, ", "), c.vf * 3.6)
	end,
}
-- a driver with a reaction time: sees the slide angle `lag` seconds late
local function driver(lag, counter, lift)
	local hist, n, on = {}, math.floor(lag * 60 + .5), 0
	return function(c, base, trigger)
		table.insert(hist, c.beta) if #hist > n + 1 then table.remove(hist, 1) end
		local seen = hist[1]
		local i = { s = base.s, t = base.t, h = false, seen = seen }
		if math.abs(seen) > trigger then on = seen > 0 and 1 or -1 elseif math.abs(seen) < trigger * .4 or seen * on < 0 then on = 0 end
		if on ~= 0 then
			-- key taps: on 7 of every 12 frames
			if counter then i.s = (c.t * 60) % 12 < 7 and on or 0 end
			if lift then i.t = 0 end
		end
		return i
	end
end
Style.tests.catch = function(car, run, flat, p, spec)
	local names = { "no reaction", "lifts off", "counter-steers (key taps)", "lift + counter-steer (key taps)", "lift + counter-steer (analog wheel)" }
	for _, sc in { { v = 60, g = 2, s = 1, name = "full throttle at 60 in 2nd, full right" }, { v = 90, g = 3, s = 1, name = "full throttle at 90 in 3rd, full right" }, { v = 120, g = 4, s = 1, name = "full throttle at 120 in 4th, full right" } } do
		local o = {}
		for k = 1, 5 do
			local c = warm(car(flat, 0, 0, sc.v / 3.6), 1) c.s.gear = sc.g local m = 0
			local d = driver(.25, k >= 3, k == 2 or k >= 4)
			run(c, flat, .5, { s = sc.s, t = .25, analog = false })
			local t0, hd = c.t, c.head
			run(c, flat, 5, function()
				local i = d(c, { s = sc.s, t = c.t - t0 < .5 and .25 or 1 }, 9)
				if k == 5 then i.analog = true i.s = math.abs(i.seen) > 3 and math.clamp(i.seen / 14, -1, 1) or sc.s end
				m = math.max(m, math.abs(c.beta))
				return i
			end)
			table.insert(o, ("%s: worst %.0f deg, ends %.0f deg at %.0f km/h"):format(names[k], m, c.beta, c.vf * 3.6))
		end
		p("catch     %s -> %s", sc.name, table.concat(o, " | "))
	end
end
-- how long the driver has between the slide starting and a spin, and whether one key flick catches it
Style.tests.flick = function(car, run, flat, p, spec)
	for _, sc in { { v = 60, g = 2, name = "2nd at 60" }, { v = 90, g = 3, name = "3rd at 90" }, { v = 120, g = 4, name = "4th at 120" } } do
		local c = warm(car(flat, 0, 0, sc.v / 3.6), 1) c.s.gear = sc.g
		run(c, flat, .5, { s = 1, t = .25 })
		local t0, tA, tB = c.t, nil, nil
		run(c, flat, 4, function()
			local a = math.abs(c.beta)
			if a > 10 and not tA then tA = c.t end
			if a > 30 and not tB then tB = c.t return false end
			return { s = 1, t = c.t - t0 < .5 and .25 or 1 }
		end)
		local o = {}
		for _, d in { .06, .1, .15, .22 } do
			local c2 = warm(car(flat, 0, 0, sc.v / 3.6), 1) c2.s.gear = sc.g
			run(c2, flat, .5, { s = 1, t = .25 })
			local tt, trig, m = c2.t, nil, 0
			run(c2, flat, 4, function()
				m = math.max(m, math.abs(c2.beta))
				if not trig and math.abs(c2.beta) > 9 then trig = c2.t + .25 end -- reaction time
				local i = { s = 1, t = c2.t - tt < .5 and .25 or 1 }
				if trig and c2.t >= trig then i.t = 0 i.s = (c2.t < trig + d) and (c2.beta > 0 and 1 or -1) or 0 end
				return i
			end)
			table.insert(o, ("%.2f s tap: worst %.0f, ends %.0f"):format(d, m, c2.beta))
		end
		for _, cfg in { { 5, .2 }, { 7, .25 } } do -- holds the counter-steer key until the slide is nearly gone
			local c2 = warm(car(flat, 0, 0, sc.v / 3.6), 1) c2.s.gear = sc.g
			run(c2, flat, .5, { s = 1, t = .25 })
			local tt, m, on, hist = c2.t, 0, 0, {}
			run(c2, flat, 4, function()
				m = math.max(m, math.abs(c2.beta))
				table.insert(hist, c2.beta) if #hist > cfg[2] * 60 then table.remove(hist, 1) end
				local seen = hist[1]
				if math.abs(seen) > cfg[1] then on = seen > 0 and 1 or -1 elseif math.abs(seen) < 3 or seen * on < 0 then on = 0 end
				local i = { s = 1, t = c2.t - tt < .5 and .25 or 1 }
				if on ~= 0 then i.s = on i.t = 0 end
				return i
			end)
			table.insert(o, ("hold key from %d deg after %.2f s: worst %.0f, ends %.0f"):format(cfg[1], cfg[2], m, c2.beta))
		end
		p("flick     %s: slide goes 10 to 30 deg in %s s with no reaction. After a .25 s reaction, lift + one counter-steer key tap: %s", sc.name, tA and tB and ("%.2f"):format(tB - tA) or "never", table.concat(o, " | "))
	end
end
-- steady corner, then let off the gas or brake: how the car answers
Style.tests.liftoff = function(car, run, flat, p, spec)
	for _, v in { 100, 150 } do
		for _, st in { .35, .5, .7 } do
			local c = warm(car(flat, 0, 0, v / 3.6), 1)
			run(c, flat, 3, function() return { s = st, t = hold(v / 3.6, c), analog = true } end)
			local y0, b0, g0 = c.yaw, c.beta, c.lat
			local m, y1 = 0, 0
			run(c, flat, 1.5, function() m = math.max(m, math.abs(c.beta)) y1 = math.max(y1, c.yaw) return { s = st, t = 0, analog = true } end)
			local o = ("lift: turn %.0f -> %.0f deg/s, slide %.1f -> %.1f"):format(y0, y1, b0, m)
			c = warm(car(flat, 0, 0, v / 3.6), 1)
			run(c, flat, 3, function() return { s = st, t = hold(v / 3.6, c), analog = true } end)
			m, y1 = 0, 0
			run(c, flat, 1, function() m = math.max(m, math.abs(c.beta)) y1 = math.max(y1, c.yaw) return { s = st, b = .4, analog = true } end)
			p("liftoff   %3d km/h, steady %.1f g with %d%% lock: %s | trail-brake 40%%: turn -> %.0f deg/s, slide up to %.1f", v, g0, st * 100, o, y1, m)
		end
	end
end
-- 0-100 with a driver who feeds the throttle in to keep the rear tyres just under spin, and shifts at a given rev
Style.tests.launch2 = function(car, run, flat, p, spec)
	local function go(upAt, lateBy, slipTo)
		local c, g, t100, gas, worst, lost = car(flat), 0, nil, .4, 0, 0
		c.s.h3, c.s.h4 = 1, 1 c.s.h1, c.s.h2 = 1, 1
		local pend = nil
		run(c, flat, 8, function()
			if not t100 and c.vf >= 100 / 3.6 then t100 = c.t return false end
			local kx = c.out.con and math.max(c.out.con[3].kx, c.out.con[4].kx) or 0
			worst = math.max(worst, kx)
			gas = math.clamp(gas + (slipTo - kx) * .08, .3, 1)
			if c.vf > 6 and kx < slipTo then gas = math.min(1, gas + .02) end
			local i = { t = gas, manual = true, analog = true }
			if c.s.rpm > upAt and c.s.gear < 6 and c.s.shift == 0 then pend = pend or c.t + lateBy end
			if pend and c.t >= pend then i.up = true pend = nil lost += 1 end
			return i
		end)
		return t100
	end
	local o = {}
	for _, cfg in { { 7900, 0, "good shifts (7900 rpm)" }, { 7900, .3, "late by .3 s" }, { 7900, .7, "missed (bounces off the limiter .7 s)" }, { 6000, 0, "early (6000 rpm)" }, { 5000, 0, "lazy (5000 rpm)" } } do
		table.insert(o, ("%s %s s"):format(cfg[3], go(cfg[1], cfg[2], 1.1) and ("%.2f"):format(go(cfg[1], cfg[2], 1.1)) or "-"))
	end
	p("launch2   0-100 with a good launch (throttle held at the edge of wheelspin): %s", table.concat(o, " | "))
end
-- torque at the wheels in every gear at low revs: is anything dead?
Style.tests.lowrev = function(car, run, flat, p, spec)
	local o = {}
	for _, cfg in { { 1, 8 }, { 1, 15 }, { 1, 25 }, { 2, 25 }, { 2, 40 }, { 3, 40 }, { 4, 60 }, { 6, 80 } } do
		local c = car(flat, 0, 0, cfg[2] / 3.6) c.s.gear = cfg[1]
		for k = 1, 4 do c.s["h" .. k] = 1 end
		run(c, flat, .1, { t = 0, manual = true, analog = true })
		local v0, t0 = c.vf, c.t
		run(c, flat, .5, { t = 1, manual = true, analog = true })
		table.insert(o, ("gear %d at %d km/h (%.0f rpm): %.2f g"):format(cfg[1], cfg[2], c.s.rpm, (c.vf - v0) / (c.t - t0) / 9.81))
	end
	p("lowrev    full throttle pull: %s", table.concat(o, ", "))
	-- shifts: refused downshift, and a shift that is too early or late
	local c = car(flat, 0, 0, 200 / 3.6)
	for _ = 1, 5 do run(c, flat, .05, { t = .2, down = true, manual = true }) run(c, flat, .02, { t = .2, manual = true }) end
	p("          pressing down 5 times at 200 km/h: ends in gear %d (a downshift that would pass 9200 rpm is refused)", c.s.gear)
	c = car(flat, 0, 0, 15 / 3.6) run(c, flat, .1, {})
	local f = c.vf
	run(c, flat, 1, { t = 1, manual = true })
	p("          full throttle in 1st from 15 km/h: gains %.0f km/h in 1 s with no shift", (c.vf - f) * 3.6)
end
-- odd cases: nothing should blow up, buzz or creep
Style.tests.odd = function(car, run, flat, p, spec)
	local V = vector.create
	local c = car(flat, 0, 0, 200 / 3.6) run(c, flat, .3, { t = 1 })
	run(c, flat, 1, { h = true }) local b1 = c.beta run(c, flat, 3, { }) p("odd       handbrake held 1 s at 200: slide %.0f at the end, %.0f km/h, spin %.0f deg/s", b1, c.vf * 3.6, c.yaw)
	c = car(flat) run(c, flat, 4, { s = 1, t = 1 }) p("          full lock + full throttle from standstill 4 s: %.0f km/h, turning %.0f deg/s (a donut), tyre heat %.2f", c.vf * 3.6, c.yaw, (c.s.h3 + c.s.h4) / 2)
	c = car(flat, 0, 0, 80 / 3.6) run(c, flat, 3, { t = 1, b = 1 }) p("          W and S together at 80: %.0f km/h after 3 s, nothing odd: %s", c.vf * 3.6, c.flipped and "FLIPPED" or "ok")
	local ice = function(x, z) return 0, V(0, 1, 0), { grip = x > 0 and .3 or 1, drag = 1, rough = 0 } end -- one side on ice
	c = car(ice, -.6, 0, 80 / 3.6) run(c, ice, 2.5, { t = .4 }) p("          left wheels on tarmac, right on ice at 80, throttle: heading changed %.0f deg", c.head)
	c = car(flat, 0, 0, 60 / 3.6) run(c, flat, 3, { t = 0, b = 0 }) local d = c.pos.z c = car(flat) run(c, flat, 5, {}) p("          parked: creeps %.3f m in 5 s", math.abs(c.pos.z))
	local land = function(x, z) return 0, V(0, 1, 0), { grip = 1, drag = 1, rough = 0 } end
	c = car(land, 0, 0, 100 / 3.6) c.pos += V(0, 1.2, 0) c.ang = V(0, .5, 0) c.vel += V(3, 0, 0) run(c, land, 3, { t = .3 })
	p("          dropped 1.2 m while sliding sideways at 100: ends %s, %.0f km/h", c.flipped and "FLIPPED" or "upright", c.vf * 3.6)
end
-- can a driver with a wheel hold a slide? Corner at the limit, lift to start the tail moving, then steer and feather the gas to hold the angle
Style.tests.hold = function(car, run, flat, p, spec)
	for _, cfg in { { 12, 100 }, { 18, 100 }, { 25, 100 }, { 18, 130 } } do
		local c = warm(car(flat, 0, 0, cfg[2] / 3.6), 1)
		run(c, flat, 2.5, function() return { s = .8, t = hold(cfg[2] / 3.6, c), analog = true } end)
		local n, inn, m, t0, mx = 0, 0, 90, c.t, 0
		run(c, flat, 6, function()
			local a = math.abs(c.beta)
			local k = c.t - t0
			if k > 1.5 then n += 1 mx = math.max(mx, a) m = math.min(m, a) if a > cfg[1] * .6 and a < cfg[1] * 1.6 then inn += 1 end end
			-- steer toward the slide when it is too big, into the corner when it is too small; gas up to grow it, off to shrink it
			local err = (a - cfg[1]) / 10
			return { s = math.clamp(.8 - err - c.yaw * .004, -1, 1), t = k < .4 and 0 or math.clamp(.35 - err * .5, 0, 1), analog = true }
		end)
		p("hold      aim for %d deg at %d km/h with a wheel (lift to start, then steer and feather gas): %.0f%% of the time within %d to %d deg, range %.0f to %.0f, ends at %.0f km/h", cfg[1], cfg[2], inn / n * 100, cfg[1] * .6, cfg[1] * 1.6, m, mx, c.vf * 3.6)
	end
end
-- engine braking: lift in a corner in 4th, or lift and drop to 3rd or 2nd
Style.tests.downshift = function(car, run, flat, p, spec)
	local o = {}
	for _, g in { 4, 3, 2 } do
		local c = warm(car(flat, 0, 0, 100 / 3.6), 1) c.s.gear = 4
		run(c, flat, 3, function() return { s = .6, t = hold(100 / 3.6, c), analog = true, manual = true } end)
		local y0, m, y1 = c.yaw, 0, 0
		local steps = 4 - g
		for _ = 1, steps do run(c, flat, .02, { s = .6, t = 0, analog = true, down = true, manual = true }) run(c, flat, .02, { s = .6, t = 0, analog = true, manual = true }) end
		run(c, flat, 1.2, function() m = math.max(m, math.abs(c.beta)) y1 = math.max(y1, c.yaw) return { s = .6, t = 0, analog = true, manual = true } end)
		table.insert(o, ("lift in gear %d (%.0f rpm): turn %.0f -> %.0f deg/s, slide up to %.1f, %.0f km/h"):format(c.s.gear, c.s.rpm, y0, y1, m, c.vf * 3.6))
	end
	p("downshift %s", table.concat(o, " | "))
end
return Style
