-- Light track car, rear-wheel drive, manual gears. No help. Every number that changes how it drives is here.
return {
	name = "Full sim", style = "Sim",
	mass = 1020, cg = .44, inertia = { 1250, 1600, 400 },
	wheels = { radius = .305, inertia = 1, base = 2.4, front = .47, track = { 1.48, 1.5 } },
	engine = { idle = 950, redline = 8200, launch = 4300, up = 12, lift = 12, drag = 115, inertia = .06, curve = { { 900, 140 }, { 3000, 205 }, { 5500, 245 }, { 7200, 240 }, { 7800, 215 }, { 8200, 165 } } },
	gears = { manual = true, ratio = { 2.75, 1.95, 1.58, 1.29, 1.10, .97 }, reverse = 3, final = 4.1, up = 7900, down = 4500, time = .15 },
	drive = 0, diff = { 0, .2 }, tc = 0,
	brakes = { torque = 5300, bias = .70, hand = 3200, abs = 0 },
	tyres = { grip = 1.14, front = 1, rear = 1.02, peakF = .13, peakR = .12, peakX = .2, slide = .74, snap = .26, loadSense = .1 },
	susp = { spring = { 30000, 33000 }, bump = 2600, rebound = 4200, bar = { 9000, 4500 }, travel = .07, droop = .08, stop = 170000, antiRoll = .15, antiDive = .2 },
	aero = { drag = .4, down = .55 },
	-- no auto counter-steer (catch = 0). Key rates are in the style file's table below, so Core's own rates are fast.
	steer = { lock = 32, assist = 1, bite = .3, attack = 14, release = 14, cross = 14, speed = 260, catch = 0, catchFrom = 5, curve = 1.3 },
	stability = 0, under = .002, guard = 0,
	heat = { cold = .3, hot = .15, gain = .033, cool = .023 },
	-- numbers for the Sim style hooks (keyboard smoothing; every one fades out when `analog` is true)
	Sim = {
		brakeBuild = 5, brakeSafe = .54, brakeCreep = .35, brakeRelease = 14, -- pressure per s up to the safe level, then per s beyond it, release speed
		gasBuild = 4, gasCreep = .5, gasLift = 12, gasSafe = { .85, .75, .85, .95, 1, 1 }, -- throttle per s: up to the level each gear holds, beyond it, lifting
		keyAttack = { 4.2, 2.2 }, keyRelease = 7, keyCross = 8, keySpeed = { 15, 55 }, -- steering per s at the slow and fast speed, and which speeds (m/s)
		counterRate = 3, counter = 1, counterAdd = 1, counterFrom = 3, -- counter-steer range: wheel angle up to this x slide angle + this many degrees
	},
	rightHand = true,
	seat = .04, -- metres above the centre of mass; low roof
	camera = { distance = 5.8, height = 1.9, fov = 68, fovSpeed = 10, lag = 9, slide = .3 },
}
