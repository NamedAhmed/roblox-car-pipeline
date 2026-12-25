-- The first Sim car's measurements: light, rear-wheel drive. No body in the place: used to check the Sim style against the original.
return {
	name = "TrackCar", mass = 1020, cg = .44, inertia = { 1250, 1600, 400 }, rightHand = true,
	wheels = { radius = .305, inertia = 1, base = 2.4, front = .47, track = { 1.48, 1.5 } },
	engine = { idle = 950, redline = 8200, launch = 4300, up = 12, lift = 12, drag = 115, inertia = .06, curve = { { 900, 140 }, { 3000, 205 }, { 5500, 245 }, { 7200, 240 }, { 7800, 215 }, { 8200, 165 } } },
	gears = { ratio = { 2.75, 1.95, 1.58, 1.29, 1.10, .97 }, reverse = 3, final = 4.1, up = 7900, down = 4500, time = .15 },
	drive = 0,
	brakes = { torque = 5300, hand = 6400 },
	tyres = { grip = 1.3 },
	susp = { spring = { 30000 / 1.3, 33000 / 1.3 }, bump = 2600, rebound = 4200, bar = { 9000 / 1.4, 4500 / .5 }, travel = .07, droop = .08, stop = 170000 },
	aero = { drag = .4, down = .55 },
	camera = { distance = 5.8, height = 1.9 },
	styles = { Sim = { Sim = { gasSafe = { .85, .75, .85, .95, 1, 1 } } } },
}
