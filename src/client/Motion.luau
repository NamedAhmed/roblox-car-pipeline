-- What the driver feels: shake, weight and gamepad rumble worked out from what the car is really doing. Pure maths, tested by tools/test/motion.luau.
-- Works for any car with no extra data. A car's Config row may carry feel = { shake = { engine = 1.5 } } to turn one cause up or down.
local V, clamp, exp, noise = Vector3.new, math.clamp, math.exp, math.noise
local Motion = {}
-- Strengths, 1 = as designed, 0 = off. `on` is the master switch for all shake. Setting the player attribute NoShake does the same while playing.
Motion.FEEL = { on = true, shake = 1, weight = 1, swing = 1, hand = 1, zoom = 1, rumble = 1 }

-- One row per cause. c is what the car is doing now, see Motion.step.
-- hum(c): 0 to 1, keeps shaking while it lasts, at `hz`. kick(c): a push in metres a second (right, up, back), once, that swings out on a spring.
-- move: metres, turn: degrees, at full strength. low / high: gamepad motors at full strength.
Motion.CAUSES = {
	{ name = "road", hum = function(c) return clamp(c.speed / 65, 0, 1) ^ 1.6 end, hz = 9, move = .010, turn = .13, low = 0, high = .05 },
	{ name = "rough", hum = function(c) return clamp(c.rough * 2, 0, 1) * clamp(c.speed / 14, 0, 1) end, hz = 7, move = .035, turn = .42, low = .35, high = .15 },
	{ name = "bumps", hum = function(c) return clamp((c.bump - .12) / 1.1, 0, 1) end, hz = 8, move = .045, turn = .5, low = .5, high = .2 }, -- wheels being thrown up and down: kerbs, joints, sleepers
	{ name = "engine", hum = function(c) return clamp((c.rev - .7) / .3, 0, 1) * (.3 + .7 * c.gas) end, hz = 17, move = .005, turn = .09, low = 0, high = .22 },
	{ name = "boost", hum = function(c) return c.boost end, hz = 12, move = .012, turn = .16, low = .12, high = .2 },
	{ name = "slide", hum = function(c) return c.slide * clamp(c.speed / 12, 0, 1) end, hz = 11, move = .012, turn = .15, low = .28, high = .4 },
	{ name = "shift", kick = function(c) return c.shifted and V(0, -.06, .32) end, low = .25, high = .3 },
	{ name = "landing", kick = function(c) return c.landed > .8 and V(0, -math.min(c.landed, 9) * .34, 0) end, low = .9, high = .4 },
	{ name = "hit", kick = function(c) return c.hit.Magnitude > 0 and c.hit * (math.min(c.hit.Magnitude, 14) / c.hit.Magnitude * -.30) end, low = 1, high = .8 },
}

local function ease(rate, dt) return 1 - exp(-rate * dt) end
Motion.ease = ease
function Motion.new()
	return { t = 0, bump = 0, air = 0, fall = 0, p = V(), u = V(), g = V(), low = 0, high = 0, slide = 0, x = { 0, 0, 0, 0 } }
end
-- A spring solved exactly, so 30, 60 and 240 frames a second swing the same.
local W, Z = 2 * math.pi * 5.2, .3
local WD = W * math.sqrt(1 - Z * Z)
local function swing(m, dt)
	local e, c, s = exp(-Z * W * dt), math.cos(WD * dt), math.sin(WD * dt)
	local p, u = m.p, m.u
	m.p = (p * c + (u + p * (Z * W)) * (s / WD)) * e
	m.u = (u * c - (u * (Z * W) + p * (W * W)) * (s / WD)) * e
end

-- c in: cf, vel (m/s), x (4 wheel heights, m), droop, rev 0 to 1, gas, gear, boost, rough, slip. All but cf, vel and x may be left out.
-- c gets: speed, bump, landed, hit, shifted, slide. m keeps: g (right, up, forward in g), and gives back move, turn (radians), low, high.
function Motion.step(m, dt, c, mine)
	local F = Motion.FEEL
	local cf, vel = c.cf, c.vel
	m.t += dt
	c.rev, c.gas, c.boost, c.rough = c.rev or 0, c.gas or 0, c.boost or 0, c.rough or 0
	c.speed, c.landed, c.shifted, c.hit = vel.Magnitude, 0, false, V()
	local jumped = not m.vel or (cf.Position - m.pos).Magnitude > 3 + c.speed * 3.57 * dt * 2.5 -- put somewhere else, by R or by a script
	if jumped then m.soft, m.vel = vel, vel end
	-- weight: how hard the car pushes you, smoothed so physics steps between frames do not show
	m.soft += (vel - m.soft) * ease(10, dt)
	local g = cf:VectorToObjectSpace(vel - m.soft) * (10 / 9.81)
	g = V(g.X, g.Y, -g.Z)
	if g.Magnitude > 2 then g = g.Unit * 2 end
	m.g += (g - m.g) * ease(11, dt)
	-- a hit is a change of speed no tyre or brake could make
	local dv = vel - m.vel
	local over = dv.Magnitude - 1.3 - 22 * dt
	if over > 0 and not jumped then c.hit = cf:VectorToObjectSpace(dv.Unit * over) end
	m.vel, m.pos = vel, cf.Position
	local down, fast = 0, 0
	for n = 1, 4 do
		if c.x[n] > -(c.droop or .12) + .012 then down += 1 end
		fast += math.abs(c.x[n] - m.x[n]) m.x[n] = c.x[n]
	end
	fast = jumped and 0 or fast / 4 / math.max(dt, 1e-3)
	m.bump += (fast - m.bump) * ease(fast > m.bump and 30 or 7, dt)
	c.bump = m.bump
	if down == 0 then m.air += dt m.fall = -vel.Y elseif down >= 2 then if m.air > .12 and not jumped then c.landed = math.max(m.fall, 0) end m.air = 0 end
	if c.gear and m.gear and c.gear ~= m.gear and c.speed > 2 then c.shifted = true end
	m.gear = c.gear
	m.slide += (clamp(((c.slip or 0) - 1) * .5, 0, 1) - m.slide) * ease(8, dt)
	c.slide = m.slide

	local awake = clamp(math.max((c.speed - .4) / 2, c.gas * 2 - .4), 0, 1) -- a parked car is still
	local move, turn, low, high = V(), V(), 0, 0
	for n, q in Motion.CAUSES do
		local k = mine and mine[q.name] or 1
		if q.hum then
			local a = q.hum(c) * awake * k
			if a > .002 then
				local t, s = m.t * q.hz, n * 7.31
				move += V(noise(t, s), noise(t, s + 1.7), 0) * (a * q.move)
				turn += V(noise(t, s + 3.1), noise(t, s + 4.9) * .6, noise(t, s + 6.3) * .8) * (a * math.rad(q.turn))
				low += a * q.low high += a * q.high
			end
		else
			local push = q.kick(c)
			if push then
				m.u += push * k
				local a = clamp(push.Magnitude * .8, 0, 1) * k
				m.low, m.high = math.max(m.low, a * q.low), math.max(m.high, a * q.high)
			end
		end
	end
	swing(m, dt)
	m.low *= exp(-9 * dt) m.high *= exp(-12 * dt)
	local s = F.on and not c.quiet and F.shake * 1.6 or 0 -- noise() rarely passes .6
	local p = m.p * (F.on and not c.quiet and F.shake or 0)
	m.move = move * s + p
	m.turn = turn * s + V(p.Y * .55 - p.Z * .35, -p.X * .2, -p.X * .5)
	m.rumbleLow, m.rumbleHigh = clamp(math.max(low, m.low) * F.rumble, 0, 1), clamp(math.max(high, m.high) * F.rumble, 0, 1)
	-- the hand that holds the camera: slow, and only once the car moves
	local h, t = clamp((c.speed - .5) / 9, 0, 1) * F.hand * (F.on and not c.quiet and 1 or 0), m.t
	m.hand = V(noise(t * .45, 91) + noise(t * 1.3, 95) * .35, noise(t * .38, 93) + noise(t * 1.1, 97) * .35, noise(t * .3, 99) * .5) * (h * math.rad(.42))
	return m
end
return Motion
