-- The first Cinematic car's measurements: big, soft, rear-wheel drive. No body in the place: used to check the Cinematic style against the original.
return {
	name = "Saloon", mass = 1850, cg = .6, inertia = { 3600, 3900, 900 },
	wheels = { radius = .34, inertia = 1.7, base = 2.95, front = .55, track = { 1.55, 1.55 } },
	engine = { idle = 700, redline = 5200, launch = 2400, up = 10, lift = 8 / .57, drag = 60, inertia = .3, curve = { { 700, 340 }, { 1800, 400 }, { 3200, 390 }, { 4400, 320 }, { 5200, 240 } } },
	gears = { ratio = { 2.7, 1.6, 1.05, .78 }, reverse = 2.5, final = 3.2, up = 4800, down = 2300, time = .15 },
	drive = 0,
	brakes = { torque = 5400, hand = 4200 / .37 },
	tyres = { grip = 1.2 },
	susp = { spring = { 29000, 27000 }, bump = 2500, rebound = 4000, bar = { 11000, 8000 }, travel = .16 / 1.4, droop = .18 / 1.4, stop = 90000 },
	aero = { drag = .72, down = 0 },
	camera = { distance = 7.6, height = 2.5 },
}
