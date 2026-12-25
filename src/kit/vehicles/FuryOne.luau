-- The Fury One's measurements, 1,276 Nm and rear-wheel drive. No body in the place yet: used to check the Fury style against the original.
return {
	name = "FuryOne", mass = 1600, cg = .44, inertia = { 2250, 1700, 560 },
	wheels = { radius = .337, inertia = 1.5, base = 2.83, front = .48, track = { 1.44, 1.44 } },
	engine = { idle = 950, redline = 7400, launch = 4200, up = 10, lift = 14, drag = 110, inertia = .22, turbo = .45, curve = { { 0, 420 }, { 1500, 700 }, { 2500, 1060 }, { 3400, 1276 }, { 5000, 1276 }, { 6200, 1032 }, { 7000, 900 }, { 7600, 760 } } },
	gears = { ratio = { 3.05, 2.12, 1.62, 1.29, 1.05, .87, .72 }, reverse = 3.1, final = 3.25, up = 7000, down = 4200, time = .12 },
	drive = 0,
	brakes = { torque = 6420, hand = 10400 },
	tyres = { grip = 1.3 },
	susp = { travel = .16, droop = .1 },
	aero = { drag = .62, down = .5 },
	styles = { Sim = { tyres = { rear = 1.12 }, brakes = { hand = 9000 } } }, -- without help, this much power needs a stickier tail
}
