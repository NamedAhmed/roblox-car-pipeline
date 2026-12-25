-- lune run tools/replay.luau   Roblox replays steps when a prediction was wrong, so nothing may be remembered outside the listed numbers.
-- Drives the same inputs twice: once plainly, once with the state cut down to those numbers in a new table, a new `out`, and a second car driven in between every step. Any difference is hidden memory.
local world = require("./world")
local function go(car, style, dirty)
	local W = world(car, style)
	local a, b = W.car(W.flat), W.car(W.flat, 40, 0, 30)
	local list = table.clone(W.Core.FIELDS)
	for k in W.style.state or {} do table.insert(list, k) end
	local log = {}
	for n = 1, 600 do
		local t = n / 60
		local i = { t = (t < 4 or t > 6.5) and 1 or 0, b = t > 9 and 1 or 0, s = t > 3 and math.sin(t * 3) or 0, h = t > 4 and t < 4.5, up = n % 90 == 0 }
		if dirty then
			W.step(b, W.flat, { t = n % 50 / 50, b = n % 70 > 55 and 1 or 0, s = math.cos(t * 5), h = n % 100 > 80, n = true })
			local s = {} for _, k in list do s[k] = a.s[k] end
			a.s, a.out = s, {}
		end
		W.step(a, W.flat, i)
		log[n] = a.pos
	end
	return log
end
local bad = 0
for _, car in { "Skyline", "Hatch", "FuryOne", "Truck" } do for _, style in { "Fury", "Simcade", "Arcade", "Sim", "Cinematic" } do
	local p, q = go(car, style), go(car, style, true)
	for n = 1, 600 do if p[n] ~= q[n] then bad += 1 print(car, style, "differs from step " .. n .. " by " .. vector.magnitude(p[n] - q[n]) .. " m, at the end " .. vector.magnitude(p[600] - q[600])) break end end
end end
print("replay: 20 pairs, " .. bad .. " with hidden memory")
