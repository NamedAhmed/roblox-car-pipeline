-- Drift coupe, rear-wheel drive. Long easy drifts and boost. Every number that changes how it drives is here.
return {
	name = "Arcade", style = "Arcade",
	mass = 1200, cg = .42, inertia = { 1600, 1700, 520 },
	wheels = { radius = .32, inertia = 1.2, base = 2.5, front = .5, track = { 1.52, 1.52 } },
	engine = { idle = 900, redline = 8000, launch = 5000, up = 14, lift = 16, drag = 45, inertia = .1, curve = { { 800, 380 }, { 3000, 500 }, { 6000, 540 }, { 8000, 450 } } },
	gears = { manual = false, ratio = { 3.2, 2.2, 1.6, 1.24, 1, .82 }, reverse = 3.2, final = 3.6, up = 7600, down = 4600, time = .06 },
	drive = 0, diff = { 0, .9 }, tc = .6,
	brakes = { torque = 9500, bias = .6, hand = 3600, abs = 1 },
	tyres = { grip = 1.55, front = 1, rear = 1.02, peakF = .16, peakR = .14, peakX = .12, slide = .88, snap = .4, loadSense = .03 },
	susp = { spring = { 40000, 38000 }, bump = 3000, rebound = 4000, bar = { 12000, 9000 }, travel = .09, droop = .11, stop = 160000, antiRoll = .6, antiDive = .6 },
	aero = { drag = .36, down = .6 },
	steer = { lock = 38, assist = .85, bite = 1.2, attack = 6, release = 8, cross = 11, speed = 420, catch = .8, catchFrom = 4, curve = 1 },
	stability = .5, under = .0018, guard = 1,
	boost = { start = .5, use = .35, refill = .02, push = 5500, torque = 1.2 },
	camera = { distance = 6.2, height = 2, fov = 74, fovSpeed = 22, lag = 6, slide = .6 },
}
