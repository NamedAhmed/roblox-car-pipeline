-- What a car sounds like, worked out from its own numbers: cylinders, size, revs, weight, turbo, exhaust. Two different cars can never get the same voice.
-- A car file may say: sound = { cylinders = 8, turbo = true, supercharger = true, diesel = true, electric = true, exhaust = 0 to 1 (quiet to open), pitch = 1, horn = 1, pops = true }.
-- Leave it all out and it is guessed. Pure maths, tested by tools/test/voice.luau.
local Voice = {}
local clamp, log = math.clamp, math.log

local function peak(curve) local t, at = 0, 0 for _, p in curve do if p[2] > t then t, at = p[2], p[1] end end return t, at end
function Voice.of(spec, own)
	own = type(own) == "table" and own or {}
	local e = spec.engine
	local torque, at = peak(e.curve)
	local litres = own.litres or torque / (own.turbo and 150 or own.diesel and 130 or 98) -- a petrol engine makes about 98 Nm per litre
	local cylinders = own.cylinders or e.cylinders or litres < 1 and 2 or litres < 2.6 and 4 or litres < 4 and 6 or litres < 7.5 and 8 or 12
	local open = own.exhaust or clamp(.35 + (e.redline - 5500) / 9000, .2, .8)
	local v = { cylinders = cylinders, litres = litres, electric = own.electric, diesel = own.diesel, turbo = own.turbo, blower = own.supercharger, open = open }
	-- firing: beats a second at full revs. More cylinders and more revs sing higher
	v.firing = e.redline / 60 * cylinders / 2
	-- the recordings are of a six at 7000: 350 beats. Big slow lumps go down, small fast ones up, never so far that it stops sounding like metal
	v.pitch = clamp(1 + .30 * log(v.firing / 350), .55, 1.6) * clamp(1.12 - .045 * litres, .72, 1.1) * (own.pitch or 1)
	-- how far the note climbs from idle to red
	v.climb = clamp(e.redline / 6800, .7, 1.45)
	-- few cylinders beat unevenly, twelve are a smooth howl
	v.lump = clamp(3.4 / cylinders, .25, 1.6) * (own.diesel and 1.5 or 1)
	v.eq = { clamp((litres - 3) * 1.6 + (own.diesel and 2 or 0), -5, 7), clamp((cylinders - 6) * -.35, -2, 2) + (own.diesel and 2 or 0), clamp(open * 9 - 5 + (cylinders >= 10 and 2 or 0) - (own.diesel and 7 or 0), -12, 5) }
	v.volume = clamp(.7 + open * .5 + litres * .02, .6, 1.35)
	v.pops = own.pops == nil and open > .55 and not own.diesel and not own.electric or own.pops == true
	v.horn = own.horn or clamp((1500 / spec.mass) ^ .4, .6, 1.4)
	-- the road is louder in a light bare car, heavy ones thump
	v.body = clamp(1 - (spec.mass - 1400) / 4000, .5, 1.25)
	v.tyre = clamp(.31 / spec.wheels.radius, .6, 1.15) -- big tyres hum lower
	v.sweet = at / e.redline -- where it pulls hardest: loudest there
	return v
end
-- loudness of the pull at this rev, 0 to 1, with the bump where the engine makes its torque
function Voice.pull(v, rev) return clamp(.45 + .55 * rev - .5 * math.abs(rev - v.sweet) ^ 1.5 + .12, 0, 1) end
return Voice
