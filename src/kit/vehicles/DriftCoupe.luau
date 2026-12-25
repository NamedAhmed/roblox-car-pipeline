-- The first Arcade car's measurements. No body in the place: used to check the Arcade style against the original.
return {
	name = "DriftCoupe", mass = 1200, cg = .42, inertia = { 1600, 1700, 520 },
	wheels = { radius = .32, inertia = 1.2, base = 2.5, front = .46, track = { 1.52, 1.52 } },
	engine = { idle = 900, redline = 8000, launch = 5000, up = 14, lift = 16, drag = 45, inertia = .1, curve = { { 800, 304 }, { 3000, 400 }, { 6000, 432 }, { 8000, 360 } } },
	gears = { ratio = { 3.2, 2.2, 1.6, 1.24, 1, .8 }, reverse = 3.2, final = 3.6, up = 7600, down = 4600, time = .12 },
	drive = 0,
	brakes = { torque = 9500 / 1.6, hand = 8000 },
	tyres = { grip = 1.3 },
	susp = { spring = { 40000 / 1.5, 38000 / 1.5 }, bump = 3000, rebound = 4000, bar = { 5500, 4000 }, travel = .09, droop = .11, stop = 160000 },
	aero = { drag = .53, down = .6 },
	camera = { distance = 6.2, height = 2 },
}
