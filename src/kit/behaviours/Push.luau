-- Simcade behaviour. Hooks run inside the predicted simulation: anything that changes must live in `s`, never in a variable up here.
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
return Style
