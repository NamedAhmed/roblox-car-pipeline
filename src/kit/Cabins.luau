-- Where the lamps and switches sit on each body, in model space (studs, front is -Z). Anything left out is worked out from the car's size.
-- lamps: { role, spot on one side, width and height, facing }. The other side is mirrored. role: turnF turnR rev.
-- switches: { action from CabinActs, spot, set = value (optional) }.
local V, V2 = Vector3.new, Vector2.new
return {
	skyline = {
		lamps = { { "turnF", V(1.945, 1.41, -7.47), V2(.84, .14), V(.12, -.13, -1) }, { "turnR", V(1.525, 2.01, 7.66), V2(.5, .26), V(0, 0, 1) }, { "rev", V(2.22, 1.185, 7.76), V2(.25, .12), V(.04, -.35, .94) } },
		switches = {
			{ "Horn", V(1.3, 2.4, -1.6) }, { "Left", V(1.83, 1.98, -2.2) }, { "Right", V(1.83, 2.14, -2.2) }, { "Lights", V(-.085, 1.5, -2.37) }, { "Hazard", V(-.25, 1.52, -2.36) },
			{ "Bonnet", V(-.278, 1.287, -2.35) }, { "Boot", V(-.063, 1.287, -2.35) }, { "WindowFL", V(-2.25, 1.5, -1.3) }, { "WindowFR", V(2.25, 1.5, -1.3) },
			{ "Volume", V(-.37, 2.67, -2.34) }, { "Radio", V(.272, 2.67, -2.34) }, { "Radio", V(-.233, 2.616, -2.3), set = 1 }, { "Radio", V(-.1, 2.616, -2.3), set = 2 },
		},
	},
	asti = {
		lamps = { { "turnF", V(2.1, 1.736, -6.91), V2(.5, .14), V(.15, 0, -1) }, { "turnR", V(2.4, 2.66, 6.7), V2(.42, .36), V(0, 0, 1) } },
		switches = {
			{ "Horn", V(-1.285, 2.82, -1.5) }, { "Lights", V(-1.932, 3.04, -1.94) }, { "Hazard", V(-.469, 3.035, -1.95) }, { "Left", V(-1.65, 2.66, -1.75) }, { "Right", V(-1.65, 2.8, -1.75) },
			{ "Radio", V(.234, 2.682, -1.73) }, { "Volume", V(-.05, 2.682, -1.73) }, { "WindowFL", V(-2.4, 2.55, -.9) }, { "WindowFR", V(2.4, 2.55, -.9) },
		},
	},
}
