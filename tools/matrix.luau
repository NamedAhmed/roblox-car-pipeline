-- tools/bin/lune.exe run tools/matrix.luau [Car,Car|all|real] [Style,Style|all]    every car with every style, one line each, with what is wrong at the end
local process = require("@lune/process")
local fs = require("@lune/fs")
local world = require("./world")
local V, mag = vector.create, vector.magnitude
local abs, max, min = math.abs, math.max, math.min
local function names(folder) local o = {} for _, f in fs.readDir("src/kit/" .. folder) do table.insert(o, (f:gsub("%.luau$", ""))) end table.sort(o) return o end
local function pick(arg, all) return (arg == nil or arg == "all") and all or arg:split(",") end
local cars, styles = pick(process.args[1], names("vehicles")), pick(process.args[2], names("styles"))
if process.args[1] == nil or process.args[1] == "all" then -- a car that gives only what Build.car needs
	table.insert(cars, { name = "Bare row", mass = 1100, wheels = { radius = .3, base = 2.4 }, engine = { redline = 6800, curve = { { 900, 120 }, { 4000, 190 }, { 6800, 150 } } }, gears = { ratio = { 3.4, 2, 1.4, 1.05, .85 }, final = 3.9 }, drive = 1 })
end
local CALM = { Fury = true, Simcade = true, Arcade = true } -- styles that must not tip over in normal driving
local bad = 0
print("car        style      0-100  brake  corner g at 60/100/160   slide in 4 flicks at 60/100/150   handbrake: angle, straight after   lean   at rest mm, hill mm   30 and 120 steps  | wrong")
for _, name in cars do for _, look in styles do
	local W = world(name, look)
	local car, run, flat, spec = W.car, W.run, W.flat, W.spec
	local wrong = {}
	local function check(ok, what) if not ok then table.insert(wrong, what) end end
	local ok, err = pcall(function()
		-- launch
		local c, t100 = car(flat), nil
		run(c, flat, 40, function() if c.vf >= 100 / 3.6 then t100 = c.t return false end return { t = 1 } end)
		check(t100, "never reaches 100") check(abs(c.head) < 6, "launch veers")
		-- brakes
		c = car(flat, 0, 0, 100 / 3.6) run(c, flat, .2, {}) local z0 = c.pos.z
		run(c, flat, 9, function() if c.vf < .4 then return false end return { b = 1 } end)
		local stop = z0 - c.pos.z
		check(stop < 62 and abs(c.head) < 10, "brakes")
		-- held corner
		local g, tip, lean = {}, false, 0
		for _, v in { 60, 100, 160 } do
			c = car(flat, 0, 0, v / 3.6) local n, sum, slide = 0, 0, 0
			run(c, flat, 4, function() lean = max(lean, abs(c.roll)) slide = max(slide, abs(c.beta)) if c.t > 1.2 then n += 1 sum += abs(c.lat) end return { s = 1, t = math.clamp((v / 3.6 - c.vf) * .3 + .08, 0, .6) } end)
			table.insert(g, ("%.2f"):format(sum / n)) tip = tip or c.flipped
			check(slide < 60, "spins in a held corner at " .. v)
		end
		-- four hard flicks on full power, then hands off
		local flick = {}
		for _, v in { 60, 100, 150 } do
			c = car(flat, 0, 0, v / 3.6) local worst = 0 run(c, flat, .3, { t = .1 })
			local t0 = c.t
			run(c, flat, 4.5, function() local t = c.t - t0 lean = max(lean, abs(c.roll)) worst = max(worst, abs(c.beta)) return { t = t < 2.4 and 1 or .3, s = t < 2.4 and (math.floor(t / .6 + .5) % 2 == 0 and 1 or -1) or 0 } end)
			table.insert(flick, ("%.0f"):format(worst)) tip = tip or c.flipped
			check(CALM[look] ~= true or worst < 60, "spins in flicks at " .. v)
		end
		-- handbrake turn, then let go of everything but a little gas
		c = car(flat, 0, 0, 80 / 3.6) run(c, flat, .3, { t = .5 }) local most, straight = 0, nil
		run(c, flat, .5, function() most = max(most, abs(c.beta)) return { s = 1, h = true, t = .5 } end)
		local t0 = c.t
		run(c, flat, 7, function() most = max(most, abs(c.beta)) if abs(c.beta) < 4 and abs(c.yaw) < 6 then straight = straight or c.t - t0 else straight = nil end return { t = .2 } end)
		check(most > 5, "handbrake does nothing") check(straight, "never straightens") tip = tip or c.flipped
		-- abuse: hard flicks with the handbrake at 140
		c = car(flat, 0, 0, 140 / 3.6) local worst = 0
		run(c, flat, 5, function() worst = max(worst, abs(c.roll)) local k = c.t return { s = k < .7 and 1 or k < 1.5 and -1 or k < 2.4 and 1 or 0, h = k > .7 and k < .9, t = .3 } end)
		check(not (CALM[look] and (tip or c.flipped)), "TIPS OVER")
		-- parked
		c = car(flat) run(c, flat, 2, { h = true }) local p0 = c.pos run(c, flat, 4, { h = true }) local rest = mag(c.pos - p0) * 1000
		local rs, rk = math.sin(math.rad(12)), math.cos(math.rad(12))
		local hill = function(_, z) return -z * rs / rk, V(0, rk, rs), W.DRY end
		c = car(hill) run(c, hill, 7, { h = true }) --[[ heavy cars on soft springs take 5 s to sit down ]] p0 = c.pos run(c, hill, 4, { h = true }) local slope = mag(c.pos - p0) * 1000
		check(rest < .01, "creeps") check(slope < 1, "creeps on a hill")
		check(abs(c.pos.y - (-c.pos.z * rs / rk) - spec.cg) < .06, "ride height on hill")
		-- other step rates: same flick at 100
		local at = {}
		for _, hz in { 30, 60, 120 } do
			local R = world(name, look, hz) local q = R.car(flat, 0, 0, 100 / 3.6)
			R.run(q, R.flat, 3, function() return { t = .5, s = q.t < .5 and 1 or q.t < 1 and -1 or 0 } end) at[hz] = q
		end
		local d30, d120 = abs(at[30].pos.x - at[60].pos.x), abs(at[120].pos.x - at[60].pos.x)
		check(d30 < 5 and d120 < 5, "depends on step rate")
		print(("%-10s %-10s %5s %5.1f m  %s  %8s  %5.0f deg %s s  %5.1f  %.3f %.3f  %.1f %.1f m | %s"):format(spec.name, look, t100 and ("%.1f"):format(t100) or "-", stop, table.concat(g, "/"), table.concat(flick, "/"), most, straight and ("%.1f"):format(straight) or "-", lean, rest, slope, d30, d120, #wrong == 0 and "ok" or table.concat(wrong, ", ")))
	end)
	if not ok then print(spec.name, look, "FAILED", err) end
	if not ok or #wrong > 0 then bad += 1 end
end end
print(("%d combinations, %d with something wrong"):format(#cars * #styles, bad))
