-- Big 80s saloon, rear-wheel drive. Heavy, soft, GTA IV. Every number that changes how it drives is here.
return {
	name = "Cinematic", style = "Cinematic",
	mass = 1850, cg = .6, inertia = { 3600, 3900, 900 },
	wheels = { radius = .34, inertia = 1.7, base = 2.95, front = .55, track = { 1.55, 1.55 } },
	engine = { idle = 700, redline = 5200, launch = 2400, up = 5, lift = 8, drag = 60, inertia = .3, curve = { { 700, 340 }, { 1800, 400 }, { 3200, 390 }, { 4400, 320 }, { 5200, 240 } } },
	gears = { manual = false, ratio = { 2.7, 1.6, 1.05, .78 }, reverse = 2.5, final = 3.2, up = 4800, down = 2300, time = .3 },
	drive = 0, diff = { 0, .3 }, tc = .8,
	brakes = { torque = 5400, bias = .66, hand = 4200, abs = .3 },
	tyres = { grip = .96, front = .98, rear = 1, peakF = .2, peakR = .18, peakX = .13, slide = .82, snap = .5, loadSense = .1 },
	susp = { spring = { 14500, 13500 }, bump = 1000, rebound = 1800, bar = { 11000, 8000 }, travel = .16, droop = .18, stop = 90000, antiRoll = 0, antiDive = 0 },
	aero = { drag = .72, down = 0 },
	steer = { lock = 38, assist = .95, bite = .7, attack = 2, release = 3, cross = 3.8, speed = 200, catch = .5, catchFrom = 5, curve = 1.2 },
	stability = 0, under = .003, guard = 0,
	-- style numbers (angles in degrees, speeds m/s): slide governor, turn-rate cap, handbrake kick, rear-slide throttle cut, settle damper, roll-over trip
	cinematic = {
		limit = 38, limitHand = 80, range = 35, pull = 9, -- slide angle where the tail starts swinging back, and how hard
		yawG = 1.1, yawDamp = 8, handMul = 8, -- spin faster than the tyres can turn the car is damped; the handbrake lifts it
		kick = 3, kickMax = 70, kickSpeed = 2.5, -- handbrake swings the tail the way you steer (rad/s^2, deg/s)
		cut = .4, cutFrom = 12, cutRange = 25, -- throttle lost when the rear is sliding
		settle = 3, settleFrom = 5, settleRange = 8, -- sway at speed dies away while the tail grips
		trip = 14.2, tripGain = 6, -- sideways speed where tyres dig in and tip the car
	},
	cabin = .3, -- metres the front seats sit ahead of the middle
	camera = { distance = 7.6, height = 2.5, fov = 64, fovSpeed = 8, lag = 4, slide = .35 },
}
