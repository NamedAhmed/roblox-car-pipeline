--!native
--!optimize 2
-- The first car model: Simcade, Arcade, Sim and Cinematic run on it. One vehicle, one step. Pure maths: no Roblox objects, no clocks, no stored variables. Everything that changes lives in `s`,
-- so the server and every client get the same answer and Roblox can rewind it.
-- Units: metres, seconds, kilograms, newtons, radians. Car axes: right +X, up +Y, forward -Z. Steering right is positive.
local Core = {}
local dot, cross, mag, V = vector.dot, vector.cross, vector.magnitude, vector.create
local clamp, abs, sin, cos, atan2, sqrt, rad, exp, sign, max, min = math.clamp, math.abs, math.sin, math.cos, math.atan2, math.sqrt, math.rad, math.exp, math.sign, math.max, math.min
local ZERO, SUB, G = V(0, 0, 0), 4, 9.81

-- numbers that must be remembered between steps
Core.FIELDS = { "steer", "delta", "w1", "w2", "w3", "w4", "gear", "rpm", "shift", "gas", "boost", "h1", "h2", "h3", "h4", "upWas", "downWas" }

function Core.state(spec, style)
	local s = {}
	for _, k in Core.FIELDS do s[k] = 0 end
	s.gear, s.rpm, s.boost = 1, spec.engine.idle, spec.boost and spec.boost.start or 0
	for k = 1, 4 do s["h" .. k] = .7 end
	for k, v in style and style.state or {} do s[k] = v end
	return s
end

local function lerp(a, b, t) return a + (b - a) * t end
local function toward(a, b, d) return a + clamp(b - a, -d, d) end
Core.lerp, Core.toward = lerp, toward

function Core.torque(spec, rpm)
	local c = spec.engine.curve
	if rpm <= c[1][1] then return c[1][2] end
	for i = 2, #c do
		if rpm <= c[i][1] then return lerp(c[i - 1][2], c[i][2], (rpm - c[i - 1][1]) / (c[i][1] - c[i - 1][1])) end
	end
	return c[#c][2]
end

-- grip against slip: climbs to 1 at slip 1, then fades to `slide`. `snap` is how fast it fades
local function curve(k, slide, snap)
	if k < 1 then return k * (1.5 - .5 * k * k) end
	return slide + (1 - slide) * exp(-(k - 1) * snap)
end
Core.curve = curve

-- At full compression the bump stop must hold the body up even when the spring force is capped. Stops the closing speed at each wheel.
-- q.startX: how far that wheel was pressed in when the step began. q.r: its contact point from the centre of mass.
function Core.bumpStop(v, w, con, spec, R, U, L, dt)
	local I, M, travel = spec.inertia, spec.mass, spec.susp.travel
	for pass = 1, 3 do
		local changed = false
		for k = 1, 4 do
			local q = con[k]
			if not q.on then continue end
			local gap = (travel - q.startX) * dot(U, q.n)
			local minimum = -max(gap, 0) / dt + min(max(-gap, 0) * .2 / dt, 1)
			local closing = minimum - dot(v + cross(w, q.r), q.n)
			if closing <= 0 then continue end
			local torque = cross(q.r, q.n)
			local spin = R * (dot(torque, R) / I[1]) + U * (dot(torque, U) / I[2]) + L * (dot(torque, L) / I[3])
			local impulse = closing / (1 / M + dot(torque, spin))
			v += q.n * (impulse / M)
			w += spin * impulse
			changed = true
		end
		if not changed then break end
	end
	return v, w
end

-- standing still: rubber sticks. The slip formula fades to nothing near zero speed, so without this a stopped car creeps and shivers.
function Core.settle(v, w, con, count, dt)
	if count < 3 or mag(v) >= .5 or mag(w) >= .35 then return v, w end
	local n = ZERO
	for k = 1, 4 do if con[k].on then n += con[k].n end end
	n /= mag(n)
	if n.y <= .8 then return v, w end
	local rise = dot(v, n)
	local k = min(1, dt * 14) -- ease in over about a tenth of a second, then stick
	local flat = v - n * rise
	v = n * (abs(rise) < .004 and 0 or rise * .9) + (mag(flat) < .06 and ZERO or flat * (1 - k))
	w = mag(w) < .02 and ZERO or w * (1 - k)
	for q = 1, 4 do if con[q].on then con[q].spin *= 1 - k end end
	return v, w
end

-- spec: the car's Drive file. style: hooks { input(spec,s,i,c), assist(spec,s,i,c) -> dv, dw }. s: state table, changed in place.
-- b: { right, up, look, pos, vel, ang } of the centre of mass. inp: { throttle, brake, steer, hand, boost, up, down, analog }.
-- cast(origin, dir, length) -> distance, normal, surface  or nil. surface: { grip, drag, rough }.
-- Returns change in velocity and change in spin (own gravity included) and fills `out` for wheels, sound and tests.
function Core.step(spec, style, s, b, inp, cast, dt, out)
	local R, U, L, v, w = b.right, b.up, b.look, b.vel, b.ang
	local M, W = spec.mass, spec.wheels
	local vf, vs = dot(v, L), dot(v, R)
	local speed = mag(v)
	local base, track = W.base, W.track
	local a, bk = base * (1 - W.front), base * W.front -- W.front: share of weight on the front axle
	local hcg = spec.cg
	local i = { throttle = clamp(inp.throttle, 0, 1), brake = clamp(inp.brake, 0, 1), steer = clamp(inp.steer, -1, 1), hand = inp.hand and 1 or 0, boost = inp.boost, up = inp.up, down = inp.down, analog = inp.analog }
	local yaw0 = -dot(w, U)
	local rearSlip = vf > 3 and atan2(vs - bk * yaw0, vf) or 0 -- angle the rear tyres are really travelling at
	-- c.beta > 0: sliding toward the right. c.yaw > 0: turning right.
	local c = { vf = vf, vs = vs, speed = speed, beta = speed > 2 and atan2(vs, abs(vf)) or 0, yaw = yaw0, dt = dt, a = a, b = bk, body = b, rearSlip = rearSlip }
	if style and style.input then style.input(spec, s, i, c) end

	-- gears
	local g, E, B = spec.gears, spec.engine, spec.brakes
	local n, gas, brk = #g.ratio, i.throttle, i.brake
	s.shift = max(0, s.shift - dt)
	if g.manual then
		if i.up and s.upWas == 0 and s.shift == 0 then
			if s.gear < n and (s.gear > 0 or vf > -2) then s.gear = s.gear < 0 and 1 or s.gear + 1 s.shift = g.time end
		elseif i.down and s.downWas == 0 and s.shift == 0 then
			if s.gear > 1 then -- refuse a downshift that would over-rev the engine
				if abs(vf) / W.radius * g.ratio[s.gear - 1] * g.final * 9.549 < E.redline * 1.12 then s.gear -= 1 s.shift = g.time end
			elseif s.gear == 1 and vf < 2 then s.gear = -1 s.shift = g.time end
		end
	else
		if s.gear > 0 and brk > .05 and gas < .05 and vf < .6 then s.gear = -1
		elseif s.gear < 0 and gas > .05 and vf > -.6 then s.gear = 1 end
		if s.gear > 0 and s.shift == 0 then
			local road = max(vf, 0) / W.radius * g.final * 9.549
			if s.gear < n and road * g.ratio[s.gear] > g.up and gas > .05 then s.gear += 1 s.shift = g.time
			elseif s.gear > 1 and road * g.ratio[s.gear - 1] < g.down then s.gear -= 1 s.shift = g.time * .6 end
		end
		if s.gear < 0 then gas, brk = brk, gas end -- S drives backwards, W brakes
	end
	s.upWas, s.downWas = i.up and 1 or 0, i.down and 1 or 0
	local ratio = (s.gear < 0 and -g.reverse or g.ratio[max(1, s.gear)]) * g.final
	s.gas = toward(s.gas, gas, dt * (gas > s.gas and E.up or E.lift))

	-- steering
	local S = spec.steer
	local rate = (abs(i.steer) > .02 and (i.steer * s.steer < 0 and S.cross or S.attack) or S.release) * (i.analog and 1.8 or 1)
	s.steer = toward(s.steer, i.steer, rate * dt)
	local lock, mu0 = rad(S.lock), spec.tyres.grip
	local ideal = base * mu0 * G / max(vf * vf, 1) + spec.tyres.peakF * S.bite -- the most steering the front tyres can use
	local most = lerp(lock, min(lock, ideal), S.assist)
	local catch = S.catch * sign(rearSlip) * max(0, abs(rearSlip) - rad(S.catchFrom)) * clamp((vf - 3) / 5, 0, 1)
	local goal = clamp(sign(s.steer) * abs(s.steer) ^ S.curve * most + catch + ((spec.pull or 0) + (spec.wobble and spec.wobble * (sin(b.pos.x * 1.3) + sin(b.pos.z * 1.3)) * .5 or 0)) * clamp(abs(vf) / 8, 0, 1), -lock, lock)
	s.delta = toward(s.delta, goal, rad(S.speed) * dt)

	-- wheels: look down once, then solve springs and tyres in small slices
	local tyres, sus = spec.tyres, spec.susp
	local axleF, axleR = M * G * W.front / 2, M * G * (1 - W.front) / 2
	local wy = W.radius - hcg - (spec.ride or 0)
	local con, count = {}, 0
	for k = 1, 4 do
		local front, side = k < 3, k % 2 == 1 and -1 or 1
		local hub = R * (side * (front and track[1] or track[2]) / 2) + U * wy + L * (front and a or -bk)
		local up0 = .35
		local d, nrm, surf = cast(b.pos + hub + U * up0, -U, up0 + sus.droop + W.radius)
		local q = { k = k, front = front, x = -sus.droop, load = 0, on = false, slip = 0, kx = 0, ky = 0, surf = surf, stat = front and axleF or axleR }
		if d and dot(nrm, U) > .2 then
			count += 1
			q.on, q.n, q.x = true, nrm, up0 + W.radius - d
			q.startX = q.x
			q.r = hub + U * (up0 - d)
			local dir = front and L * cos(s.delta) + R * sin(s.delta) or L
			local f = dir - nrm * dot(dir, nrm) f /= mag(f)
			q.f, q.s = f, cross(f, nrm)
			q.spring = front and sus.spring[1] or sus.spring[2]
			q.x0 = q.stat / q.spring
			local heat = 1
			if spec.heat then local t = s["h" .. k] heat = 1 - spec.heat.cold * clamp(1 - t, 0, 1) - spec.heat.hot * clamp(t - 1.15, 0, 1) end
			q.mu = tyres.grip * (front and tyres.front or tyres.rear) * surf.grip * heat * (spec.flat and bit32.btest(spec.flat, 2 ^ (k - 1)) and .55 or 1)
		end
		q.spin = s["w" .. k]
		con[k] = q
	end
	c.count, c.con = count, con

	local bT, handT = brk * B.torque, i.hand * B.hand
	local drv = spec.drive -- share of power to the front axle
	local boost = 0
	if spec.boost then
		if i.boost and s.boost > 0 and s.gear > 0 then boost = 1 s.boost = max(0, s.boost - spec.boost.use * dt)
		elseif not i.boost then s.boost = min(1, s.boost + spec.boost.refill * dt) end
	end
	local h, v0, w0 = dt / SUB, v, w
	local Ix, Iy, Iz = spec.inertia[1], spec.inertia[2], spec.inertia[3] -- pitch, yaw, roll
	local riseS, riseL = U * (hcg * sus.antiRoll), U * (hcg * sus.antiDive)
	local peakX = tyres.peakX
	for _ = 1, SUB do
		local F, T = V(0, -M * (spec.gravity or G), 0), ZERO
		F -= v * (mag(v) * spec.aero.drag)
		if count > 0 then F -= U * (spec.aero.down * vf * vf) end
		if boost > 0 then F += L * (spec.boost.push * clamp(count / 2, 0, 1)) end
		-- engine: revs follow the driven wheels, through a clutch that slips when slow
		local wd = (con[1].spin + con[2].spin) * .5 * drv + (con[3].spin + con[4].spin) * .5 * (1 - drv)
		local road = abs(wd * ratio) * 9.549
		local free = lerp(E.idle, E.launch, s.gas)
		local want = max(free, road)
		if s.shift > 0 then want = max(E.idle, min(want, s.rpm)) end
		s.rpm += (want - s.rpm) * min(1, h * 25)
		local tq
		if s.shift > 0 then tq = 0
		elseif road > E.redline * 1.02 then tq = -E.drag * 2 -- rev limiter
		else tq = Core.torque(spec, want) * (spec.power or 1) * s.gas * (boost > 0 and spec.boost.torque or 1) - E.drag * (1 - s.gas) * clamp(road / E.redline * 1.4, 0, 1) end
		if tq < 0 then tq *= sign(wd * ratio) end
		local axle = tq * ratio * .9
		for k = 1, 4 do -- springs move first so left and right see the same moment
			local q = con[k]
			if q.on then q.vc = v + cross(w, q.r) q.xd = -dot(q.vc, q.n) q.x += q.xd * h end
		end
		for k = 1, 4 do
			local q = con[k]
			local front = q.front
			local part = front and drv or 1 - drv
			local inert = W.inertia + E.inertia * ratio * ratio * part * .5
			local share = axle * part * .5
			local Tb = bT * (front and B.bias or 1 - B.bias) * .5 + (front and 0 or handT * .5)
			if q.on then
				local other = con[k % 2 == 1 and k + 1 or k - 1]
				local Fz = q.spring * (q.x + q.x0) + (q.xd > 0 and sus.bump or sus.rebound) * q.xd + (front and sus.bar[1] or sus.bar[2]) * (q.x - other.x)
				if q.x > sus.travel then Fz += sus.stop * (q.x - sus.travel) end
				Fz = q.x + q.x0 < 0 and 0 or clamp(Fz, 0, q.stat * 7)
				q.load = Fz
				local vl, vt = dot(q.vc, q.f), dot(q.vc, q.s)
				local den = max(abs(vl), 1.5)
				local grip = q.mu * max(.5, 1 - tyres.loadSense * (Fz / q.stat - 1)) * Fz
				local ky = vt / den / (front and tyres.peakF or tyres.peakR)
				local kx = (q.spin * W.radius - vl) / den / peakX
				local kk = sqrt(kx * kx + ky * ky)
				local cv = curve(kk, tyres.slide, tyres.snap)
				local per = kk > 1e-4 and grip * cv / kk or grip * 1.5
				-- driver aids
				if B.abs > 0 and Tb > 0 and kx * sign(vl) < 0 and not (handT > 0 and not front) then Tb *= 1 - B.abs * clamp((abs(kx) - .85) * 4, 0, 1) end
				if share ~= 0 and kx * sign(share) > .8 then share *= 1 - spec.tc * clamp((abs(kx) - .8) * 2.5, 0, 1) end
				-- wheel spin, solved together with the tyre so it never rings
				local stiff = per * W.radius / (den * peakX)
				local Fx = per * kx
				local div = inert + h * W.radius * stiff
				local nw = q.spin + h * (share - Fx * W.radius - Fz * .012 * W.radius * q.surf.drag * clamp(q.spin, -1, 1)) / div
				local stopBy = h * Tb / div
				nw = abs(nw) <= stopBy and 0 or nw - sign(nw) * stopBy
				Fx = clamp(Fx + stiff * (nw - q.spin), -grip, grip)
				q.spin = nw
				local Fy = -per * ky
				local lim = Fz / G * abs(vt) / h -- never push harder than what stops the sideways motion
				Fy = clamp(Fy, -lim, lim)
				q.kx, q.ky, q.slip = kx, ky, kk
				local FL, FS, N = q.f * Fx, q.s * Fy, q.n * Fz
				F += FL + FS + N
				T += cross(q.r, N) + cross(q.r + riseL, FL) + cross(q.r + riseS, FS)
			else
				q.load, q.slip, q.kx, q.ky = 0, 0, 0, 0
				local nw = q.spin + h * share / inert
				local stopBy = h * (Tb + 2) / inert
				q.spin = clamp(abs(nw) <= stopBy and 0 or nw - sign(nw) * stopBy, -400, 400)
			end
		end
		for ax = 1, 3, 2 do -- limited slip: pull the pair together
			local p, q, lk = con[ax], con[ax + 1], spec.diff[ax == 1 and 1 or 2]
			if lk > 0 then local m, e = (p.spin + q.spin) * .5, lk * min(1, h * 60) p.spin += (m - p.spin) * e q.spin += (m - q.spin) * e end
		end
		v += F * (h / M)
		w += R * (dot(T, R) * h / Ix) + U * (dot(T, U) * h / Iy) + L * (dot(T, L) * h / Iz)
	end

	if gas < .03 and boost == 0 then v, w = Core.settle(v, w, con, count, dt) end
	-- stability help: nudge the turn rate toward what the steering asked for
	if spec.stability > 0 and count >= 2 and vf > 4 then
		local wish = clamp(vf * s.delta / (base + spec.under * vf * vf), -mu0 * G / vf, mu0 * G / vf)
		w += U * ((-dot(w, U) - wish) * min(1, spec.stability * 6 * dt) * (count / 4))
	end
	-- roll guard: arcade cars resist tipping, sim cars do not
	if spec.guard > 0 then
		local lean = -R.y -- > 0 when tipped right
		if count > 0 and count < 4 and U.y > .3 then w += L * ((-sign(lean) * max(0, abs(lean) - .12) * 14 - dot(w, L) * 3) * spec.guard * dt)
		elseif count == 0 then w -= (L * dot(w, L) + R * dot(w, R)) * min(1, spec.guard * 1.5 * dt) end
	end
	for k = 1, 4 do
		local q = con[k]
		s["w" .. k] = q.spin
		if spec.heat then
			local hk = "h" .. k
			local work = q.on and min(q.slip, 4) * min(speed, 40) / 40 * q.load / q.stat or 0
			s[hk] = clamp(s[hk] + (work * spec.heat.gain - (s[hk] - .35) * spec.heat.cool) * dt, 0, 2)
		end
	end
	if style and style.assist then
		c.v, c.w = v, w
		local ev, ew = style.assist(spec, s, i, c)
		if ev then v += ev end
		if ew then w += ew end
	end
	if out then out.con, out.count, out.beta, out.vf, out.input, out.boost, out.brake, out.rearSlip = con, count, c.beta, vf, i, boost, brk, rearSlip end
	v, w = Core.bumpStop(v, w, con, spec, R, U, L, dt)
	return v - v0, w - w0
end
return Core
