-- Arcade driving style. Hooks run inside the predicted simulation: anything that changes must live in `s`, never in a variable up here.
-- A drift is a held state. Real tyre physics runs first, then this takes over the flat-ground motion: it picks a slide angle from the
-- steering, turns the car's path at a rate that follows that angle, and keeps speed. Numbers live in spec.Arcade.
-- s.drifting: 1 while drifting. s.ang: nose angle off the travel direction (+ nose right = D drift). s.ref: speed to hold. s.t: seconds drifting.
-- s.ex: seconds with steering centred (drifting) or seconds left of the straightening (after). s.arm: window for D after a tap (+), brake press time (-).
-- s.hw: handbrake was down (adds 1) plus the boost shove building up (0 to .99).
local clamp, abs, sign, max, min, sqrt, atan2, rad, exp, cos, sin = math.clamp, math.abs, math.sign, math.max, math.min, math.sqrt, math.atan2, math.rad, math.exp, math.cos, math.sin
local dot, cross, mag, V3 = vector.dot, vector.cross, vector.magnitude, vector.create
local G, UP = 9.81, V3(0, 1, 0)

local Style = { state = { drifting = 0, ang = 0, angv = 0, ref = 0, t = 0, ex = 0, arm = 0, hw = 0 } }

local function lerp(a, b, t) return a + (b - a) * t end

-- how fast the path turns for a given slide angle: more angle bites harder
local function course(A, ang, speed, grip)
	local g = lerp(A.gLo, A.gHi, min(abs(ang) / rad(A.amax), 1) ^ A.gCurve) * (1 + A.gSpeed * clamp(speed / 70, 0, 1))
	return clamp(clamp(ang / rad(5), -1, 1) * g * G * grip / max(speed, A.vFloor), -A.maxTurn, A.maxTurn)
end

function Style.input(spec, s, i, c)
	local A = spec.Arcade
	c.hand0, c.brake0 = i.hand, i.brake
	-- above walking pace the handbrake only starts drifts; it never locks the rear wheels
	if i.hand == 1 and (s.drifting == 1 or s.ex > 0 or c.vf > A.minSpeed) then
		i.hand = 0
		if s.drifting == 0 then i.brake = max(i.brake, A.handBrake) end
	end
	if s.gear < 0 and c.vf < -A.reverse then i.brake = 0 end -- S is the gas in reverse
end

function Style.assist(spec, s, i, c)
	local A, dt = spec.Arcade, c.dt
	local b = c.body
	local R, U, L = b.right, b.up, b.look
	local count, v, w = c.count, c.v, c.w
	local vf0, vs0 = c.vf, c.vs
	local V0 = sqrt(vf0 * vf0 + vs0 * vs0)
	local st = s.steer
	local dv, dw

	-- a handbrake tap or a short brake tap arms the drift for a moment; D then starts it
	local ramp = s.hw % 1
	if c.hand0 == 1 and s.hw < 1 and s.arm >= 0 then s.arm = A.window end
	if c.brake0 > .5 and vf0 > A.minSpeed then
		if s.arm == 0 then s.arm = -dt
		elseif s.arm < 0 and s.arm > -1 then s.arm = (s.arm - dt < -A.tap) and -1 or s.arm - dt end
	elseif s.arm < 0 then s.arm = s.arm > -A.tap and A.window or 0
	elseif s.arm > 0 then s.arm = max(0, s.arm - dt) end
	if s.drifting == 1 and s.arm > 0 then s.arm = 0 end

	-- boost shove: builds up over a moment, fades near top speed
	ramp = clamp(ramp + (i.boost and s.boost > 0 and s.gear > 0 and 1 or -2.5) * dt / A.shoveRamp, 0, .99)
	s.hw = c.hand0 + ramp
	local shove = A.shove * ramp * clamp((A.shoveTop - V0) / (A.shoveTop * .12), 0, 1) * dt

	if s.drifting == 0 and s.arm > 0 and abs(st) > A.enter and vf0 > A.minSpeed and count >= 3 and s.gear > 0 then
		s.drifting, s.arm, s.t, s.ex, s.ref = 1, 0, 0, 0, V0
		s.angv = sign(st) * A.flick
	end
	if s.drifting == 1 then
		s.ex = abs(st) < A.dead and s.ex + dt or 0
		if s.ex > A.grace or V0 < A.minHold or s.arm == -1 or s.gear < 0 then s.drifting, s.ex = 0, A.exit end
	end

	local active = s.drifting == 1 or s.ex > 0
	local f = clamp((count - 1) / 2, 0, 1) -- how much of the ground is under us
	if active and f > 0 then
		local grip, n = 0, 0
		for k = 1, 4 do local q = c.con[k] if q.on then grip += q.surf.grip n += 1 end end
		grip = clamp(grip / max(n, 1), .25, 1.2)
		local ang, angv = s.ang, s.angv
		local goal, wn, zeta
		if s.drifting == 1 then
			local u = abs(st)
			-- biggest angle: shrinks a little at very high speed, and when you lift off the gas (calmer, wider arc)
			local amax = rad(A.amax) * (1 - A.fastCut * clamp((V0 - A.fastFrom) / (A.fastTo - A.fastFrom), 0, 1)) * lerp(A.lift, 1, clamp(s.gas, 0, 1))
			local shape = u < A.dead and rad(A.amin) * u / A.dead or lerp(rad(A.amin), amax, ((u - A.dead) / (1 - A.dead)) ^ A.curve)
			goal = sign(st) * shape
			wn = s.t < A.flickTime and A.wnIn or (goal * ang < 0 and A.wnSwing or A.wn)
			zeta = A.zeta
			s.t += dt
		else
			goal, wn, zeta = 0, A.wnOut, 1
			s.ex = max(0, s.ex - dt)
		end
		angv = clamp(angv + (wn * wn * (goal - ang) - 2 * zeta * wn * angv) * dt, -A.maxRate, A.maxRate)
		ang = clamp(ang + angv * dt, -rad(A.hard), rad(A.hard))
		s.ang, s.angv = ang, angv

		-- yaw: follow the path's turning plus the change in slide angle, and pull the real angle onto the wanted one
		local vf, vs = dot(v, L), dot(v, R)
		local Vp = sqrt(vf * vf + vs * vs)
		local angM = Vp > 4 and -atan2(vs, vf) or ang
		local wc = course(A, ang, V0, grip)
		local rT = clamp(wc + angv + A.kp * (ang - angM), -A.maxYaw, A.maxYaw)
		dw = -U * ((rT - (-dot(w, U))) * (1 - exp(-dt * A.yawK)) * f)

		-- path: turn the travel direction at wc, keep the speed
		local th = wc * dt
		local ct, sn = cos(th), sin(th)
		local vf1, vs1 = vf0 * ct - vs0 * sn, vf0 * sn + vs0 * ct
		local gas = i.throttle > .2
		if gas then s.ref = max(s.ref, V0) else s.ref = min(s.ref, V0) end
		local dV = Vp - V0
		local keep = i.boost and 1 or (gas and A.keep or A.coast)
		local Vt = V0 + (dV > 0 and dV or dV * (1 - keep)) + shove
		if gas and Vt < s.ref * A.floor then Vt = min(s.ref * A.floor, Vt + A.floorRate * dt) end
		local kv = 1 - exp(-dt * A.velK)
		local fx, fy = vf + kv * (vf1 - vf), vs + kv * (vs1 - vs)
		local fm = max(sqrt(fx * fx + fy * fy), 1e-3)
		fx, fy = fx / fm * Vt, fy / fm * Vt
		dv = (L * (fx - vf) + R * (fy - vs)) * f
		if s.drifting == 0 then -- shove forward on letting go, more after a long drift
			local d = A.pop * (.35 + .65 * clamp((s.t - .4) / 1.1, 0, 1)) + (s.t >= A.launchT and A.launch or 0)
			dv += L * (2 * d / A.exit * (s.ex / A.exit) * dt * f)
		end
		-- boost fills with angle and speed, and costs less while drifting
		if s.drifting == 1 then
			if i.boost then s.boost = min(1, s.boost + spec.boost.use * dt * A.boostSave)
			else s.boost = min(1, s.boost + A.fill * clamp((abs(ang) - rad(A.fillFrom)) / rad(A.fillSpan), 0, 1.2) * clamp(V0 / A.fillSpeed, .4, 1.4) * dt) end
		end
		if s.drifting == 0 and s.ex == 0 then s.ang, s.angv = 0, 0 end
	elseif not active then
		s.ang, s.angv = 0, 0
	end

	if shove > 0 and not active and count > 0 then dv = L * (shove * clamp(count / 2, 0, 1)) end

	-- in the air: level out so the landing is on the wheels
	if count == 0 then
		local want = cross(U, UP) * A.airK
		local m = mag(want)
		if m > A.airMax then want *= A.airMax / m end
		dw = (want - (w - U * dot(w, U))) * min(1, dt * A.airD)
	end
	return dv, dw
end

local function kmh(c) return vector.magnitude(c.vel) * 3.6 end
local D = vector.create
Style.tests = {
	-- tap handbrake, hold D and W for 5 s at several speeds
	drifts = function(car, run, flat, p)
		for _, v in { 45, 80, 150, 220, 280 } do
			local c = car(flat, 0, 0, v / 3.6) run(c, flat, .3, { t = 1 }) local v0 = kmh(c)
			run(c, flat, .15, { t = 1, s = 1, h = true })
			local lo, hi, vmin, n, on = 99, 0, 999, 0, 0
			run(c, flat, 5, function() if c.t > 1.5 then local b = math.abs(c.beta) lo, hi = math.min(lo, b), math.max(hi, b) vmin = math.min(vmin, kmh(c)) n += 1 on += c.s.drifting end return { t = 1, s = 1 } end)
			p("drifts    %3d km/h: angle %.0f-%.0f, lowest speed %.0f%% of entry, radius %.0f m, drifting %.0f%%, lean %.1f%s", v0, lo, hi, vmin / v0 * 100, kmh(c) / 3.6 / math.max(.01, math.rad(math.abs(c.yaw))), on / n * 100, c.roll, c.flipped and " FLIPPED" or "")
		end
	end,
	-- let go of D after 3 s: how long to straighten, what speed does it shoot to
	release = function(car, run, flat, p)
		for _, v in { 60, 120, 220 } do
			local c = car(flat, 0, 0, v / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, 3, { t = 1, s = 1 })
			local v1, t0, back, over = kmh(c), c.t, nil, 0
			run(c, flat, 2, function() if not back and math.abs(c.beta) < 3 then back = c.t - t0 elseif back then over = math.max(over, math.abs(c.beta)) end return { t = 1 } end)
			p("release   from %3d: left drift at %.0f km/h, angle under 3 deg after %s s (wobble after %.1f deg), then %.0f km/h 2 s later, drifting flag %d", v, v1, back and ("%.2f"):format(back) or "NEVER", over, kmh(c), c.s.drifting)
		end
		local c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, .9, { t = 1, s = 1 }) local a = kmh(c)
		run(c, flat, 3, { t = 1 })
		p("          short drift (1 s): %.0f km/h out, %.0f km/h 3 s later; long drift (3 s) needs t>=1.5 for the launch", a, kmh(c))
	end,
	-- steer across and back; analog steer sets the angle
	angle = function(car, run, flat, p)
		local o = {}
		for _, a in { .15, .3, .5, .75, 1 } do
			local c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = a, h = true, analog = true }) run(c, flat, 3, { t = 1, s = a, analog = true })
			table.insert(o, ("%.2f: %.0f deg"):format(a, math.abs(c.beta)))
		end
		p("angle     analog steer to slide angle at 100 km/h: %s", table.concat(o, " | "))
		local c = car(flat, 0, 0, 120 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, 2, { t = 1, s = 1 })
		local t0, hit, mx, flip = c.t, nil, 0, nil
		run(c, flat, 3, function() local b = c.beta mx = math.max(mx, math.abs(b)) if not hit and b > 20 then hit = c.t - t0 end return { t = 1, s = -1 } end)
		p("          swing to the other side at 120: crosses to +20 deg after %s s, biggest angle %.0f, speed %.0f%%, drifting %d", hit and ("%.2f"):format(hit) or "NEVER", mx, kmh(c) / 120 * 100, c.s.drifting)
		c = car(flat, 0, 0, 120 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, 2, { t = 1, s = 1 })
		local before = math.abs(c.beta) run(c, flat, .1, { t = 1, s = -1 }) local dip = math.abs(c.beta) run(c, flat, 1.5, { t = 1, s = 1 })
		p("          0.1 s tap of A during a D drift: %.0f -> %.0f deg, back to %.0f, still drifting %d", before, dip, math.abs(c.beta), c.s.drifting)
	end,
	-- brake tap instead of handbrake, and entry limits
	entry = function(car, run, flat, p)
		local c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 0, b = 1, s = 1 }) run(c, flat, .5, { t = 1, s = 1 })
		p("entry     brake tap + D at 100: drifting %d, angle %.0f", c.s.drifting, c.beta)
		c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, 1, { t = 0, b = 1, s = 1 })
		p("          braking 1 s with D (no tap): drifting %d", c.s.drifting)
		for _, v in { 35, 45 } do
			c = car(flat, 0, 0, v / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, .5, { t = 1, s = 1 })
			p("          handbrake + D at %d km/h: drifting %d", v, c.s.drifting)
		end
		for _, st in { 0, 1 } do
			c = car(flat, 0, 0, 200 / 3.6) run(c, flat, .3, { t = 1 }) local m = 0
			run(c, flat, 3, function() m = math.max(m, math.abs(c.beta)) return { t = 1, h = true, s = st } end)
			p("          handbrake held at 200%s for 3 s: drifting %d, worst angle %.0f, speed %.0f km/h", st == 1 and " with D" or "", c.s.drifting, m, kmh(c))
		end
		c = car(flat, 0, 0, 0) run(c, flat, 1.5, { h = true, s = 1, t = 1 }) p("          standstill, handbrake + full lock + gas 1.5 s: speed %.0f km/h, turned %.0f deg", kmh(c), c.head)
	end,
	-- boost: fills in a drift, drains, and a drift with boost
	boost = function(car, run, flat, p, spec)
		local c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) c.s.boost = 0 run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, 3, { t = 1, s = 1 })
		p("boost     3 s drift at 100 km/h fills to %.2f", c.s.boost)
		c = car(flat, 0, 0, 220 / 3.6) run(c, flat, .3, { t = 1 }) c.s.boost = 0 run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, 3, { t = 1, s = 1 })
		p("          3 s drift at 220 km/h fills to %.2f", c.s.boost)
		c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) c.s.boost = 1 local t0 = 0
		run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, 1, { t = 1, s = 1 }) local a = kmh(c)
		run(c, flat, 2, { t = 1, s = 1, n = true })
		p("          boost for 2 s inside a drift: %.0f -> %.0f km/h, angle %.0f, boost left %.2f, drifting %d", a, kmh(c), c.beta, c.s.boost, c.s.drifting)
		local old = spec.boost.use spec.boost.use = 0
		for _, v in { 0, 100, 200, 290 } do
			c = car(flat, 0, 0, v / 3.6) c.s.boost = 1 local t10
			run(c, flat, 25, function() if not t10 and kmh(c) > v + 100 then t10 = c.t end return { t = 1, n = true } end)
			p("          boost held from %3d km/h: %.0f km/h after 25 s, +100 km/h in %s s", v, kmh(c), t10 and ("%.1f"):format(t10) or "-")
		end
		spec.boost.use = old
	end,
	-- awkward situations
	odd = function(car, run, flat, p)
		local DRY = { grip = 1, drag = 1, rough = 0 }
		local ICE = { grip = .35, drag = 1, rough = 0 }
		local ice = function(_, z) return 0, D(0, 1, 0), z < -40 and ICE or DRY end
		local c = car(ice, 0, 0, 100 / 3.6) run(c, ice, .3, { t = 1 }) run(c, ice, .15, { t = 1, s = 1, h = true }) local m = 0
		run(c, ice, 4, function() m = math.max(m, math.abs(c.beta)) return { t = 1, s = 1 } end)
		p("odd       drift on ice from 100: angle %.0f, speed %.0f km/h, radius %.0f m", m, kmh(c), kmh(c) / 3.6 / math.max(.01, math.rad(math.abs(c.yaw))))
		local half = function(x, z) return 0, D(0, 1, 0), x < 0 and ICE or DRY end -- left wheels on ice
		c = car(half, 0, 0, 100 / 3.6) run(c, half, .3, { t = 1 }) run(c, half, .15, { t = 1, s = 1, h = true }) m = 0
		run(c, half, 3, function() m = math.max(m, math.abs(c.beta)) return { t = 1, s = 1 } end)
		p("          drift with one side on ice: angle up to %.0f, drifting %d", m, c.s.drifting)
		local bump = function(_, z) local on = z < -10 and 1 or 0 local n = D(0, 1, -.088 * math.cos(z * 2.2) * on) return .04 * math.sin(z * 2.2) * on, n / vector.magnitude(n), DRY end
		c = car(bump, 0, 0, 90 / 3.6) run(c, bump, .3, { t = 1 }) run(c, bump, .15, { t = 1, s = 1, h = true }) m = 0
		run(c, bump, 3, function() m = math.max(m, math.abs(c.roll)) return { t = 1, s = 1 } end)
		p("          drift over 8 cm bumps at 90: roll up to %.0f, angle %.0f, %s", m, c.beta, c.flipped and "FLIPPED" or "upright")
		local s12, k12 = math.sin(math.rad(12)), math.cos(math.rad(12))
		local hill = function(_, z) return -z * s12 / k12, D(0, k12, s12), DRY end
		c = car(hill, 0, 0, 100 / 3.6) run(c, hill, .3, { t = 1 }) run(c, hill, .15, { t = 1, s = 1, h = true }) run(c, hill, 3, { t = 1, s = 1 })
		p("          drift on a 12 degree slope: drifting %d, angle %.0f, %s", c.s.drifting, c.beta, c.flipped and "FLIPPED" or "upright")
		c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = 1, h = true, b = 1 }) run(c, flat, 3, { t = 1, b = 1, s = 1 })
		p("          W and S together with handbrake + D: drifting %d, speed %.0f km/h", c.s.drifting, kmh(c))
		c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, 1.5, { t = 1, s = 1 })
		run(c, flat, 3, { t = 0, s = 1 }) local a = kmh(c)
		p("          drift then lift off the gas for 3 s: drifting %d, angle %.0f, speed %.0f%% of start, radius %.0f m", c.s.drifting, c.beta, a / 100 * 100, kmh(c) / 3.6 / math.max(.01, math.rad(math.abs(c.yaw))))
		c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .3, { t = 1 }) run(c, flat, .15, { t = 1, s = 1, h = true }) run(c, flat, 1, { t = 1, s = 1 })
		run(c, flat, 3, { t = 1, s = 1, b = 1 })
		p("          brake held in a drift: drifting %d, speed %.0f km/h, angle %.0f", c.s.drifting, kmh(c), c.beta)
	end,
	-- jump and land: wheels first
	air = function(car, run, flat, p)
		local up = D(0, 1, .22) / vector.magnitude(D(0, 1, .22))
		local DRY = { grip = 1, drag = 1, rough = 0 }
		local world = function(_, z) if z < -30 and z > -40 then return (-30 - z) * .22, up, DRY end return 0, D(0, 1, 0), DRY end
		for _, mode in { "straight", "steering", "drifting" } do
			local c = car(world, 0, 0, 120 / 3.6) local was, land, rl, pt, air = false, nil, 0, 0, 0
			if mode == "drifting" then run(c, world, .5, { t = 1 }) run(c, world, .2, { t = 1, s = 1, h = true }) end
			run(c, world, 3.5, function()
				if c.out.count == 0 then was = true air += 1 / 60 end
				if was and c.out.count > 0 and not land then land = c.t rl, pt = c.roll, c.pitch end
				return { t = .5, s = mode == "straight" and 0 or (mode == "steering" and .6 or 1) }
			end)
			p("air       ramp at 120, %-8s: %.1f s airborne, at touchdown roll %.0f pitch %.0f, ends %s, drifting %d", mode, air, rl, pt, c.flipped and "FLIPPED" or "upright", c.s.drifting)
		end
	end,
}
return Style
