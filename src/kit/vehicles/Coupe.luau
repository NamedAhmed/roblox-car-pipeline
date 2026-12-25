-- Sports coupe, all-wheel drive with most of it at the back. Only facts about the car: how it feels to drive is in styles/.
return {
	name = "Coupe",
	mass = 1450, cg = .48, inertia = { 2100, 2300, 620 }, -- kg, metres above the road, resistance to pitch yaw roll
	wheels = { radius = .33, inertia = 1.3, base = 2.55, front = .53, track = { 1.52, 1.52 } }, -- front: share of the weight on the front axle
	engine = { idle = 900, redline = 7400, launch = 4200, up = 10, lift = 14, drag = 55, inertia = .14, curve = { { 800, 250 }, { 2500, 350 }, { 4500, 390 }, { 6200, 375 }, { 7400, 325 } } }, -- curve: rpm, Nm
	gears = { ratio = { 3.4, 2.2, 1.56, 1.19, .95, .78 }, reverse = 3.2, final = 3.7, up = 7000, down = 4200, time = .12 },
	drive = .1, -- share of the power to the front: 0 rear-wheel drive, 1 front-wheel drive
	brakes = { torque = 5700, hand = 9000 },
	tyres = { grip = 1.3 },
	susp = { spring = { 24000, 27000 }, bump = 2600, rebound = 3600, bar = { 8000, 6000 }, travel = .11, droop = .12, stop = 160000 },
	aero = { drag = .52, down = .5 },
	camera = { distance = 6.4, height = 2.1 },
}
