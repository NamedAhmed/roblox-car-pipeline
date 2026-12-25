--!native
--!optimize 2
-- The second car model, brought in from the Fury chassis. Same interface as Core: step(spec, hooks, s, b, inp, cast, dt, out) -> dv, dw.
-- Engine, clutch, tyres and springs are solved together in slices of 1/480 s. Everything that lasts longer than one step lives in `s`.
-- The feel numbers are in styles/Fury.luau (spec.fury). The car's own facts come from its row, so any car can wear this model.
local Core = require("./Core")
local Fury = {}
local V, dot, cross, mag = vector.create, vector.dot, vector.cross, vector.magnitude
local abs, max, min, sqrt, clamp, exp, rad, deg, atan2, sign, pi, sin, cos, tan, atan = math.abs, math.max, math.min, math.sqrt, math.clamp, math.exp, math.rad, math.deg, math.atan2, math.sign, math.pi, math.sin, math.cos, math.tan, math.atan
local STEP, G, ZERO, UP = 1 / 480, 9.81, V(0, 0, 0), V(0, 1, 0)

-- The first ten match Core, so sound, lamps and steering read any car the same way.
-- bits: gear keys held last step (1 up, 2 down) + 4 while a standing start is still loose. hands: smoothed steering. held: how long a slide has lasted.
-- a1-4: ABS release per wheel. l1-4: tyre lag per wheel. gF, gR: weight the links carry across each axle.
Fury.FIELDS = { "steer", "delta", "w1", "w2", "w3", "w4", "gear", "rpm", "shift", "gas", "bits", "turbo", "hold", "hands", "held", "dwell", "cut", "a1", "a2", "a3", "a4", "l1", "l2", "l3", "l4", "gF", "gR" }

function Fury.state(spec, hooks)
	local s = {}
	for _, k in Fury.FIELDS do s[k] = 0 end
	s.gear, s.rpm, s.bits = 1, spec.engine.idle, 4
	for k, v in hooks and hooks.state or {} do s[k] = v end
	return s
end

-- What follows from a car and its style, worked out once per spec. forget() after changing a number in place.
local tunes = setmetatable({}, { __mode = "k" }) :: any
function Fury.forget() table.clear(tunes) end
local function tuneOf(spec)
	local c = tunes[spec]
	if c then return c end
	c = table.clone(spec.fury)
	local E, W, B = spec.engine, spec.wheels, spec.brakes
	local m = spec.mass
	local g1, g2 = c.gripFront * spec.tyres.grip, c.gripRear * spec.tyres.grip
	c.gripFront, c.gripRear = g1, g2
	local peak = 0
	for _, p in E.curve do peak = max(peak, p[2]) end
	c.clutchTorque = c.clutch * peak
	c.launchRpm = c.launch * E.launch
	c.brake, c.handbrake = c.brake * B.torque, c.handbrake * B.hand
	c.downFront, c.downRear, c.roll, c.lockPreload = c.downFront * m, c.downRear * m, c.roll * m, c.lockPreload * m
	-- the first two gears are held back only as far as the car has power to waste
	local fs = spec.drive
	local hold = m * G * (fs * W.front * g1 + (1 - fs) * (1 - W.front) * g2)
	c.lowGearCut *= clamp(peak * spec.gears.ratio[1] * spec.gears.final / W.radius / hold - 1, 0, 1)
	c.boostShare = E.turbo or 0
	c.a, c.b = W.base * (1 - W.front), W.base * W.front
	local mean = (W.track[1] + W.track[2]) / 2
	local stiff = sqrt(spec.stiff or 1)
	c.wh = {}
	for i = 1, 4 do -- 1 front left, 2 front right, 3 rear left, 4 rear right
		local front = i <= 2
		local w = { front = front, x = (i % 2 == 1 and -.5 or .5) * W.track[front and 1 or 2], zz = front and -c.a or c.b }
		w.static = m * G * (front and W.front or 1 - W.front) / 2
		local om = 2 * pi * (front and c.springFront or c.springRear) * stiff
		w.k, w.cr = w.static / G * om * om, 2 * w.static / G * om
		w.bar = w.k * (front and c.barFront or c.barRear)
		w.sag = w.static / w.k
		w.rc = front and c.rollCentreFront or c.rollCentreRear
		w.track = W.track[front and 1 or 2]
		w.grip = (front and g1 or g2) * (spec.flat and bit32.btest(spec.flat, 2 ^ (i - 1)) and .55 or 1)
		c.wh[i] = w
	end
	-- Sideways lever: sized so the hardest corner this car can pull still leaves weight on the inside wheels.
	-- It scales every corner by the same amount, so lean always follows the tyres and never sits still at a stop.
	local worst = (g1 + g2) / 2 * 1.15 * spec.cg / (mean / 2)
	local most = worst < .75 and worst or .75 + .15 * (1 - exp(-(worst - .75) / .8))
	c.lever = 1 - c.tipGuard * (1 - most / worst)
	tunes[spec] = c
	return c
end
Fury.tune = tuneOf

local function autoGears(spec, s, throttle, vx, dt)
	if s.gear < 1 or s.shift > 0 then return end
	local g, E = spec.gears, spec.engine
	local r, red = spec.wheels.radius, E.redline
	local n, k = s.gear, abs(vx) / r * 30 / pi * g.final
	local slipping = abs((s.w3 + s.w4) / 2 * r - vx) > max(3, vx * .25) and spec.drive < 1
	s.hold = throttle < .3 and 1.5 or max(0, s.hold - dt) -- after a lift, stay in the gear that has the power
	local now = k * g.ratio[n]
	if n < #g.ratio and now > red * (.72 + .24 * throttle) and (s.hold <= 0 or now > red * .96 or (s.rpm > red * .98 and now > red * .86)) and not slipping then
		s.gear, s.shift = n + 1, g.time * spec.fury.shift
	elseif n > 1 then
		local want = n -- drop as far as the revs allow, so the power is there before you ask
		while want > 1 and k * g.ratio[want] < red * .52 and k * g.ratio[want - 1] < red * .86 do want -= 1 end
		if want < n then s.gear, s.shift = want, g.time * spec.fury.shift end
	end
end
local function keyGears(spec, s, i, vx)
	local g, n = spec.gears, s.gear
	local up, down = i.up and not bit32.btest(s.bits, 1), i.down and not bit32.btest(s.bits, 2)
	if s.shift > 0 then return end
	if up and n < #g.ratio and (n > 0 or vx > -2) then s.gear, s.shift = n < 0 and 1 or n + 1, g.time
	elseif down and n > 1 then
		if abs(vx) / spec.wheels.radius * g.ratio[n - 1] * g.final * 9.549 < spec.engine.redline * 1.12 then s.gear, s.shift = n - 1, g.time end
	elseif down and n == 1 and vx < 2 then s.gear, s.shift = -1, g.time end
end

function Fury.step(spec, hooks, s, b, inp, cast, dt, out)
	local c = tuneOf(spec)
	local H, E, g = c.wh, spec.engine, spec.gears
	local steps = max(1, math.ceil(dt / STEP - 1e-4))
	local h = dt / steps
	local m, r, cg, base = spec.mass, spec.wheels.radius, spec.cg, spec.wheels.base
	local Ip, Iy, Ir = spec.inertia[1], spec.inertia[2], spec.inertia[3]
	local X, Y, Z, v, w, p = b.right, b.up, -b.look, b.vel, b.ang, ZERO
	local v0, w0 = v, w
	local vx0, vs0 = -dot(v, Z), dot(v, X)
	local i = { throttle = clamp(inp.throttle, 0, 1), brake = clamp(inp.brake, 0, 1), steer = clamp(inp.steer, -1, 1), hand = inp.hand and 1 or 0, boost = inp.boost, up = inp.up, down = inp.down, analog = inp.analog }
	local yaw0 = -dot(w, Y)
	local rearSlip = vx0 > 3 and atan2(vs0 - c.b * yaw0, vx0) or 0
	local at0 = { vf = vx0, vs = vs0, speed = mag(v), beta = mag(v) > 2 and atan2(vs0, abs(vx0)) or 0, yaw = yaw0, dt = dt, a = c.a, b = c.b, body = b, rearSlip = rearSlip }
	if hooks and hooks.input then hooks.input(spec, s, i, at0) end
	local throttle, brake, hand = i.throttle, i.brake, i.hand

	-- gears
	local burn = bit32.btest(s.bits, 4)
	if g.manual then keyGears(spec, s, i, vx0)
	else
		if s.gear >= 0 and brake > .1 and throttle < .1 and vx0 < .6 then
			s.dwell += dt
			if s.dwell > .12 then s.gear, s.dwell = -1, 0 end
		elseif s.gear < 0 and throttle > .1 and vx0 > -1.5 then s.gear, s.dwell = 1, 0
		else s.dwell = 0 end
		if s.gear < 0 then throttle, brake = brake, throttle end -- S drives backwards, W brakes
		autoGears(spec, s, throttle, vx0, dt)
	end
	local ratio = (s.gear < 0 and -g.reverse or g.ratio[max(1, s.gear)]) * g.final

	-- wheels: look down once. The road under each tyre is a flat plane for this step
	if not out then out = {} end
	local W = out.furyCon
	if not W then W = { {}, {}, {}, {} } out.furyCon = W end
	local hub = r - cg - (spec.ride or 0)
	local up0, droop = .35, spec.susp.droop
	local top = UP
	for k = 1, 4 do
		local q, f = W[k], H[k]
		q.k, q.front, q.stat = k, f.front, f.static
		q.spin, q.lag, q.cut = s["w" .. k], s["l" .. k], s["a" .. k]
		local at = X * f.x + Y * hub + Z * f.zz
		local d, n, surf = cast(b.pos + at + Y * up0, -Y, up0 + r + droop + .6)
		q.road = d ~= nil and dot(Y, n) > .3
		q.n, q.surf = n or UP, surf
		if q.road then
			q.p, top = at - Y * (d - up0), n
			q.mu, q.drag = f.grip * surf.grip, (surf.drag - 1) * .012
		end
		local vl = -dot(v + cross(w, at - Y * r), Z)
		q.slip = (q.spin * r - vl) / max(abs(vl), 2.2)
		q.r = at - Y * r
		q.startX = q.road and r - dot(at - q.p, n) / dot(Y, n) or -droop
	end
	local W1, W2, W3, W4 = W[1], W[2], W[3], W[4]
	W1.geo, W2.geo, W3.geo, W4.geo = s.gF, -s.gF, s.gR, -s.gR

	local kmh = mag(v) * 3.6
	local wide = 1 + c.townSlide * max(0, 1 - kmh / c.gripFade) ^ 2 -- both ends move further before they let go at lower speeds, so the balance stays the same
	local peakF, peakR, peakSlip = tan(rad(c.peakFront * wide)), tan(rad(c.peakRear * wide)), c.peakSlip
	local muG = (c.gripFront + c.gripRear) / 2 * G
	-- Extra rear grip: most at walking pace, one smooth curve down to nothing, so slides only ever get smaller with speed.
	-- After a standing start part of the help stays away until the tyres hook up or you lift.
	if kmh < 3 then burn = true elseif throttle < .3 or kmh > 70 or (kmh > 12 and max(W3.slip, W4.slip) < peakSlip * 1.3) then burn = false end
	local loosen0 = burn and c.launchSlip or 0
	local extra = 1 + c.gripTown * (1 - min(kmh / c.gripFade, 1) ^ 2) * (1 - loosen0)
	local tcEarly = clamp((abs(vx0) - c.tcRoll) / 1.5, 0, 1) * (1 - loosen0)
	local fs = spec.drive
	local lock, power = rad(c.steerMax), (spec.power or 1) * ((s.gear == 1 or s.gear == 2) and 1 - c.lowGearCut or 1)
	local bent = ((spec.pull or 0) + (spec.wobble and spec.wobble * (sin(b.pos.x * 1.3) + sin(b.pos.z * 1.3)) * .5 or 0)) * clamp(abs(vx0) / 8, 0, 1)
	local drag, downF, downR = spec.aero.drag, c.downFront, c.downRear
	local cur, hands, turbo, rpm, tcCut, held, shift, delta = s.steer, s.hands, s.turbo, s.rpm, s.cut, s.held, s.shift, s.delta
	local steer, smooth = i.steer, max(c.steerSmooth, 1e-3)
	local kAbs, kTc, onset, relax = 1 - exp(-h / .012), 1 - exp(-h / .02), c.onset, max(c.relax, .01)
	local turboUp, turboDown = 1 - exp(-h / c.spoolUp), 1 - exp(-h / c.spoolDown)
	local Je = E.inertia
	local rack = i.analog and 1.8 or 1

	for _ = 1, steps do
		local f = -Z
		local vx, vy = dot(v, f), dot(v, X)
		local speed = mag(v)

		-- Steering. Full lock asks for the tyre's limit at this speed, so it is useful at 20 and at 200.
		local rate = ((cur * steer < 0 and c.steerCross) or (abs(steer) >= abs(cur) and c.steerIn or c.steerBack)) * rack * h
		cur += clamp(steer - cur, -rate, rate)
		hands += (cur - hands) * (1 - exp(-h * (1 + 10 * max(0, abs(cur - hands) - .6) + 8 * clamp(-steer * hands, 0, 1)) / smooth)) -- rounds off light inputs, stays out of the way of a full reversal
		local fast = clamp((abs(vx) - 14) / 28, 0, 1)
		local small = (1 - min(abs(hands), 1)) * fast -- 1 for a touch of steering at speed, 0 at full lock
		local beta = speed > 3 and vx > 0 and atan2(vy, max(vx, .1)) or 0 -- positive: travelling to the right of the nose
		local slide = abs(deg(beta))
		local limit = min(lock, atan(base * muG / max(vx * vx, 1)) + rad(c.peakFront * wide) * c.steerReach)
		local loose = clamp((slide - c.catchFrom) / 5, 0, 1) -- no help inside the angle a gripping car uses, or every flick gets pulled back to centre
		local help = beta * loose * loose * (3 - 2 * loose) * c.catch
		local room = hands * beta > 0 and min(abs(beta), lock) * (1 - c.catch) or 0 -- steering into a slide gets extra reach
		local cmd = hands * (1 + c.smallSteer * fast) / (1 + c.smallSteer * fast * abs(hands)) * (limit + room)
		delta = clamp(cmd + help + bent, -lock, lock)
		local deltaR = cmd * (c.rearSteer + (c.nudge - c.rearSteer) * small) * fast -- all four wheels point the same way, so the car steps sideways

		-- Engine
		local want = throttle * clamp((rpm - 1200) / 2000, 0, 1)
		turbo += (want - turbo) * (want > turbo and turboUp or turboDown)
		shift = max(0, shift - h)
		local thr = throttle * (1 - tcCut) * (shift > 0 and .15 or 1)
		if rpm > E.redline then thr = 0 end
		if rpm < E.idle then thr = max(thr, clamp((E.idle - rpm) / 200, 0, .35)) end
		local Te = Core.torque(spec, rpm) * power * (1 - c.boostShare + c.boostShare * turbo) * thr
		if rpm > E.idle then Te -= E.drag * (.35 + .65 * rpm / E.redline) * (1 - thr) end

		local F, M, tip = V(0, -m * (spec.gravity or G), 0) - v * (speed * drag), ZERO, ZERO
		if speed > .5 then F -= v * (c.roll / speed) end

		-- How far the road pushes each wheel up
		for k = 1, 4 do
			local q, t = W[k], H[k]
			q.at = X * t.x + Y * hub + Z * t.zz
			q.x, q.on = -droop, false
			if q.road then
				local rise = dot(Y, q.n)
				if rise > .3 then
					local comp = r - dot(p + q.at - q.p, q.n) / rise
					if comp > -droop then q.on, q.x = true, comp end
				end
			end
		end

		local spinF, spinR = (W1.spin + W2.spin) / 2, (W3.spin + W4.spin) / 2
		for k = 1, 4 do
			local q, t = W[k], H[k]
			local sec, Fx = 0, 0
			if q.on then
				local n, rel = q.n, q.at - Y * r
				local pv = v + cross(w, rel)
				local rise = -dot(pv, n) -- comes from the body's own movement only, so a sharp step never kicks the damper
				local spring = clamp(t.k * (t.sag + q.x) + t.bar * (q.x - W[k % 2 == 1 and k + 1 or k - 1].x), 0, t.static * c.maxPush)
				local damper = t.cr * rise * (rise > 0 and c.dampBump or c.dampRebound)
				if rise > 0 and q.x > spec.susp.travel * .6 then damper += t.cr * rise * 1.6 end -- bump stop, for landings
				local push = clamp(spring + damper, 0, t.static * 7)
				local N = max(0, push + q.geo + (q.front and downF or downR) * vx * vx / 2)
				q.load = N
				F += n * push
				M += cross(q.at, n * push)

				-- Tyre: one curve for sideways and forward slip together, so power uses up cornering grip
				local d = q.front and delta or deltaR
				local wf = f * cos(d) + X * sin(d)
				wf -= n * dot(wf, n)
				wf /= mag(wf)
				local wr = cross(wf, n)
				local lx, ly = dot(pv, wf), dot(pv, wr)
				local ref = max(abs(lx), 2.2)
				local sx, sy = (q.spin * r - lx) / ref, -ly / ref
				local nx, ny = sx / peakSlip, sy / (q.front and peakF or peakR)
				q.lag += (ny - q.lag) * (1 - exp(-h * max(abs(lx), 4) * (1 + 3 * min(abs(ny), 2)) / relax)) -- the tyre has to roll a little before it pushes. Gone by the limit.
				q.kx, q.ky, q.slip, q.sy = nx, -ny, sx, sy
				ny = q.lag
				local s2 = sqrt(nx * nx + ny * ny)
				local shape = s2 < 1 and s2 * (onset + s2 * (3 - 2 * onset + s2 * (onset - 2))) or c.slideGrip + (1 - c.slideGrip) / (1 + ((s2 - 1) / c.breakaway) ^ 2)
				local mu = (q.front and q.mu or q.mu * extra) * (1 - c.loadLoss * clamp(N / t.static - 1, -.8, 2.5))
				local kk = s2 > 1e-6 and mu * N * shape / s2 or 0
				Fx = kk * nx
				local Fy = kk * ny
				q.lat, q.over = Fy, s2
				sec = kk / peakSlip / ref -- how fast force builds with wheel speed, keeps the spin steady
				F += wf * Fx + wr * Fy
				if q.drag > 0 then F -= wf * (N * q.drag * clamp(lx, -1, 1)) end -- grass and sand hold the car back
				local low = n * dot(rel, n)
				M += cross(rel - low, wr * Fy)
				tip += cross(low + n * t.rc, wr * Fy)
				top = n
				M += cross(rel + n * (cg * c.antiPitch), wf * Fx)
			else
				q.load, q.over, q.sy, q.lat, q.lag, q.kx, q.ky, q.slip = 0, 0, 0, 0, 0, 0, 0, 0
			end
			q.eff = spec.wheels.inertia + h * r * r * sec
			q.T = -Fx * r
		end
		-- the part of the weight the links carry across at once. The springs bring the rest later.
		W1.geo = (W1.lat + W2.lat) * H[1].rc / H[1].track
		W3.geo = (W3.lat + W4.lat) * H[3].rc / H[3].track
		W2.geo, W4.geo = -W1.geo, -W3.geo

		-- Last resort for kerbs and landings: inside tyres nearly empty, so the tyres stop levering the car over
		tip *= c.lever
		local left, right = W1.load + W3.load, W2.load + W4.load
		local over = (left - right) / max(left + right, 1) -- positive: leaning on the left
		if over * dot(tip, Z) > 0 then
			local e = clamp((abs(over) - .88) / .1, 0, 1)
			tip *= 1 - c.tipGuard * e * e * (3 - 2 * e)
		end
		M += tip
		local axis = cross(Y, top)
		local lean = math.asin(min(mag(axis), 1))
		if c.tipGuard > 0 and lean > .2618 and dot(Y, top) > .2 then -- past anything a road does to it: pushed back down on its wheels
			local a = axis / mag(axis)
			M += a * (c.tipGuard * (90 * Ir * (lean - .2618) - 12 * Ir * min(dot(w, a), 0)))
		end

		-- Clutch: engine and wheels solved together so it cannot shake
		local we = rpm * pi / 30
		local wheels = (fs * spinF + (1 - fs) * spinR) * ratio
		-- the clutch foot: revs first, then bites, and lets go under the handbrake
		local press = max(clamp((rpm - E.idle * .9 - throttle * c.launchRpm) / 900, 0, 1), clamp((wheels * 30 / pi - 1300) / 1500, 0, 1)) * (1 - clamp(hand * 3 - .5, 0, 1))
		local eff = 0
		if fs > 0 then eff += (W1.eff + W2.eff) * (fs < 1 and fs or 1) end
		if fs < 1 then eff += (W3.eff + W4.eff) * (1 - fs) end
		local most = c.clutchTorque * press
		local tq = clamp(260 * (we - wheels + h * Te / Je) / (1 + h * 260 * (1 / Je + ratio * ratio / eff)), -most, most)
		we += h * (Te - tq) / Je
		rpm = clamp(we * 30 / pi, 0, E.redline * 1.06)

		-- Differentials: each wheel gets half, then the lock pulls the pair together
		local drive = tq * ratio
		for ax = 1, 3, 2 do
			local L, R = W[ax], W[ax + 1]
			local part = ax == 1 and fs or 1 - fs
			local share = drive * part
			local a, d = L.spin + h * (L.T + share / 2) / L.eff, R.spin + h * (R.T + share / 2) / R.eff
			if part > 0 then
				local hold = (c.lockPreload + abs(share) * (tq >= 0 and c.lockPower or c.lockCoast)) * h
				local move = clamp((a - d) / (1 / L.eff + 1 / R.eff), -hold, hold)
				a -= move / L.eff
				d += move / R.eff
			end
			L.next, R.next = a, d
		end
		if fs > 0 and fs < 1 then
			local fe, re, hold = W1.eff + W2.eff, W3.eff + W4.eff, abs(drive) * c.lockCentre * h
			local move = clamp(((W1.next + W2.next) / 2 - (W3.next + W4.next) / 2) / (1 / fe + 1 / re), -hold, hold)
			for k = 1, 4 do W[k].next += k <= 2 and -move / fe or move / re end
		end

		-- Brakes. In a slide they work the rear tyres, so they slow the car without straightening it
		local spinning = 0
		local loosen = clamp((slide - 4) / 6, 0, 1) * c.brakeSlide
		for k = 1, 4 do
			local q = W[k]
			local bt = brake * c.brake * (q.front and c.brakeFront * (1 - .5 * loosen) or (1 - c.brakeFront) * (1 + .6 * loosen))
			if c.abs > 0 and brake > 0 and abs(vx) > 2 and q.on then
				local edge = peakSlip * (q.front and 1.1 - .7 * loosen or 1.1 + 4 * loosen)
				q.cut += (clamp((-q.slip * sign(vx) - edge) / (peakSlip * .9), 0, 1) - q.cut) * kAbs
				bt *= 1 - q.cut * c.abs
			else q.cut = 0 end
			if not q.front then bt += hand * c.handbrake end
			local take = bt * h / q.eff
			q.spin = abs(q.next) <= take and 0 or q.next - sign(q.next) * take
			if (q.front and fs or 1 - fs) > 0 and q.on then spinning = max(spinning, q.slip * sign(ratio)) end
		end

		-- Traction control: leaves launches and held slides alone, keeps a gripping car gripping
		local cut = 0
		if c.tc > 0 and throttle > 0 then
			local rolling = max(tcEarly, clamp((abs(vx) - c.tcSpeed) / 4, 0, 1))
			local launch = (1 - rolling) * clamp(1.6 - 2.4 * abs(cur), 0, 1) -- a straight launch gets help, a turning one is yours to spin
			local sliding = clamp((slide - 7) / 6, 0, 1)
			held = slide > 6 and beta * held >= 0 and clamp(held + sign(beta) * h, -1, 1) or 0
			-- In the low gears power is only set free for a slide you hold, not for one passing through in a flick
			sliding *= 1 - clamp((220 - kmh) / 60, 0, 1) * (1 - clamp((abs(held) - .45) / .3, 0, 1))
			local A, B, pk = W3, W4, c.peakRear -- the harder the driven tyres work sideways, the less power they get
			if fs > .5 then A, B, pk = W1, W2, c.peakFront end
			local side = min(max(abs(deg(atan(A.sy))), abs(deg(atan(B.sy)))) / (pk * wide), 1.2)
			local allow = peakSlip * (.95 + 2.8 * sliding + .35 * launch) * (sliding > 0 and 1 or 1 - .45 * side) * (1 + c.tcLoose * max(0, 1 - kmh / 90)) -- lets the tail move more the slower you go
			cut = clamp((spinning - allow) / (peakSlip * .9), 0, 1) * max(rolling, launch) * c.tc
		end
		tcCut += (cut - tcCut) * kTc

		-- Move the body
		v += F * (h / m)
		local lx, ly, lz = dot(w, X), dot(w, Y), dot(w, Z)
		lx, ly, lz = lx + h * (dot(M, X) - (Ir - Iy) * ly * lz) / Ip, ly + h * (dot(M, Y) - (Ip - Ir) * lz * lx) / Iy, lz + h * (dot(M, Z) - (Iy - Ip) * lx * ly) / Ir
		w = X * lx + Y * ly + Z * lz
		if throttle < .02 and mag(v) < .25 and mag(w) < .15 and W1.on and W2.on and W3.on and W4.on then
			local k = 1 - min(1, h * 40) -- parked: comes to a dead stop and stays there
			v, w = V(v.x * k, v.y, v.z * k), V(w.x, w.y * k, w.z)
			for q = 1, 4 do W[q].spin = 0 end
		end
		p += v * h
		X += cross(w, X) * h
		Y += cross(w, Y) * h
		Y /= mag(Y)
		X -= Y * dot(X, Y)
		X /= mag(X)
		Z = cross(X, Y)
	end

	local count = 0
	for k = 1, 4 do
		local q = W[k]
		if q.on then count += 1 end
		q.wheelspin, q.slip = q.slip, sqrt(q.kx * q.kx + q.ky * q.ky) -- what skids, smoke and sound read: 1 is the limit, like Core
	end
	if throttle < .03 then v, w = Core.settle(v, w, W, count, dt) end
	s.steer, s.hands, s.turbo, s.rpm, s.cut, s.held, s.shift, s.delta = cur, hands, turbo, rpm, tcCut, held, shift, delta
	for k = 1, 4 do local q = W[k] s["w" .. k], s["l" .. k], s["a" .. k] = q.spin, q.lag, q.cut end
	s.gF, s.gR = W1.geo, W3.geo
	s.gas = Core.toward(s.gas, throttle, dt * (throttle > s.gas and E.up or E.lift))
	s.bits = (i.up and 1 or 0) + (i.down and 2 or 0) + (burn and 4 or 0)
	if hooks and hooks.assist then
		at0.count, at0.con, at0.v, at0.w = count, W, v, w
		local ev, ew = hooks.assist(spec, s, i, at0)
		if ev then v += ev end
		if ew then w += ew end
	end
	v, w = Core.bumpStop(v, w, W, spec, b.right, b.up, b.look, dt)
	out.con, out.count, out.beta, out.vf, out.input, out.boost, out.brake, out.rearSlip = W, count, at0.beta, vx0, i, 0, brake, rearSlip
	return v - v0, w - w0
end
return Fury
