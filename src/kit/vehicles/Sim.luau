-- Light track car, rear-wheel drive, manual gears. No help. Every number that changes how it drives is here.
return {
	name = "Full sim", style = "Sim",
	mass = 1020, cg = .44, inertia = { 1250, 1380, 400 },
	wheels = { radius = .305, inertia = 1, base = 2.4, front = .47, track = { 1.48, 1.5 } },
	engine = { idle = 950, redline = 8200, launch = 4600, up = 9, lift = 12, drag = 50, inertia = .11, curve = { { 900, 140 }, { 3000, 205 }, { 5500, 245 }, { 7200, 240 }, { 8200, 205 } } },
	gears = { manual = true, ratio = { 3.1, 2.1, 1.58, 1.26, 1.03, .87 }, reverse = 3, final = 4.1, up = 7900, down = 4500, time = .13 },
	drive = 0, diff = { 0, .45 }, tc = 0,
	brakes = { torque = 7000, bias = .6, hand = 3200, abs = 0 },
	tyres = { grip = 1.2, front = 1, rear = 1.02, peakF = .13, peakR = .12, peakX = .09, slide = .74, snap = .9, loadSense = .1 },
	susp = { spring = { 38000, 42000 }, bump = 2600, rebound = 4200, bar = { 12000, 6000 }, travel = .07, droop = .08, stop = 170000, antiRoll = .15, antiDive = .2 },
	aero = { drag = .4, down = .7 },
	steer = { lock = 32, assist = .55, bite = 1.3, attack = 3.2, release = 4.5, cross = 6, speed = 260, catch = .35, catchFrom = 5, curve = 1.3 },
	stability = 0, under = .002, guard = 0,
	heat = { cold = .12, hot = .16, gain = .16, cool = .02 },
	camera = { distance = 5.8, height = 1.9, fov = 68, fovSpeed = 10, lag = 9, slide = .3 },
}
