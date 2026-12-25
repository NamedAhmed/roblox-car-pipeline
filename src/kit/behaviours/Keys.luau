-- Sim driving style. Hooks run inside the predicted simulation: anything that changes must live in `s`, never in a variable up here.
-- Only keyboard smoothing lives here (ramps for brake, throttle and steering, and a wider wheel range for counter-steering a slide).
-- With `analog` true none of it applies: pedals and wheel go straight through. It never steers or brakes for the driver.
local Style = { state = { bk = 0, tp = 0, ks = 0 } }
local clamp, abs, rad = math.clamp, math.abs, math.rad
local function toward(a, b, d) return a + clamp(b - a, -d, d) end

-- brake pressure for a key held for `t` seconds: quick rise to just under lock-up, then a slow creep past it
local function press(K, safe, t)
	local t1 = safe / K.brakeBuild
	return t < t1 and t * K.brakeBuild or math.min(1, safe + (t - t1) * K.brakeCreep)
end

function Style.input(spec, s, i, c)
	local K, dt = spec.Sim, c.dt
	if i.analog then
		s.bk, s.tp, s.ks = 0, i.throttle, i.steer
	else
		-- brake: hold time `bk` grows while held and drains 3x as fast when let go, so taps give partial pressure
		s.bk = i.brake > .05 and s.bk + dt or math.max(0, s.bk - dt * 3)
		local weight = spec.mass * 9.81 * spec.tyres.grip * spec.wheels.radius -- turning force the tyres can hold, all four together
		i.brake = press(K, clamp(K.brakeSafe * weight / spec.brakes.torque, .2, 1), s.bk) * clamp(s.bk * 8, 0, 1)
		-- throttle: quick rise to the level this gear can put down, then a slow creep to full
		local gear, d, W = math.max(1, s.gear), spec.drive, spec.wheels
		local safe = type(K.gasSafe) == "table" and (K.gasSafe[gear] or 1) -- a car may list its own, gear by gear
		if not safe then
			local top = 0
			for _, q in spec.engine.curve do top = math.max(top, q[2]) end
			local held = d == 1 and W.front * .85 or d == 0 and (1 - W.front) * 1.2 or 1 -- weight on the driven tyres while pulling away
			safe = clamp(K.gasSafe * weight * held / (top * (spec.power or 1) * spec.gears.ratio[gear] * spec.gears.final * .9), .25, 1)
		end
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

return Style
