-- Big 80s saloon, rear-wheel drive. Heavy, soft, GTA IV. Every number that changes how it drives is here.
return {
	name = "Cinematic", style = "Cinematic",
	mass = 1850, cg = .6, inertia = { 3600, 3900, 900 },
	wheels = { radius = .34, inertia = 1.7, base = 2.95, front = .55, track = { 1.55, 1.55 } },
	engine = { idle = 700, redline = 5200, launch = 2400, up = 5, lift = 8, drag = 60, inertia = .3, curve = { { 700, 340 }, { 1800, 400 }, { 3200, 390 }, { 4400, 320 }, { 5200, 240 } } },
	gears = { manual = false, ratio = { 2.7, 1.6, 1.05, .78 }, reverse = 2.5, final = 3.2, up = 4800, down = 2300, time = .3 },
	drive = 0, diff = { 0, .3 }, tc = .1,
	brakes = { torque = 8200, bias = .66, hand = 4200, abs = .3 },
	tyres = { grip = .92, front = .98, rear = 1, peakF = .2, peakR = .18, peakX = .13, slide = .82, snap = .5, loadSense = .1 },
	susp = { spring = { 21000, 19000 }, bump = 1500, rebound = 2300, bar = { 5000, 2500 }, travel = .15, droop = .16, stop = 90000, antiRoll = 0, antiDive = 0 },
	aero = { drag = .55, down = 0 },
	steer = { lock = 38, assist = .7, bite = 1.2, attack = 2.4, release = 3.4, cross = 4.5, speed = 200, catch = .5, catchFrom = 5, curve = 1.2 },
	stability = .1, under = .003, guard = 0,
	camera = { distance = 7.6, height = 2.5, fov = 64, fovSpeed = 8, lag = 4, slide = .35 },
}
