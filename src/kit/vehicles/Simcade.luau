-- Sports coupe, all-wheel drive. Forza Horizon feel. Every number that changes how it drives is here.
return {
	name = "Simcade", style = "Simcade",
	mass = 1450, cg = .48, inertia = { 2100, 2300, 620 }, -- kg, metres above the road, resistance to pitch yaw roll
	wheels = { radius = .33, inertia = 1.3, base = 2.55, front = .53, track = { 1.52, 1.52 } },
	engine = { idle = 900, redline = 7400, launch = 4200, up = 10, lift = 14, drag = 55, inertia = .14, curve = { { 800, 250 }, { 2500, 350 }, { 4500, 390 }, { 6200, 375 }, { 7400, 325 } } },
	gears = { manual = false, ratio = { 3.4, 2.2, 1.56, 1.19, .95, .78 }, reverse = 3.2, final = 3.7, up = 7000, down = 4200, time = .12 },
	drive = .1, diff = { .3, .6 }, tc = .25,
	brakes = { torque = 5700, bias = .62, hand = 9000, abs = .95 },
	tyres = { grip = 1.3, front = 1, rear = 1.04, peakF = .15, peakR = .11, peakX = .1, slide = .75, snap = .5, loadSense = .06 },
	susp = { spring = { 24000, 27000 }, bump = 2600, rebound = 3600, bar = { 8000, 6000 }, travel = .11, droop = .12, stop = 160000, antiRoll = .3, antiDive = 0 },
	aero = { drag = .52, down = .5 },
	steer = { lock = 34, assist = .9, bite = 1.0, attack = 4.2, release = 6, cross = 8, speed = 300, catch = .6, catchFrom = 3, curve = 1.2 },
	simcade = { from = 8, span = 8, drv = 1.0, calmRate = 8, calmFrom = 20, calmSlope = .12, calmMin = 2.5 }, -- from/span: tail angle (deg) where the wheel angle starts counting as a push request. drv: size of that push. calm*: wheel speed limit (per s) falls with speed
	stability = .25, under = .0022, guard = .8,
	camera = { distance = 6.4, height = 2.1, fov = 70, fovSpeed = 16, lag = 7, slide = .45 },
}
