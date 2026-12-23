-- Sports coupe, all-wheel drive. Forza Horizon feel. Every number that changes how it drives is here.
return {
	name = "Simcade", style = "Simcade",
	mass = 1450, cg = .48, inertia = { 2100, 2300, 620 }, -- kg, metres above the road, resistance to pitch yaw roll
	wheels = { radius = .33, inertia = 1.3, base = 2.55, front = .53, track = { 1.52, 1.52 } },
	engine = { idle = 900, redline = 7400, launch = 4200, up = 10, lift = 14, drag = 55, inertia = .14, curve = { { 800, 300 }, { 2500, 430 }, { 4500, 480 }, { 6200, 450 }, { 7400, 380 } } },
	gears = { manual = false, ratio = { 3.4, 2.2, 1.56, 1.19, .95, .78 }, reverse = 3.2, final = 3.7, up = 7000, down = 4200, time = .12 },
	drive = .4, diff = { .3, .6 }, tc = .7,
	brakes = { torque = 9500, bias = .62, hand = 4200, abs = .95 },
	tyres = { grip = 1.25, front = 1, rear = 1.04, peakF = .15, peakR = .13, peakX = .1, slide = .82, snap = .6, loadSense = .06 },
	susp = { spring = { 42000, 40000 }, bump = 3200, rebound = 4200, bar = { 14000, 11000 }, travel = .09, droop = .11, stop = 160000, antiRoll = .35, antiDive = .4 },
	aero = { drag = .42, down = .5 },
	steer = { lock = 34, assist = .9, bite = 1.15, attack = 4.2, release = 6, cross = 8, speed = 300, catch = .7, catchFrom = 5, curve = 1.2 },
	stability = .45, under = .0022, guard = .8,
	camera = { distance = 6.4, height = 2.1, fov = 70, fovSpeed = 16, lag = 7, slide = .45 },
}
