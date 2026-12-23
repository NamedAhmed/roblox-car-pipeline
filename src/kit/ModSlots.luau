-- Measured spots for bolt-on parts, per body (the `body` of a Config row). In the body model's own studs: front -Z, wheels on y = 0.
-- A Config row may carry its own `slots`, which win. A body with neither gets spots felt out from its shape while the game runs (systems/Mods).
-- at: mounting point. width / length / tall: how far the part stretches. pitch, yaw: degrees. on: moving part it rides on.
local V = Vector3.new
return {
	skyline = {
		Spoiler = { at = V(0, 2.805, 6.4), width = 5.1, pitch = -6.6 },
		Lip = { at = V(0, .413, -7.451), width = 4.9 },
		Skirts = { at = V(2.595, .391, -.45), length = 6.2, tall = .48 },
	},
}
