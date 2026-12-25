-- tools/bin/lune.exe run tools/test/voice.luau   every car's voice, and whether any two are alike
local fs = require("@lune/fs")
local Build, Voice = require("../../src/kit/Build"), require("../../src/kit/Voice")
local rows = {}
for _, f in fs.readDir("src/kit/cars") do
	local text, id = fs.readFile("src/kit/cars/" .. f), f:gsub("%.luau$", "")
	local own = text:match("sound = (%b{})")
	local spec = Build.car(require("../../src/kit/vehicles/" .. (text:match('spec = "(%w+)"') or id)))
	local v = Voice.of(spec, own and require("@lune/luau").load("return " .. own)() or nil)
	table.insert(rows, { id = id, v = v })
	print(("%-10s %2d cyl %4.1f l  pitch %.2f climb %.2f lump %.2f eq %+.0f %+.0f %+.0f vol %.2f horn %.2f%s"):format(id, v.cylinders, v.litres, v.pitch, v.climb, v.lump, v.eq[1], v.eq[2], v.eq[3], v.volume, v.horn, v.pops and " pops" or ""))
end
local alike = 0
for a = 1, #rows do for b = a + 1, #rows do
	local p, q = rows[a].v, rows[b].v
	if math.abs(p.pitch - q.pitch) < .02 and math.abs(p.lump - q.lump) < .1 and math.abs(p.eq[3] - q.eq[3]) < 1 and math.abs(p.eq[1] - q.eq[1]) < 1 then alike += 1 print("alike:", rows[a].id, rows[b].id) end
end end
print(alike == 0 and "ok, all different" or alike .. " pairs alike")
