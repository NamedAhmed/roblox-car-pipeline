-- Simcade driving style. Hooks run inside the predicted simulation: anything that changes must live in `s`, never in a variable up here.
-- state: extra remembered numbers. input(spec, s, i, c): edit the driver's input `i`. assist(spec, s, i, c): return extra change in velocity, extra change in spin.
local Style = { state = {} }
local abs, clamp, rad = math.abs, math.clamp, math.rad

-- Once the tail is out, the driver's wheel angle is turned into a smaller request: how hard to push the nose.
-- The tyres still do the turning. The wheels are caught by Core's counter-steer (spec.steer.catch).
function Style.input(spec, s, i, c)
	local D = spec.simcade
	if i.brake > .3 and i.throttle > 0 and c.vf < 3 then i.throttle *= .2 end -- W+S together at a standstill: hold still
	-- calm at speed: the wheel moves slower the faster you go (never slower than D.calm per second)
	local r = clamp(D.calmRate - (c.vf - D.calmFrom) * D.calmSlope, D.calmMin, 99)
	if abs(i.steer) > abs(s.steer) or i.steer * s.steer < 0 then i.steer = s.steer + clamp(i.steer - s.steer, -r * c.dt, r * c.dt) end
	local k = clamp((abs(c.rearSlip) - rad(D.from)) / rad(D.span), 0, 1)
	if k > 0 then
		k = k * k * (3 - 2 * k)
		i.steer *= 1 + (D.drv - 1) * k
	end
end

Style.tests = {
	-- handbrake tap + D, then hold W+D, then let go of everything
	slide = function(car, run, flat, p)
		for _, v in { 70, 100, 140 } do
			local c = car(flat, 0, 0, v / 3.6) run(c, flat, .3, { t = 1 })
			local lo, hi, n, sum, spun = 999, 0, 0, 0, false
			run(c, flat, .3, { s = 1, h = true, t = 1 })
			run(c, flat, 3, function() local b = math.abs(c.beta) if c.t > 1.2 then n += 1 sum += b lo = math.min(lo, b) hi = math.max(hi, b) end if b > 100 then spun = true end return { s = 1, t = 1 } end)
			local v1, b1 = c.vf * 3.6, c.beta
			local rec
			local t0 = c.t
			run(c, flat, 3, function() if not rec and math.abs(c.beta) < 4 and math.abs(c.yaw) < 6 then rec = c.t - t0 end if math.abs(c.beta) > 100 then spun = true end return {} end)
			p("slide     tap handbrake+D at %3d, hold W+D 3 s: angle %.0f..%.0f (avg %.0f), %.0f km/h; let go: straight after %s s, ended %.0f deg%s", v, lo, hi, sum / n, v1, rec and ("%.1f"):format(rec) or "NEVER", c.beta, spun and "  SPUN" or "")
		end
	end,
	-- same slide on the other pedals: no throttle, half throttle, a stick at 60%, tapping A during it
	slideVariants = function(car, run, flat, p)
		local function go(label, first, hold, extra)
			local c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 })
			run(c, flat, .3, first)
			local lo, hi = 999, 0
			run(c, flat, 3, function() lo = math.min(lo, math.abs(c.beta)) hi = math.max(hi, math.abs(c.beta)) return type(hold) == "function" and hold(c) or hold end)
			local b1 = c.beta
			run(c, flat, 3, {})
			p("slides    %-28s angle %.0f..%.0f, %.0f km/h after 3 s; let go: ended %.0f deg turning %.0f deg/s", label, lo, hi, c.vf * 3.6, c.beta, c.yaw)
		end
		go("no throttle", { s = 1, h = true }, { s = 1 })
		go("half throttle", { s = 1, h = true, t = .5 }, { s = 1, t = .5 })
		go("stick 60%", { s = .6, h = true, t = 1, analog = true }, { s = .6, t = 1, analog = true })
		go("D then let go of D, keep W", { s = 1, h = true, t = 1 }, function(c) return { s = c.t < 1.5 and 1 or 0, t = 1 } end)
		go("D then A (opposite) held", { s = 1, h = true, t = 1 }, function(c) return { s = c.t < 1.3 and 1 or -1, t = 1 } end)
		go("handbrake kept down", { s = 1, h = true, t = 1 }, function() return { s = 1, h = true, t = 1 } end)
	end,
	-- steady corner then lift off / floor it
	cornering = function(car, run, flat, p)
		for _, v in { 80, 120 } do
			local c = car(flat, 0, 0, v / 3.6) run(c, flat, 2.5, { s = .55, t = .55, analog = true })
			local y0, b0 = c.yaw, c.beta
			local ymax, bmax = 0, 0
			run(c, flat, 1.2, function() ymax = math.max(ymax, c.yaw) bmax = math.max(bmax, math.abs(c.beta)) return { s = .55, analog = true } end)
			p("cornering lift off at %3d: turn rate %.1f -> peak %.1f deg/s (%+.0f%%), slide %.1f -> %.1f", v, y0, ymax, (ymax / y0 - 1) * 100, b0, bmax)
		end
		for _, v in { 50, 70, 90, 120 } do
			local c = car(flat, 0, 0, v / 3.6) run(c, flat, 1.5, { s = .6, t = .3, analog = true })
			local bmax, bend, y0 = 0, 0, c.yaw
			run(c, flat, 3, function() bmax = math.max(bmax, math.abs(c.beta)) return { s = .6, t = 1, analog = true } end)
			p("          full throttle on exit at %3d, wheel held: slide peaks %.0f deg, ends %.0f deg, turn rate %.0f -> %.0f deg/s, %.0f km/h", v, bmax, c.beta, y0, c.yaw, c.vf * 3.6)
			local c2 = c bmax = 0
			run(c2, flat, 1.5, function() bmax = math.max(bmax, math.abs(c2.beta)) return { t = 1 } end)
			p("          ...then wheel released, still full throttle: slide peaks %.0f deg, ends %.0f deg turning %.0f deg/s", bmax, c2.beta, c2.yaw)
		end
	end,
}
-- wheel and yaw must not buzz: count direction reversals bigger than a small step
Style.tests.buzz = function(car, run, flat, p)
	local function count(label, c, secs, drive)
		local pd, pdy, rev, revY = c.s.delta, 0, 0, 0
		local lastD, lastY = 0, c.yaw
		run(c, flat, secs, function()
			local d = c.s.delta - pd pd = c.s.delta
			if math.abs(d) > math.rad(.05) then if d * lastD < 0 then rev += 1 end lastD = d end
			local dy = c.yaw - lastY lastY = c.yaw
			if math.abs(dy) > .15 then if dy * pdy < 0 then revY += 1 end pdy = dy end
			return type(drive) == "function" and drive(c) or drive
		end)
		p("buzz      %-34s wheel reversals %d, yaw reversals %d", label, rev, revY)
	end
	count("slide 100 W+D 4 s", car(flat, 0, 0, 100 / 3.6), 4.5, function(c) return { s = 1, h = c.t > .3 and c.t < .6, t = 1 } end)
	count("slide held, letting go", car(flat, 0, 0, 100 / 3.6), 6, function(c) return { s = c.t < 3 and 1 or 0, h = c.t > .3 and c.t < .6, t = 1 } end)
	count("full lock, throttle from 40", car(flat, 0, 0, 40 / 3.6), 4, { s = 1, t = 1 })
	count("steady corner at 150", car(flat, 0, 0, 150 / 3.6), 4, { s = .5, t = .5, analog = true })
	count("straight at 250", car(flat, 0, 0, 250 / 3.6), 4, { t = 1 })
end

Style.tests.abuse = function(car, run, flat, p, spec)
	local V = vector.create
	local function heading(c) return math.abs(c.head) end
	-- handbrake held while steering at speed: should be able to spin, but only with effort
	for _, v in { 60, 120, 200 } do
		local c = car(flat, 0, 0, v / 3.6) local top, spun = 0, false
		run(c, flat, 3, function() top = math.max(top, math.abs(c.beta)) return { s = c.t < 1.5 and .6 or 0, h = c.t > .3 and c.t < 1.5, t = 1 } end)
		p("abuse     handbrake held 1.2 s with half steering at %3d: worst slide %.0f deg, heading ended %.0f off, %.0f km/h", v, top, math.abs(c.head), c.vf * 3.6)
	end
	-- the real abuse: handbrake down, full lock, throttle, for 2 s. Total turning counted from the yaw rate.
	for _, v in { 60, 100, 160 } do
		local c = car(flat, 0, 0, v / 3.6) local turned = 0
		run(c, flat, 4, function() turned += c.yaw / 60 return { s = 1, h = c.t > .3 and c.t < 2.3, t = 1 } end)
		p("          handbrake 2 s + full lock + throttle at %3d: turned %.0f deg in total, %.0f km/h at the end", v, turned, c.vf * 3.6)
	end
	-- handbrake tapped in a straight line at 200 then nothing
	local c = car(flat, 0, 0, 200 / 3.6) local top = 0
	run(c, flat, 3, function() top = math.max(top, math.abs(c.beta)) return { h = c.t > .2 and c.t < .5, t = 1 } end)
	p("          handbrake tap straight at 200: worst slide %.1f deg, ends %.1f", top, c.beta)
	-- mashing keys: full throttle, full lock, hold 3 s
	for _, v in { 40, 100, 180 } do
		c = car(flat, 0, 0, v / 3.6) top = 0
		run(c, flat, 3, function() top = math.max(top, math.abs(c.beta)) return { s = 1, t = 1 } end)
		p("          full throttle + full lock held 3 s from %3d: worst slide %.0f deg, %.0f km/h, %s", v, top, c.vf * 3.6, c.flipped and "FLIPPED" or "ok")
	end
	-- lift off with full lock at speed
	for _, v in { 100, 180 } do
		c = car(flat, 0, 0, v / 3.6) top = 0
		run(c, flat, .5, { s = 1, t = 1 }) run(c, flat, 3, function() top = math.max(top, math.abs(c.beta)) return { s = 1 } end)
		p("          lift + full lock held from %3d: worst slide %.0f deg, ends %.0f", v, top, c.beta)
	end
	-- standstill
	c = car(flat, 0, 0, 0) run(c, flat, 1, { s = 1, t = 1, b = 1 }) local m1 = math.sqrt(c.pos.x ^ 2 + c.pos.z ^ 2) run(c, flat, 9, { s = 1, t = 1, b = 1 })
	p("          standstill W+S together + full lock 3 s: moved %.2f m after 1 s, %.2f m after 10 s, turned %.0f deg, rpm %.0f", m1, math.sqrt(c.pos.x ^ 2 + c.pos.z ^ 2), math.abs(c.head), c.s.rpm)
	c = car(flat, 0, 0, 0) run(c, flat, 3, { s = 1 })
	p("          standstill full lock only: moved %.2f m", math.sqrt(c.pos.x ^ 2 + c.pos.z ^ 2))
	-- one side on ice
	local ice = function(x) if x > 0 then return 0, V(0, 1, 0), { grip = .35, drag = 1, rough = 0 } end return 0, V(0, 1, 0), { grip = 1, drag = 1, rough = 0 } end
	for _, v in { 60, 120 } do
		c = car(ice, 0, 0, v / 3.6) top = 0 local worst = 0
		run(c, ice, 3, function() top = math.max(top, math.abs(c.beta)) worst = math.max(worst, math.abs(c.yaw)) return { t = 1 } end)
		p("          right wheels on ice at %3d, floor it: worst slide %.0f deg, worst turn %.0f deg/s, ended %.0f off straight, %.0f km/h", v, top, worst, c.head, c.vf * 3.6)
		c = car(ice, 0, 0, v / 3.6) top = 0
		run(c, ice, 3, function() top = math.max(top, math.abs(c.beta)) return { b = 1 } end)
		p("          ...braking: worst slide %.0f deg, ended %.0f off straight, stopped in %.1f s", top, c.head, c.t)
	end
	-- landing a jump sideways
	local up = V(0, 1, .22) / vector.magnitude(V(0, 1, .22))
	local DRY = { grip = 1, drag = 1, rough = 0 }
	local ramp = function(_, z) if z < -30 and z > -40 then return (-30 - z) * .22, up, DRY end return 0, V(0, 1, 0), DRY end
	for _, spin in { 0, .8, 1.6, -1.6 } do
		for _, roll in { 0, .8 } do
			c = car(ramp, 0, 0, 100 / 3.6)
			local kicked
			run(c, ramp, 3.5, function()
				if c.out.count == 0 and not kicked and c.t > 1.4 then kicked = true c.ang += V(0, -spin, 0) + c.look * roll end
				return { t = .5 }
			end)
			p("          jump at 100, yaw kick %+.1f roll kick %.1f rad/s: %s, heading %.0f, slide %.0f, %.0f km/h", spin, roll, c.flipped and "FLIPPED" or "upright", c.head, c.beta, c.vf * 3.6)
		end
	end
end
return Style
