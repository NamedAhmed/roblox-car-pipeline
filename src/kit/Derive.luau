-- A new car from an existing one: Derive(base, wheel radius, changes). Gearing and brakes are scaled so pull and stopping stay the same on the new wheel size.
local function copy(t) local o = {} for k, v in t do o[k] = type(v) == "table" and copy(v) or v end return o end
local function lay(t, n) for k, v in n do if type(v) == "table" and type(t[k]) == "table" and #v == 0 then lay(t[k], v) else t[k] = v end end end
return function(base, radius, changes)
	local c = copy(base)
	local r = radius / base.wheels.radius
	c.wheels.radius = radius
	c.wheels.inertia *= r * r
	c.gears.final *= r
	c.brakes.torque *= r
	c.brakes.hand *= r
	lay(c, changes)
	return c
end
