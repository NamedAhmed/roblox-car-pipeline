-- Cinematic driving style. Hooks run inside the predicted simulation: anything that changes must live in `s`, never in a variable up here.
-- state: extra remembered numbers. input(spec, s, i, c): edit the driver's input `i`. assist(spec, s, i, c): return extra change in velocity, extra change in spin.
-- All numbers live in spec.cinematic (styles/Cinematic.luau).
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
	local fast = abs(c.vs) - P.trip * math.sqrt(spec.wheels.track[1] / spec.cg / P.tripShape)
	if fast > 0 then roll = c.body.look * (sign(c.vs) * fast * P.tripGain * c.dt) end
	if dw ~= 0 or roll then return nil, U * dw + (roll or vector.create(0, 0, 0)) end
end

return Style
