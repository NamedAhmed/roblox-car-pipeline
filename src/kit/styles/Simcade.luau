-- Forza Horizon feel: real weight and grip with hidden help. The handling the owner likes best, so change it only when he asks.
return {
	name = "Simcade", model = "Classic", behaviour = "Push",
	set = {
		gears = { manual = false }, diff = { .3, .6 }, tc = .25,
		brakes = { bias = .62, abs = .95 },
		tyres = { front = 1, rear = 1.04, peakF = .15, peakR = .11, peakX = .1, slide = .75, snap = .5, loadSense = .06 },
		susp = { antiRoll = .3, antiDive = 0 },
		steer = { lock = 34, assist = .9, bite = 1.0, attack = 4.2, release = 6, cross = 8, speed = 300, catch = .6, catchFrom = 3, curve = 1.2 },
		simcade = { from = 8, span = 8, drv = 1.0, calmRate = 8, calmFrom = 20, calmSlope = .12, calmMin = 2.5 }, -- from/span: tail angle (deg) where the wheel angle starts counting as a push request. drv: size of that push. calm*: wheel speed limit (per s) falls with speed
		stability = .25, under = .0022, guard = .8,
		camera = { fov = 70, fovSpeed = 16, lag = 7, slide = .45 },
	},
}
