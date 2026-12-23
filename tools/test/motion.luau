-- lune run tools/test/motion   the same drive at 30, 60 and 240 frames a second must feel the same, and a parked car must be still
local fs, luau, ro = require("@lune/fs"), require("@lune/luau"), require("@lune/roblox")
local src = fs.readFile("src/client/Motion.luau")
local seed = {} for i = 0, 4095 do seed[i] = math.random() end
local env = setmetatable({ Vector3 = ro.Vector3, CFrame = ro.CFrame }, { __index = getfenv and getfenv() or nil })
local Motion = luau.load(src, { debugName = "Motion", environment = { Vector3 = ro.Vector3, CFrame = ro.CFrame } })()
local V = ro.Vector3.new
local function drive(fps, script, secs)
	local m, c, pos = Motion.new(), { x = { 0, 0, 0, 0 } }, V()
	local peak, turn, last, jerk, trace = 0, 0, nil, 0, {}
	for i = 1, secs * fps do
		local t = i / fps
		local tick = math.floor(t * 60) / 60 -- physics runs at 60 whatever the screen does
		local q = script(tick)
		pos += q.vel * 3.57 / fps
		c.cf, c.vel, c.rev, c.gas, c.gear, c.rough, c.slip = ro.CFrame.new(pos.X, pos.Y, pos.Z), q.vel, q.rev, q.gas, q.gear, q.rough, q.slip
		c.x = q.x or { 0, 0, 0, 0 }
		Motion.step(m, 1 / fps, c)
		peak, turn = math.max(peak, m.move.Magnitude), math.max(turn, m.turn.Magnitude)
		if last and t > .1 then jerk = math.max(jerk, (m.move - last).Magnitude * fps) end last = m.move
		if i % (fps / 30) == 0 then table.insert(trace, m.g.Z) end
	end
	return peak * 100, math.deg(turn), jerk, trace, m
end
local tests = {
	parked = function() return { vel = V(0, 0, 0), rev = .12, gas = 0, gear = 1 } end,
	cruise = function() return { vel = V(0, 0, -25), rev = .5, gas = .4, gear = 3 } end,
	fast = function() return { vel = V(0, 0, -65), rev = .95, gas = 1, gear = 5 } end,
	brake = function(t) return { vel = V(0, 0, -40 + math.min(t, 2) * 13), rev = .5, gas = 0, gear = 3 } end,
	shift = function(t) return { vel = V(0, 0, -20), rev = .6, gas = 1, gear = t < 1 and 2 or 3 } end,
	wall = function(t) return { vel = t < 1 and V(0, 0, -20) or V(0, 0, 2), rev = .5, gas = 0, gear = 2 } end,
	jump = function(t) local up = t > .5 and t < 1.3 return { vel = V(0, up and 4 - (t - .5) * 9.8 or 0, -20), rev = .5, gas = 0, gear = 2, x = up and { -.12, -.12, -.12, -.12 } or { 0, 0, 0, 0 } } end,
	grass = function() return { vel = V(0, 0, -15), rev = .5, gas = .5, gear = 2, rough = .4 } end,
}
local bad = 0
for name, f in tests do
	local line, seen = name .. ":", {}
	for _, fps in { 30, 60, 240 } do
		local p, t, j, trace, m = drive(fps, f, 3)
		seen[fps] = p
		line ..= ("  %d fps move %.2f cm turn %.2f deg rumble %.2f"):format(fps, p, t, m.rumbleLow)
	end
	print(line)
	if name == "parked" and seen[60] > 1e-6 or math.abs(seen[60] - seen[240]) > .3 * math.max(seen[60], 1) then bad += 1 print("   NOT THE SAME") end
end
print(bad == 0 and "ok" or bad .. " bad")
