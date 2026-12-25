-- tools/bin/lune.exe run tools/test/rigs.luau   the joints of special vehicles: limits, speed, the short way round, and arms that hang on arms
local r = require("@lune/roblox")
local env = { Vector3 = r.Vector3, CFrame = r.CFrame }
local src = require("@lune/fs").readFile("src/kit/Rigs.luau")
local Rigs = require("@lune/luau").load(src, { environment = setmetatable({ Vector3 = r.Vector3, CFrame = r.CFrame, typeof = typeof }, { __index = getfenv and getfenv() or nil }), injectGlobals = true })()
local V = r.Vector3.new
local bad = 0
local function ok(name, x) if not x then bad += 1 end print((x and "ok   " or "WRONG ") .. name) end
local rig = { joints = { Boom = { pivot = V(0, 4, 0), axis = V(1, 0, 0), range = { -10, 65 }, speed = 20, stick = "Lift" }, Arm = { on = "Boom", pivot = V(0, 4, -10), axis = V(1, 0, 0), range = { -120, 0 }, stick = "Reach" },
	Turret = { pivot = V(0, 6, 0), axis = V(0, 1, 0), speed = 90, aim = "yaw" }, Fork = { slide = V(0, 1, 0), range = { 0, 6 }, speed = 3 } }, tools = { { kind = "dig", on = "Arm", at = V(0, 4, -18) } } }
ok("a good rig has no complaints", #Rigs.check(rig) == 0)
ok("a bad one does", #Rigs.check({ joints = { A = { on = "B" }, C = { pivot = V(0, 0, 0), axis = V(1, 0, 0), stick = "Nope" } } }) >= 3)
local a = 0 for _ = 1, 600 do a = Rigs.move(rig.joints.Boom, a, 1, nil, 1 / 60) end
ok("stops at its limit", math.abs(a - 65) < 1e-6)
ok("keeps its speed", math.abs(Rigs.move(rig.joints.Boom, 0, 1, nil, .5) - 10) < 1e-6)
ok("a turret turns the short way", Rigs.move(rig.joints.Turret, 170, 0, -170, .1) > 170)
local p = Rigs.frame(rig, "Arm", { Boom = 0, Arm = 0 }) * V(0, 4, -18)
ok("at rest nothing moves", (p - V(0, 4, -18)).Magnitude < 1e-4)
p = Rigs.frame(rig, "Arm", { Boom = 90, Arm = 0 }) * V(0, 4, -18)
ok("the arm rides on the boom", (p - V(0, 22, 0)).Magnitude < 1e-3)
p = Rigs.frame(rig, "Arm", { Boom = 90, Arm = -90 }) * V(0, 4, -18)
ok("both bend", (p - V(0, 14, -8)).Magnitude < 1e-3)
ok("slides", (Rigs.frame(rig, "Fork", { Fork = 2 }) * V(0, 0, 0) - V(0, 2, 0)).Magnitude < 1e-4)
print(bad == 0 and "all right" or bad .. " wrong")
