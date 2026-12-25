-- Heavy and soft, GTA IV. Leans, rolls and slides slowly. Real abuse can tip it over.
return {
	name = "Cinematic", model = "Classic", behaviour = "Settle",
	scale = { tyres = { grip = .8 }, engine = { up = .5, lift = .57 }, gears = { time = 2 }, brakes = { hand = .37 }, susp = { spring = .5, bump = .4, rebound = .45, travel = 1.4, droop = 1.4 } },
	set = {
		gears = { manual = false }, diff = { 0, .3 }, tc = .8,
		brakes = { bias = .66, abs = .3 },
		tyres = { front = .98, rear = 1, peakF = .2, peakR = .18, peakX = .13, slide = .82, snap = .5, loadSense = .1 },
		susp = { antiRoll = 0, antiDive = 0 },
		steer = { lock = 38, assist = .95, bite = .7, attack = 2, release = 3, cross = 3.8, speed = 200, catch = .5, catchFrom = 5, curve = 1.2 },
		stability = 0, under = .003, guard = 0,
		-- angles in degrees, speeds m/s
		cinematic = {
			limit = 38, limitHand = 80, range = 35, pull = 9, -- slide angle where the tail starts swinging back, and how hard
			yawG = 1.1, yawDamp = 8, handMul = 8, -- spin faster than the tyres can turn the car is damped; the handbrake lifts it
			kick = 3, kickMax = 70, kickSpeed = 2.5, -- handbrake swings the tail the way you steer (rad/s^2, deg/s)
			cut = .4, cutFrom = 12, cutRange = 25, -- throttle lost when the rear is sliding
			settle = 3, settleFrom = 5, settleRange = 8, -- sway at speed dies away while the tail grips
			trip = 14.2, tripGain = 6, tripShape = 1.55 / .6, -- sideways speed where tyres dig in and tip a car of this width over height
		},
		camera = { fov = 64, fovSpeed = 8, lag = 4, slide = .35 },
	},
}
