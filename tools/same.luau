-- tools/bin/lune.exe run tools/same.luau    car + style against the number tables from before the merge: every difference is printed
local Build = require("../src/kit/Build")
local old = "../archive/before-fury/kit/vehicles/"
local PAIRS = { { "Coupe", "Simcade", old .. "Simcade" }, { "Skyline", "Simcade", old .. "Skyline" }, { "Hatch", "Simcade", old .. "Hatch" }, { "Muscle", "Simcade", old .. "Muscle" }, { "Truck", "Simcade", old .. "Truck" },
	{ "DriftCoupe", "Arcade", "../archive/vehicles/Arcade" }, { "TrackCar", "Sim", "../archive/vehicles/Sim" }, { "Saloon", "Cinematic", "../archive/vehicles/Cinematic" } }
for _, p in PAIRS do
	local new, was = Build.spec(Build.car(require("../src/kit/vehicles/" .. p[1])), require("../src/kit/styles/" .. p[2])), require(p[3])
	local bad, n = {}, 0
	local function look(a, b, path)
		for k, v in b do
			if type(v) == "table" then look(type(a[k]) == "table" and a[k] or {}, v, path .. k .. ".")
			else n += 1 if a[k] ~= v and not (type(v) == "number" and type(a[k]) == "number" and math.abs(a[k] - v) < 1e-9 * math.max(1, math.abs(v))) then table.insert(bad, ("%s%s %s was %s"):format(path, tostring(k), tostring(a[k]), tostring(v))) end end
		end
	end
	look(new, was, "")
	print(("%s + %s: %d numbers, %d differ  %s"):format(p[1], p[2], n, #bad, table.concat(bad, ", ")))
end
