-- The Skyline drives exactly like Simcade. Only its own measurements differ, so tuning Simcade.luau tunes both.
local base = require("./Simcade")
local function copy(t) local o = {} for k, v in t do o[k] = type(v) == "table" and copy(v) or v end return o end
local c = copy(base)
local r = .298 / base.wheels.radius -- smaller wheel: scale gearing and brakes so pull and stopping stay the same
c.name = "Skyline"
c.wheels.radius, c.wheels.base, c.wheels.track = .298, 2.57, { 1.43, 1.43 }
c.wheels.inertia *= r * r
c.gears.final *= r
c.brakes.torque *= r
c.brakes.hand *= r
c.rightHand = true
c.camera.distance, c.camera.height = 5.6, 1.5
return c
