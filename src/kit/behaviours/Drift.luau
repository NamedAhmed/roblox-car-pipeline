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

return Style
